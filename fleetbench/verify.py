"""One command runs the solver oracle and both live HTTP services against a dedicated DB."""
import concurrent.futures
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import uuid
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
def exchange(base, path, body=None, key=None, *, method=None, version=None):
    data = None if body is None else json.dumps(body).encode()
    headers = {"Content-Type": "application/json"}
    if key is not None:
        headers["Idempotency-Key"] = key
    if version is not None:
        headers["If-Match"] = version
    req = Request(base + path, data=data, headers=headers, method=method)
    try:
        with urlopen(req, timeout=15) as result:
            raw = result.read()
            return result.status, json.loads(raw) if raw else None, result.headers.get("ETag")
    except HTTPError as exc:
        raw = exc.read()
        return exc.code, json.loads(raw) if raw else None, exc.headers.get("ETag")

def http(*args, **kwargs):
    return exchange(*args, **kwargs)[:2]

def unused_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]

def stop(p):
    p.terminate()
    try:
        p.wait(timeout=5)
    except subprocess.TimeoutExpired:
        p.kill()
        p.wait()

class Service:
    def __init__(self, cmd, path, base):
        self.log = tempfile.TemporaryFile()
        self.process = subprocess.Popen(cmd, cwd=ROOT, stdout=self.log, stderr=subprocess.STDOUT)
        for _ in range(120):
            try:
                if http(base,path)[0] == 200:
                    return
            except (OSError,URLError):
                pass
            if self.process.poll() is not None:
                break
            time.sleep(.1)
        if self.process.poll() is None:
            stop(self.process)
        self.log.seek(0)
        print(self.log.read().decode(errors="replace")[-5000:],file=sys.stderr)
        self.log.close()
        raise RuntimeError(f"Service startup failed on {base}. Verify FLEET_DB and port availability.")
    def close(self):
        stop(self.process)
        self.log.close()

