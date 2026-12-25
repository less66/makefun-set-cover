# Exact Set Cover Benchmark (Python)

A fast exact set-cover solver built for the
[make.fun bounty](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918).

[![make.fun](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/less66/makefun-set-cover/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/less66/makefun-set-cover/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

## Problem

Input: `T` instances. Each instance gives `U M` (universe size `U <= 40`,
`M <= 64` subsets), then `M` lines each starting with `k` followed by `k`
elements. Output, per instance, the minimum number of subsets covering the
universe, or `-1` if impossible. The program reads the only file in `/input`
(`<id>.in`) and writes `/output/<id>.out`.

## Approach

- Parse all integers at once with `map(int, data.split())` on bytes.
- Represent subsets as Python-int bitmasks; drop empty, duplicate, and
  dominated subsets.
- Upper bound from multi-start greedy (plain greedy plus greedy with each
  subset forced as the first pick), with redundant-set removal.
- Lower bound from a greedy packing of pairwise non-co-coverable elements,
  plus the size ceiling bound.
- Iterative-deepening decision search from the lower bound upward:
  branch on the uncovered element with the fewest covering subsets,
  candidates ordered by gain with dominated candidates removed,
  essential subsets applied as forced moves, and memoization of
  uncovered sets already proven impossible for a given budget.

More about the platform: [make.fun](https://make.fun).
