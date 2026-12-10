# H1b without the ISM release days (D-015, run under D-040; exploratory)

Written by `scripts/release_days.py`. Declared in D-015 before any H1 result; not run until D-040. Reported next to the registered H1b and the Fed Chair version (D-025 a), never instead; outside the Holm family. How each outcome is read was written before the run (`paper/interpretation_table.md`).

## Primary: flagged prints removed

419 release days listed for 2010-2025; 410 are H1 test days, of which 14 are also FOMC days (already out). 396 days dropped (69 from months where ISM's rule is ambiguous and both candidate days are listed): n 3,859 -> 3,463.

**Reading (D-040 rows): b stays near zero (not significant).**

| spec | x | role | b | se | t | p | n | lag |
|---|---|---|---|---|---|---|---|---|
| registered (FOMC days out) | ln W50 | decides how it is read | -0.0083 | 0.0151 | -0.55 | 0.583 | 3859 | 9 |
| FOMC and ISM release days out (D-015) | ln W50 | decides how it is read | -0.0077 | 0.0154 | -0.50 | 0.616 | 3463 | 8 |
| registered (FOMC days out) | ln D5-75 | robustness rule | +0.0289 | 0.0287 | +1.01 | 0.314 | 3859 | 9 |
| FOMC and ISM release days out (D-015) | ln D5-75 | robustness rule | +0.0347 | 0.0245 | +1.41 | 0.158 | 3463 | 8 |

## Flagged prints kept

419 release days listed for 2010-2025; 410 are H1 test days, of which 14 are also FOMC days (already out). 396 days dropped (69 from months where ISM's rule is ambiguous and both candidate days are listed): n 3,859 -> 3,463.

**Reading (D-040 rows): b stays near zero (not significant).**

| spec | x | role | b | se | t | p | n | lag |
|---|---|---|---|---|---|---|---|---|
| registered (FOMC days out) | ln W50 | decides how it is read | -0.0083 | 0.0151 | -0.55 | 0.580 | 3859 | 9 |
| FOMC and ISM release days out (D-015) | ln W50 | decides how it is read | -0.0078 | 0.0154 | -0.51 | 0.611 | 3463 | 8 |
| registered (FOMC days out) | ln D5-75 | robustness rule | +0.0287 | 0.0287 | +1.00 | 0.318 | 3859 | 9 |
| FOMC and ISM release days out (D-015) | ln D5-75 | robustness rule | +0.0344 | 0.0246 | +1.40 | 0.161 | 3463 | 8 |
