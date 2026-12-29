# NQ paper test (make-believe accounts, no broker, no money)

Last check: 2026-12-29 14:15 Korean time. Newest finished session: 2026-12-28. All fine.

Sessions so far: 1. Next look: after 60 sessions. Stop rule: nothing hit.

| Account | Evals bought | Passed | Failed | Funded lost | Payouts | Net after fees | Net if 3 ticks are lost per fill |
|---|---|---|---|---|---|---|---|
| Eval only | 1 | 0 | 0 | 0 | 0 | -$97.60 | -$97.60 |
| Funded only, X + P at 1 MNQ | 0 | 0 | 0 | 0 | 0 | $0.00 | $0.00 |
| Real path, at most 4 evals | 1 | 0 | 0 | 0 | 0 | -$97.60 | -$97.60 |

A few months can't prove an edge: random days with the same bets also pass 28 of 100 evals. The rules were written before the first session (2026-12-28) and nothing is tuned. Made by `run_day.py` on the server.
