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
def http(base, path, body=None, key=None):
    data = None if body is None else json.dumps(body).encode()
    headers = {"Content-Type": "application/json"}
    if key is not None:
        headers["Idempotency-Key"] = key
    req = Request(base + path, data=data, headers=headers)
    try:
        with urlopen(req, timeout=15) as result:
            return result.status, json.load(result)
    except HTTPError as exc:
        raw = exc.read().decode()
        return exc.code, json.loads(raw) if raw else None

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
    ap, bp = unused_port(), unused_port()
    while bp == ap:
        bp = unused_port()
    api, booking = f"http://127.0.0.1:{ap}", f"http://127.0.0.1:{bp}"
    cmd = [dotnet,str(ROOT/"booking/bin/Release/net10.0/Booking.dll"),"--urls",booking]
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
        print(f"OK: {n} live integration checks; 160 seeded brute-force oracle comparisons.")
    finally:
        for service in services[::-1]:
            service.close()
    return 0
if __name__=="__main__":
    sys.exit(main())
