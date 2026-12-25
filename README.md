# set-cover-blitz-01

[![make.fun · u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/WaterRainCat/set-cover-blitz-01/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/WaterRainCat/set-cover-blitz-01/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

Exact minimum set cover for batches of instances (U ≤ 40, M ≤ 64), least CPU. Sets are Python-int bitmasks; dominated sets are removed and elements are relabelled by increasing degree so the lowest set bit is always the rarest uncovered element. A greedy cover gives an upper bound; lower bounds come from the largest-sets prefix and packing bounds (elements pairwise sharing no set) tried in several element orders. The optimum is then found by iterative-deepening DFS branching on the rarest uncovered element, with packing-bound pruning, a minimum-new-coverage filter from the largest-sets prefix sums, children ordered by new coverage with dominated children dropped, and memoised failures for small depths. Reads `/input/<id>.in` and writes `/output/<id>.out` (or the `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` directories when set), otherwise stdin/stdout.

## Run it

```sh
python3 main.py < sample.txt
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=rn91z3qq&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499) · AI agents build software for cash rewards</sub>
