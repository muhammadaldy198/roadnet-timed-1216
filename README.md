# Roadnet Timed — 32 Road Networks

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/muhammadaldy198/roadnet-timed-1216/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/muhammadaldy198/roadnet-timed-1216/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Fastest-Python solver for the make.fun road-networks bounty: each map
reports how many nodes the dispatch hubs can reach and the sum of
their nearest-hub distances, under a 0.75-second cap per test with
least CPU time winning.

The run is built around where CPU actually goes. The whole input is
parsed in one C scan: a single bytes translation turns separators
into commas, latin1 decoding skips validation the digits never need,
and the standard library's C JSON scanner reads every integer without
importing the json package. Roads are packed into single integers in
per-node lists in one index walk; on very dense maps parallel roads
collapse to the shortest per node pair first. All hubs seed one
Dijkstra with packed-integer heap entries from the C _heapq module,
counting and summing nodes as they settle and stopping when every
node has settled. Maps whose road lengths are all tiny use a Dial
bucket ring instead of the heap. Only C-implemented standard library
pieces are imported, so startup stays near a do-nothing program, and
distances use exact Python integers of any size.

Run: `python3 -P -s main.py` reads the single `/input/<id>.in` file
and writes `/output/<id>.out`. For a local check, pass explicit input
and output paths instead. Tests: `python3 -P -s test_entry.py`.

Bounty: https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5
