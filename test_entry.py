"""Oracle fuzz plus named edge shapes for the road-networks solver."""

import random
import subprocess
import sys
import tempfile
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from main import parse, solve


def oracle(maps):
    out = []
    for n, edges, hubs in maps:
        adj = [[] for _ in range(n)]
        for u, v, w in edges:
            adj[u].append((v, w))
        dist = [None] * n
        for h in hubs:
            dist[h] = 0
        for _ in range(n):
            changed = False
            for u in range(n):
                if dist[u] is None:
                    continue
                for v, w in adj[u]:
                    nd = dist[u] + w
                    if dist[v] is None or nd < dist[v]:
                        dist[v] = nd
                        changed = True
            if not changed:
                break
        got = [d for d in dist if d is not None]
        out.append(f"{len(got)} {sum(got)}")
    return "\n".join(out) + "\n"


def encode(maps):
    ints = [len(maps)]
    for n, edges, hubs in maps:
        ints += [n, len(edges), len(hubs)] + list(hubs)
        for u, v, w in edges:
            ints += [u, v, w]
    return ints


def check(maps, label):
    want = oracle(maps)
    got = solve(encode(maps))
    assert got == want, (label, got, want)


# Brief sample.
check([(5, [(0, 1, 4), (1, 2, 2), (3, 2, 1), (2, 4, 5), (0, 4, 10),
            (3, 1, 10)], [0, 3])], "sample")
assert solve(encode([(5, [(0, 1, 4), (1, 2, 2), (3, 2, 1), (2, 4, 5),
                           (0, 4, 10), (3, 1, 10)], [0, 3])])) == "5 11\n"
# Single node, no roads; unreachable component; self-loop; zero roads;
# parallel roads; huge lengths past 2**32 in the sum.
check([(1, [], [0])], "single")
check([(4, [(0, 1, 5)], [0])], "unreachable")
check([(2, [(0, 0, 0), (0, 1, 7), (0, 1, 3)], [0])], "parallel")
check([(3, [(0, 1, 0), (1, 2, 0), (0, 2, 9)], [0])], "zero")
check([(3, [(0, 1, 10**6), (1, 2, 10**6)], [0])], "long")
# Dense collapse path: parallel roads far beyond pairs.
rng = random.Random(11)
dense = [(rng.randrange(30), rng.randrange(30), rng.randint(0, 50))
         for _ in range(4000)]
check([(30, dense, [0, 5])], "dense")
# Tiny-length Dial path with a late long road sampled out.
tiny = [(k, k + 1, rng.randint(0, 16)) for k in range(200)]
tiny += [(0, 200, 10**6)]
check([(201, tiny, [0])], "dial-late-long")

for trial in range(300):
    maps = []
    for _ in range(rng.randint(1, 4)):
        n = rng.randint(1, 40)
        m = rng.randint(0, 200)
        wmax = rng.choice([0, 3, 16, 100, 10**6])
        edges = [(rng.randrange(n), rng.randrange(n), rng.randint(0, wmax))
                 for _ in range(m)]
        hubs = rng.sample(range(n), rng.randint(1, min(10, n)))
        maps.append((n, edges, hubs))
    check(maps, f"fuzz{trial}")

# Whole program through files, grader style.
maps = [(5, [(0, 1, 4), (1, 2, 2), (3, 2, 1), (2, 4, 5), (0, 4, 10),
             (3, 1, 10)], [0, 3])]
text = "1\n5 6 2\n0 3\n" + "\n".join(
    f"{u} {v} {w}" for u, v, w in maps[0][1]) + "\n"
assert solve(parse(text.encode())) == "5 11\n"
with tempfile.TemporaryDirectory() as td:
    inp = os.path.join(td, "a.in")
    outp = os.path.join(td, "a.out")
    with open(inp, "w") as fh:
        fh.write(text)
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.run([sys.executable, "-P", "-s",
                    os.path.join(here, "main.py"), inp, outp], check=True)
    with open(outp) as fh:
        assert fh.read() == "5 11\n"

print("all checks passed")
