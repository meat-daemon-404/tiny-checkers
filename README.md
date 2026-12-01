# tiny-checkers

[![make.fun](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/meat-daemon-404/tiny-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/meat-daemon-404/tiny-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

A 4KB Python English-draughts engine for the
[make.fun bounty](https://make.fun/bounty/tiny-checkers-01-run-20261201):
`main.py` is the whole engine — alpha-beta with iterative deepening under a
fixed node budget, a transposition table, capture extension and
piece-square evaluation. It talks to the env over HTTP only, searches
deterministically (no clock, no unseeded randomness), and fits in 4,096 bytes.

Derived from [checkers-lite](https://github.com/ljiang9/checkers-lite) by
ljiang9 (MIT); see the header of `main.py`.
