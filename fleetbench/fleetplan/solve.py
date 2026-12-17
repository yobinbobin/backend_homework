"""Weighted interval scheduling on one maintenance bay for a single day."""
from bisect import bisect_right
from dataclasses import dataclass

@dataclass(frozen=True)
class Job:
    id: str
    start: int
    end: int
    weight: int

def choose(candidates: list[Job], occupied: list[tuple[int, int]]) -> list[Job]:
    """Maximize total weight. Input windows are half-open; occupied windows are disjoint."""
    busy = sorted(occupied)
    busy_ends = [e for _, e in busy]
    def available(job: Job) -> bool:
        first = bisect_right(busy_ends, job.start)
        return first == len(busy) or busy[first][0] >= job.end
    jobs = sorted(filter(available, candidates), key=lambda j: (j.end, j.start, j.id))
    ends = [j.end for j in jobs]
    score = [0] * (len(jobs) + 1)
    prev = [0] * len(jobs)
    take = [False] * len(jobs)
    for i, j in enumerate(jobs):
        prev[i] = bisect_right(ends, j.start, 0, i)
        with_job = score[prev[i]] + j.weight
        # A tie keeps the earlier-finishing prefix. Output is independent of request order.
        take[i] = with_job > score[i]
        score[i + 1] = with_job if take[i] else score[i]
    out = []
    pos = len(jobs)
    while pos:
        i = pos - 1
        if take[i]:
            out.append(jobs[i])
            pos = prev[i]
        else:
            pos -= 1
    return out[::-1]
