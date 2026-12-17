# Futoshiki Blitz Solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/dewikagura/futoshiki-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/dewikagura/futoshiki-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

A fast Futoshiki solver for the make.fun Futoshiki Blitz bounty. It reads
every `/input/<id>.in` file (T puzzles, N = 4..8, givens plus inequality
constraints) and writes each solved grid to `/output/<id>.out`.

## Approach

- Bitmask candidate domains per cell.
- Inequality value-window bounds from the longest chain below and above
  each cell.
- Arc propagation on inequality pairs, plus row/column singleton and
  hidden-single propagation.
- MRV branching over copied domains; bulk integer parsing and minimal
  imports for fast startup.

## Run it

```sh
python3 main.py            # /input -> /output
python3 main.py in out     # custom directories (for local testing)
```

## License

MIT — see `LICENSE`.