def main():
    if not os.environ.get("FLEET_DB"):
        sys.exit("Set FLEET_DB to a dedicated local test database as shown in README.")
    tests = unittest.defaultTestLoader.discover(str(ROOT/"tests"))
    if not unittest.TextTestRunner(verbosity=2).run(tests).wasSuccessful():
        return 1
    dotnet = shutil.which("dotnet")
    if not dotnet:
        sys.exit("Install .NET 10 SDK and make dotnet available in PATH.")
    project = ROOT / "booking/Booking.csproj"
    subprocess.run([dotnet,"restore",str(project),"--locked-mode"],check=True)
    subprocess.run([dotnet,"build",str(project),"-c","Release","--no-restore","--disable-build-servers",
                    "-p:UseSharedCompilation=false"],check=True)
    ports = set()
    while len(ports) < 3:
        ports.add(unused_port())
    ap, bp, cp = sorted(ports)
    api, booking = f"http://127.0.0.1:{ap}", f"http://127.0.0.1:{bp}"
    cmd = [dotnet,str(ROOT/"booking/bin/Release/net10.0/Booking.dll"),"--urls",booking]
    other = f"http://127.0.0.1:{cp}"
    services = []
    n = 0
    def check(ok,message):
        nonlocal n
        if not ok:
            raise AssertionError(message)
        n+=1
        print(f"PASS {message}")
    try:
        services.append(Service([sys.executable,"-m","uvicorn","fleetplan.app:app","--host","127.0.0.1",
                                "--port",str(ap)],"/openapi.json",api))
        services.append(Service(cmd,"/health",booking))
        bay = "demo-" + uuid.uuid4().hex[:12]
        route = f"/bays/{bay}/bookings"
        sample = json.loads((ROOT/"examples/plan.json").read_text())
        result, plan = http(api,"/plan",sample)
        check(result==200 and plan["score"]==13 and [j["id"] for j in plan["jobs"]]==["oil-17","tires-08"],
              "planner returns max-weight compatible work orders")
        req = {"jobs":plan["jobs"]}
        check(http(booking,route,req,"batch1")== (201,{"booked":2,"replay":False}),"first atomic commit")
        check(http(booking,route,{"jobs":req["jobs"][::-1]},"batch1")== (200,{"booked":2,"replay":True}),
              "permuted replay retains identity")
        slot = {"id":"q","start":100,"end":110}
        check(http(booking,route,{"jobs":[slot]},"batch1")[0]==409,"same key cannot change payload")
        conflict={"id":"late","start":585,"end":625}
        check(http(booking,route,{"jobs":[slot,conflict]},"batch2")[0]==409,"late conflict rejects whole batch")
        check(http(booking,route)[1]==req["jobs"],"no partial row after rollback")
        check(http(booking,route,{"jobs":[slot]},"batch2")[0]==201,"rolled-back request key remains usable")
        occupied=[{"start":s["start"],"end":s["end"]} for s in http(booking,route)[1]]
        check(http(api,"/plan",{**sample,"occupied":occupied})[1]=={"score":0,"jobs":[]},"replan reads occupied windows")
        check(http(booking,route,{"jobs":[{"id":"touch","start":660,"end":680}]},"adjacent")[0]==201,
              "half-open adjacent slots both commit")
        check(http(booking,route,{"jobs":[{"id":"q","start":1,"end":2}]},"dup")[0]==409,"job ID cannot be rebound in bay")
        check(http(booking,route,{"jobs":[slot]},None)[0]==400,"missing idempotency key rejected")
        check(http(booking,route,{"jobs":[{"id":"a","start":0,"end":5},{"id":"b","start":4,"end":8}]},"overlap")[0]==400,"self-overlapping batch rejected")
        check(http(api,"/plan",{"candidates":[sample["candidates"][0]]*2})[0]==422,"planner rejects duplicate IDs")
        check(http(api,"/plan",{**sample,"occupied":[{"start":0,"end":12},{"start":10,"end":13}]})[0]==422,"invalid occupied calendar rejected")
        second="/bays/"+bay+"-race/bookings"
        # All workers contest the same slot using independent keys.
        race_start = threading.Barrier(16, timeout=15)
        def race(i):
            race_start.wait()
            return http(booking,second,{"jobs":[{"id":f"J{i}","start":0,"end":10}]},f"key{i}")[0]
        with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
            codes=list(pool.map(race,range(16)))
        check(codes.count(201)==1 and codes.count(409)==15 and len(http(booking,second)[1])==1,
              "16 concurrent conflicting writes: 1 committed, 15 rejected")
        third="/bays/"+bay+"-replay/bookings"
        retry_start = threading.Barrier(16, timeout=15)
        def replay(_):
            retry_start.wait()
            return http(booking,third,req,"shared")[0]
        with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
            codes=list(pool.map(replay,range(16)))
        check(codes.count(201)==1 and codes.count(200)==15 and len(http(booking,third)[1])==2,
              "16 simultaneous retries: 1 commit, 15 replays")
        expected=http(booking,route)[1]
        services.pop().close()
        services.append(Service(cmd,"/health",booking))
        check(http(booking,route)[1]==expected and http(booking,route,req,"batch1")[0]==200,
              "bookings and idempotency survive API restart")
        services.append(Service(cmd[:-1]+[other],"/health",other))
        q = route + "/q"
        status, saved, version = exchange(booking,q)
        check(status==200 and saved==slot and version is not None and
              exchange(other,q)==(status,saved,version),"same item and stable ETag in both API processes")
        check(http(booking,q,{"start":120,"end":130},method="PUT")[0]==428 and
              http(other,q,method="DELETE")[0]==428,"both updates and deletes need a precondition")
        check(http(booking,q,{"start":120,"end":130},method="PUT",version="*")[0]==400 and
              http(other,q,method="DELETE",version="not-an-etag")[0]==400,"unsupported ETags are rejected")
        check(http(booking,q,{"end":130},method="PUT",version=version)[0]==400 and
              http(other,q,{"start":130,"end":120},method="PUT",version=version)[0]==400,
              "PUT requires both valid bounds")
        check(http(booking,q,{"start":100,"end":110},method="PUT",version=version)==(200,slot) and
              exchange(other,q)==(200,slot,version),
              "same representation leaves ETag unchanged")
        check(http(booking,q,{"start":540,"end":560},method="PUT",version=version)[0]==409 and
              exchange(other,q)==(200,slot,version),"overlapping PUT rolls back without changing data or ETag")
        proposed={"start":120,"end":130}
        moved={"id":"q",**proposed}
        result = http(booking,q,proposed,method="PUT",version=version)
        status, updated, v2 = exchange(other,q)
        check(result==(200,moved) and status==200 and updated==moved and v2 and v2!=version,"PUT commits a new window and ETag")
        check(exchange(booking,q,proposed,method="PUT",version=version)[0]==412 and
              exchange(other,q)==(200,moved,v2),"retry with stale ETag cannot overwrite newer state")
        check(http(booking,q,method="DELETE",version=version)[0]==412 and
              exchange(other,q)==(200,moved,v2),"stale DELETE cannot remove changed booking")
        raced=threading.Barrier(2,timeout=10)
        def compete(i):
            raced.wait()
            if i==0:
                return http(booking,q,{"start":200,"end":210},method="PUT",version=v2)[0]
            posted={"jobs":[{"id":"contender","start":200,"end":210}]}
            return http(other,route,posted,"post-v-put")[0]
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            codes=list(pool.map(compete,range(2)))
        observed=http(booking,route)[1]
        check((codes in ([200,409],[409,201])) and sum(s["start"]==200 for s in observed)==1,
              "POST and PUT across two processes cannot reserve the same slot")
        _, _, v3=exchange(booking,q)
        crossed=threading.Barrier(2,timeout=10)
        def update_or_delete(i):
            crossed.wait()
            if i==0:
                return http(booking,q,{"start":300,"end":310},method="PUT",version=v3)[0]
            return http(other,q,method="DELETE",version=v3)[0]
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            codes=list(pool.map(update_or_delete,range(2)))
        check(codes in ([200,412],[412,204]),"concurrent PUT and DELETE from one ETag: exactly one mutation wins")
        status, _, last = exchange(booking,q)
        if status==200:
            check(http(other,q,method="DELETE",version=last)[0]==204,"DELETE with current ETag removes the booking")
        else:
            check(status==404,"winning DELETE removes the booking")
            last=v3
        check(http(booking,q,method="DELETE",version=last)[0]==412 and http(other,q)[0]==404,
              "a repeat deletion cannot change the already absent state")
        check(http(other,route,{"jobs":[slot]},"batch2")[1]=={"booked":1,"replay":True} and http(booking,q)[0]==404,
              "replaying the original POST cannot recreate a deleted booking")
        check(http(booking,route,{"jobs":[slot]},"recreate")[0]==201,"new POST may recreate the booking")
        status, body, recreated = exchange(other,q)
        check(status==200 and body==slot and recreated not in {version,v2,v3,last} and
              http(booking,q,method="DELETE",version=last)[0]==412,
              "delete/recreate uses a fresh ETag; an old DELETE cannot touch it")
        print(f"OK: {n} live integration checks; 160 seeded brute-force oracle comparisons.")
    finally:
        for service in services[::-1]:
            service.close()
    return 0
if __name__=="__main__":
    sys.exit(main())
