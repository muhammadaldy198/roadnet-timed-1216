"""Nearest-hub distances for up to 32 directed road maps, tuned for CPU.

Where the time goes, and what this does about each part:

Parse. The input is nothing but integers separated by spaces and
newlines, so one bytes.translate turns both separators into commas and
the C JSON scanner from _json reads the whole token stream in a single
pass. That beats split-plus-int by about two to one and avoids the
compile cost of importing the json package. Decoding as latin1 skips
UTF-8 validation the digits never need.

Build. Every road becomes one packed integer, target node in the high
bits and length in the low twenty, appended to its start node's list
during a single walk over the parsed integers. When a map is so dense
that parallel roads outnumber node pairs two to one, roads collapse
through a dict first and only the shortest road per pair is kept, so
the search relaxes pairs rather than duplicates.

Search. All hubs seed one Dijkstra. Heap entries are packed integers
too (distance shifted past the node id), stale entries are recognised
against the distance table, and reachable count plus distance sum are
accumulated as nodes settle, stopping once every node has settled.
Maps whose sampled road lengths are all tiny track their exact longest
road while building; if it stays tiny, a Dial bucket ring replaces the
heap, jumping straight to the nearest pending distance whenever the
current bucket runs dry.

Only C pieces of the standard library are imported (_heapq, _json,
posix), keeping startup close to an empty program. Distances are exact
Python integers, so sums past 2**32 stay correct.
"""

from _heapq import heappop, heappush, heapify
from _json import make_scanner
from posix import listdir
from sys import argv


class _Context:
    """Attributes the C scanner expects on its context object."""

    object_hook = None
    parse_float = float
    parse_int = int
    parse_constant = float
    strict = True
    object_pairs_hook = None
    memo = {}


_scan = make_scanner(_Context())
_TABLE = bytes.maketrans(b" \n", b",,")


def parse(data):
    """Every integer in the input from one C scan.

    The trailing 0 absorbs the final separator-turned-comma; the solver
    walks by the map counts, so that extra value is never consumed.
    """
    return _scan("[" + data.translate(_TABLE).decode("latin1") + "0]", 0)[0]


def solve(ints):
    lines = []
    i = 1
    push = heappush
    pop = heappop
    for _ in range(ints[0]):
        n = ints[i]
        m = ints[i + 1]
        s = ints[i + 2]
        i += 3
        hubs = ints[i:i + s]
        i += s
        end = i + 3 * m
        adj = [[] for _ in range(n)]
        longest = 99
        if m > 2 * n * n and n <= 400:
            # Dense map: keep only the shortest road per node pair.
            best = {}
            while i < end:
                key = (ints[i] << 13) | ints[i + 1]
                w = ints[i + 2]
                i += 3
                if w < best.get(key, 1 << 30):
                    best[key] = w
            for key, w in best.items():
                adj[key >> 13].append(((key & 8191) << 20) | w)
        else:
            # Only maps whose sampled lengths look tiny pay to track
            # the exact longest road during the build.
            sample = 0
            j = i + 2
            limit = end if end < i + 192 else i + 192
            while j < limit:
                if ints[j] > sample:
                    sample = ints[j]
                j += 3
            if sample <= 16:
                longest = 0
                while i < end:
                    w = ints[i + 2]
                    if w > longest:
                        longest = w
                    adj[ints[i]].append((ints[i + 1] << 20) | w)
                    i += 3
            else:
                while i < end:
                    adj[ints[i]].append((ints[i + 1] << 20) | ints[i + 2])
                    i += 3
        dist = [1 << 62] * n
        count = 0
        total = 0
        if longest <= 16:
            width = longest + 1
            buckets = [[] for _ in range(width)]
            pending = 0
            for hub in hubs:
                if dist[hub]:
                    dist[hub] = 0
                    buckets[0].append(hub)
                    pending += 1
            current = 0
            while pending:
                bucket = buckets[current % width]
                if not bucket:
                    # Entries pack their queued distance, so a stale
                    # entry still reports that distance and the jump
                    # never scans backwards.
                    current = min(b[0] >> 13 for b in buckets if b)
                    continue
                while bucket:
                    key = bucket.pop()
                    pending -= 1
                    node = key & 8191
                    if dist[node] != current:
                        continue
                    count += 1
                    total += current
                    for road in adj[node]:
                        target = road >> 20
                        nd = current + (road & 1048575)
                        if nd < dist[target]:
                            dist[target] = nd
                            buckets[nd % width].append((nd << 13) | target)
                            pending += 1
                current += 1
        else:
            heap = []
            for hub in hubs:
                if dist[hub]:
                    dist[hub] = 0
                    heap.append(hub)
            heapify(heap)
            while heap:
                key = pop(heap)
                d = key >> 13
                node = key & 8191
                if d != dist[node]:
                    continue
                count += 1
                total += d
                if count == n:
                    break
                for road in adj[node]:
                    target = road >> 20
                    nd = d + (road & 1048575)
                    if nd < dist[target]:
                        dist[target] = nd
                        push(heap, (nd << 13) | target)
        lines.append(f"{count} {total}")
    return "\n".join(lines) + "\n"


def main():
    try:
        name = listdir("/input")[0]
    except OSError:
        # Local runs only: explicit input and output paths.
        with open(argv[1], "rb") as handle:
            data = handle.read()
        with open(argv[2], "w") as handle:
            handle.write(solve(parse(data)))
        return
    with open("/input/" + name, "rb") as handle:
        data = handle.read()
    answer = solve(parse(data))
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out_name, "w") as handle:
        handle.write(answer)


if __name__ == "__main__":
    main()
