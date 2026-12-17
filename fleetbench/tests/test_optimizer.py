import random
import unittest
from itertools import combinations
from fleetplan.solve import Job, choose

def fits(seq):
    ordered = sorted((s, e) for s, e in seq)
    return all(a[1] <= b[0] for a,b in zip(ordered, ordered[1:]))

class Optimizer(unittest.TestCase):
    def test_exhaustive_oracle(self):
        for seed in range(160):
            rng = random.Random(seed)
            candidates = []
            for n in range(rng.randrange(2, 11)):
                start = rng.randrange(0, 12)
                candidates.append(Job(str(n), start, start + rng.randrange(1,8), rng.randrange(1,15)))
            busy = [(7, 9)] if seed % 2 else []
            expected = max(sum(j.weight for j in subset)
                           for k in range(len(candidates)+1) for subset in combinations(candidates,k)
                           if fits([(j.start, j.end) for j in subset] + busy))
            chosen = choose(candidates, busy)
            self.assertTrue(fits([(j.start,j.end) for j in chosen] + busy), seed)
            self.assertEqual(sum(j.weight for j in chosen), expected, seed)
            self.assertEqual(chosen, choose(list(reversed(candidates)), busy), seed)

    def test_earliest_finish_and_largest_weight_are_not_enough(self):
        # Earliest finish picks A,C (9); largest weight picks B (8); optimal is A,D (12).
        jobs = [Job("A",0,2,4), Job("B",0,6,8), Job("C",2,3,5), Job("D",2,7,8)]
        self.assertEqual([j.id for j in choose(jobs,[])], ["A","D"])

    def test_touching_intervals(self):
        jobs = [Job("a",0,2,4), Job("b",2,6,2), Job("c",8,9,1)]
        self.assertEqual([j.id for j in choose(jobs,[(6,8)])], ["a","b","c"])

if __name__=="__main__":
    unittest.main()
