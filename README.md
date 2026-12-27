# Asta Steady Perps

Small, consistent long-or-flat momentum bot for the predicted.gg
predicted-perps-week-01 race. BTC/ETH perpetuals, 4% of equity target
per symbol on a 4h EMA12/EMA26 trend filter, wide rebalance band to
keep variance (and the MPPM gamma=10 penalty) low. `main.py` copies
the bind receipt `PREDICTED.json` to `/output`; `bot.py` runs live
outside the sandbox with `CT_API_KEY` + `RACE_COMMIT8` in the env.
