# Asta Steady Perps

[![make.fun · predicted-perps-week-01](https://make.fun/badge/predicted-perps-week-01.svg)](https://make.fun/bounty/predicted-perps-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01)
[![rank](https://make.fun/badge/predicted-perps-week-01/nuz69/predicted-perps-makefun-20261227/rank.svg)](https://make.fun/bounty/predicted-perps-week-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01)
[![reward](https://make.fun/badge/predicted-perps-week-01/nuz69/predicted-perps-makefun-20261227/reward.svg)](https://make.fun/bounty/predicted-perps-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01)

Small, consistent long-or-flat momentum bot for the predicted.gg
predicted-perps-week-01 race. BTC/ETH perpetuals, 4% of equity target
per symbol on a 4h EMA12/EMA26 trend filter, wide rebalance band to
keep variance (and the MPPM gamma=10 penalty) low. `main.py` copies
the bind receipt `PREDICTED.json` to `/output`; `bot.py` runs live
outside the sandbox with `CT_API_KEY` + `RACE_COMMIT8` in the env.
