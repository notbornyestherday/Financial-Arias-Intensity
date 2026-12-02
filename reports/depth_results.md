# Registered extensions (D-037 to D-039)

Written by `scripts/depth_tests.py`. Registered after the v1 results were seen, before this code was written or run (DECISIONS.md D-037 to D-039, pushed as 28d03bd). How each outcome is read: `paper/interpretation_table.md`, Registered extensions.

## Primary: flagged prints removed

### D-037: same-day VIX

Days used: 3989 (FOMC days in; the main test leaves them out).

**Verdict (W50): not supported.** 2010-2018: beta 0.0012, p 0.855; 2019-2025: beta -0.0017, p 0.716. D5-75: opposite sign (beta > 0).

| spec | period | role | x | coef | se | t | p | n | lag |
|---|---|---|---|---|---|---|---|---|---|
| main (FOMC days out) | 2010-2018 | W50 | ln W50 | 0.0012 | 0.0068 | 0.18 | 0.855 | 2173 | 7 |
| main (FOMC days out) | 2019-2025 | W50 | ln W50 | -0.0017 | 0.0047 | -0.36 | 0.716 | 1686 | 7 |
| main (FOMC days out) | 2010-2025 | W50 | ln W50 | -0.0022 | 0.0045 | -0.49 | 0.624 | 3859 | 9 |
| main (FOMC days out) | 2010-2018 | D5-75 | ln D5-75 | 0.0372 | 0.0074 | 5.04 | 0.000 | 2173 | 7 |
| main (FOMC days out) | 2019-2025 | D5-75 | ln D5-75 | 0.0260 | 0.0097 | 2.67 | 0.008 | 1686 | 7 |
| main (FOMC days out) | 2010-2025 | D5-75 | ln D5-75 | 0.0312 | 0.0075 | 4.16 | 0.000 | 3859 | 9 |
| FOMC days in, FOMC dummy | 2010-2018 | W50 | ln W50 | 0.0059 | 0.0056 | 1.05 | 0.295 | 2245 | 7 |
| FOMC days in, FOMC dummy | 2010-2018 | with ln W50 | FOMC dummy | -0.0186 | 0.0072 | -2.58 | 0.010 | 2245 | 7 |
| FOMC days in, FOMC dummy | 2019-2025 | W50 | ln W50 | 0.0006 | 0.0050 | 0.12 | 0.908 | 1744 | 7 |
| FOMC days in, FOMC dummy | 2019-2025 | with ln W50 | FOMC dummy | -0.0182 | 0.0126 | -1.44 | 0.150 | 1744 | 7 |
| FOMC days in, FOMC dummy | 2010-2025 | W50 | ln W50 | 0.0020 | 0.0042 | 0.47 | 0.638 | 3989 | 9 |
| FOMC days in, FOMC dummy | 2010-2025 | with ln W50 | FOMC dummy | -0.0199 | 0.0069 | -2.89 | 0.004 | 3989 | 9 |
| FOMC days in, FOMC dummy | 2010-2018 | D5-75 | ln D5-75 | 0.0359 | 0.0071 | 5.06 | 0.000 | 2245 | 7 |
| FOMC days in, FOMC dummy | 2010-2018 | with ln D5-75 | FOMC dummy | -0.0237 | 0.0054 | -4.36 | 0.000 | 2245 | 7 |
| FOMC days in, FOMC dummy | 2019-2025 | D5-75 | ln D5-75 | 0.0202 | 0.0094 | 2.15 | 0.031 | 1744 | 7 |
| FOMC days in, FOMC dummy | 2019-2025 | with ln D5-75 | FOMC dummy | -0.0173 | 0.0112 | -1.55 | 0.120 | 1744 | 7 |
| FOMC days in, FOMC dummy | 2010-2025 | D5-75 | ln D5-75 | 0.0282 | 0.0070 | 4.02 | 0.000 | 3989 | 9 |
| FOMC days in, FOMC dummy | 2010-2025 | with ln D5-75 | FOMC dummy | -0.0208 | 0.0060 | -3.47 | 0.001 | 3989 | 9 |
| secondary: + ln RQ ratio | 2010-2018 | W50 | ln W50 | 0.0052 | 0.0067 | 0.78 | 0.435 | 2173 | 7 |
| secondary: + ln RQ ratio | 2010-2018 | with ln W50 | ln RQ ratio | 0.0050 | 0.0033 | 1.54 | 0.124 | 2173 | 7 |
| secondary: + ln RQ ratio | 2019-2025 | W50 | ln W50 | -0.0033 | 0.0052 | -0.64 | 0.519 | 1686 | 7 |
| secondary: + ln RQ ratio | 2019-2025 | with ln W50 | ln RQ ratio | -0.0020 | 0.0033 | -0.60 | 0.550 | 1686 | 7 |
| secondary: + ln RQ ratio | 2010-2025 | W50 | ln W50 | -0.0019 | 0.0045 | -0.41 | 0.682 | 3859 | 9 |
| secondary: + ln RQ ratio | 2010-2025 | with ln W50 | ln RQ ratio | 0.0004 | 0.0025 | 0.18 | 0.859 | 3859 | 9 |
| secondary: + ln RQ ratio | 2010-2018 | D5-75 | ln D5-75 | 0.0416 | 0.0071 | 5.86 | 0.000 | 2173 | 7 |
| secondary: + ln RQ ratio | 2010-2018 | with ln D5-75 | ln RQ ratio | 0.0071 | 0.0041 | 1.73 | 0.083 | 2173 | 7 |
| secondary: + ln RQ ratio | 2019-2025 | D5-75 | ln D5-75 | 0.0272 | 0.0095 | 2.88 | 0.004 | 1686 | 7 |
| secondary: + ln RQ ratio | 2019-2025 | with ln D5-75 | ln RQ ratio | 0.0020 | 0.0030 | 0.68 | 0.497 | 1686 | 7 |
| secondary: + ln RQ ratio | 2010-2025 | D5-75 | ln D5-75 | 0.0341 | 0.0071 | 4.78 | 0.000 | 3859 | 9 |
| secondary: + ln RQ ratio | 2010-2025 | with ln D5-75 | ln RQ ratio | 0.0047 | 0.0027 | 1.72 | 0.085 | 3859 | 9 |

Exploratory: FOMC days against equally concentrated other days (FOMC days in).

| group | n | mean d ln VIX | mean residual | se |
|---|---|---|---|---|
| FOMC days | 130 | -0.0173 | -0.0200 | 0.0056 |
| other days, W50 in the shortest third of its RV decile | 1208 | -0.0008 | 0.0005 | 0.0014 |
| other days, the rest | 2651 | 0.0009 | 0.0007 | 0.0009 |

### D-038: thinness x concentration

Stop-rule count (FOMC days out): 684 of 3859 days have no L (17.7%; the rule stops above 20%).

Correlation with ln W50, before any regression: L (a) 0.004; L (b) 0.050.

**Verdict ((a), deciding): no detectable difference** (interaction -0.0089, p 0.567). D5-75: no detectable difference. (b): no detectable difference. VR*(60/10): no detectable difference.

| spec | y | role | x | coef | se | t | p | n | lag |
|---|---|---|---|---|---|---|---|---|---|
| (a) thinness going in | VR** | deciding | ln W50 | -0.0049 | 0.0159 | -0.31 | 0.757 | 3175 | 8 |
| (a) thinness going in | VR** | deciding | L | 0.0393 | 0.0766 | 0.51 | 0.607 | 3175 | 8 |
| (a) thinness going in | VR** | deciding | interaction | -0.0089 | 0.0155 | -0.57 | 0.567 | 3175 | 8 |
| (a) at t5, D5-75 version | VR** | robustness rule | ln D5-75 | 0.0253 | 0.0286 | 0.88 | 0.376 | 3772 | 8 |
| (a) at t5, D5-75 version | VR** | robustness rule | L | -0.1136 | 0.1518 | -0.75 | 0.454 | 3772 | 8 |
| (a) at t5, D5-75 version | VR** | robustness rule | interaction | 0.0201 | 0.0274 | 0.73 | 0.463 | 3772 | 8 |
| (b) price impact inside the burst | VR** | alongside | ln W50 | -0.0052 | 0.0147 | -0.36 | 0.720 | 3859 | 9 |
| (b) price impact inside the burst | VR** | alongside | L | -0.0047 | 0.0227 | -0.21 | 0.837 | 3859 | 9 |
| (b) price impact inside the burst | VR** | alongside | interaction | -0.0021 | 0.0046 | -0.46 | 0.646 | 3859 | 9 |
| (a) with VR*(60/10) | VR*(60/10) | alongside | ln W50 | -0.0402 | 0.0288 | -1.40 | 0.162 | 3175 | 8 |
| (a) with VR*(60/10) | VR*(60/10) | alongside | L | -0.0635 | 0.1422 | -0.45 | 0.655 | 3175 | 8 |
| (a) with VR*(60/10) | VR*(60/10) | alongside | interaction | 0.0089 | 0.0286 | 0.31 | 0.757 | 3175 | 8 |

2x2 (descriptive): mean VR**, middle thirds left out.

| | liquid before the burst | thin before the burst |
|---|---|---|
| concentrated | 0.992 (n 366) | 0.999 (n 346) |
| spread out | 1.010 (n 363) | 0.986 (n 362) |
| FOMC days | 0.965 (n 39) | 0.978 (n 35) |

Holm over the two verdicts: D-037 1.000, D-038 1.000.

### D-039: ln RV inside the deciles (robustness line)

W50: holds (stays a null). D5-75: holds (stays a null).

| spec | x | coef | se | t | p | n | lag |
|---|---|---|---|---|---|---|---|
| registered H1b | ln W50 | -0.0083 | 0.0151 | -0.55 | 0.583 | 3859 | 9 |
| + ln RV | ln W50 | -0.0098 | 0.0152 | -0.64 | 0.520 | 3859 | 9 |
| + ln RV | ln RV | -0.0246 | 0.0141 | -1.75 | 0.081 | 3859 | 9 |
| registered H1b | ln D5-75 | 0.0289 | 0.0287 | 1.01 | 0.314 | 3859 | 9 |
| + ln RV | ln D5-75 | 0.0274 | 0.0287 | 0.96 | 0.339 | 3859 | 9 |
| + ln RV | ln RV | -0.0229 | 0.0144 | -1.59 | 0.112 | 3859 | 9 |

## Flagged prints kept

### D-037: same-day VIX

Days used: 3989 (FOMC days in; the main test leaves them out).

**Verdict (W50): not supported.** 2010-2018: beta 0.0012, p 0.857; 2019-2025: beta -0.0017, p 0.716. D5-75: opposite sign (beta > 0).

| spec | period | role | x | coef | se | t | p | n | lag |
|---|---|---|---|---|---|---|---|---|---|
| main (FOMC days out) | 2010-2018 | W50 | ln W50 | 0.0012 | 0.0068 | 0.18 | 0.857 | 2173 | 7 |
| main (FOMC days out) | 2019-2025 | W50 | ln W50 | -0.0017 | 0.0047 | -0.36 | 0.716 | 1686 | 7 |
| main (FOMC days out) | 2010-2025 | W50 | ln W50 | -0.0022 | 0.0045 | -0.49 | 0.624 | 3859 | 9 |
| main (FOMC days out) | 2010-2018 | D5-75 | ln D5-75 | 0.0372 | 0.0074 | 5.04 | 0.000 | 2173 | 7 |
| main (FOMC days out) | 2019-2025 | D5-75 | ln D5-75 | 0.0260 | 0.0097 | 2.67 | 0.008 | 1686 | 7 |
| main (FOMC days out) | 2010-2025 | D5-75 | ln D5-75 | 0.0312 | 0.0075 | 4.16 | 0.000 | 3859 | 9 |
| FOMC days in, FOMC dummy | 2010-2018 | W50 | ln W50 | 0.0059 | 0.0056 | 1.04 | 0.297 | 2245 | 7 |
| FOMC days in, FOMC dummy | 2010-2018 | with ln W50 | FOMC dummy | -0.0186 | 0.0072 | -2.58 | 0.010 | 2245 | 7 |
| FOMC days in, FOMC dummy | 2019-2025 | W50 | ln W50 | 0.0006 | 0.0050 | 0.12 | 0.908 | 1744 | 7 |
| FOMC days in, FOMC dummy | 2019-2025 | with ln W50 | FOMC dummy | -0.0182 | 0.0126 | -1.44 | 0.150 | 1744 | 7 |
| FOMC days in, FOMC dummy | 2010-2025 | W50 | ln W50 | 0.0019 | 0.0042 | 0.47 | 0.639 | 3989 | 9 |
| FOMC days in, FOMC dummy | 2010-2025 | with ln W50 | FOMC dummy | -0.0199 | 0.0069 | -2.89 | 0.004 | 3989 | 9 |
| FOMC days in, FOMC dummy | 2010-2018 | D5-75 | ln D5-75 | 0.0359 | 0.0071 | 5.06 | 0.000 | 2245 | 7 |
| FOMC days in, FOMC dummy | 2010-2018 | with ln D5-75 | FOMC dummy | -0.0237 | 0.0054 | -4.36 | 0.000 | 2245 | 7 |
| FOMC days in, FOMC dummy | 2019-2025 | D5-75 | ln D5-75 | 0.0202 | 0.0094 | 2.15 | 0.031 | 1744 | 7 |
| FOMC days in, FOMC dummy | 2019-2025 | with ln D5-75 | FOMC dummy | -0.0173 | 0.0112 | -1.55 | 0.120 | 1744 | 7 |
| FOMC days in, FOMC dummy | 2010-2025 | D5-75 | ln D5-75 | 0.0282 | 0.0070 | 4.02 | 0.000 | 3989 | 9 |
| FOMC days in, FOMC dummy | 2010-2025 | with ln D5-75 | FOMC dummy | -0.0208 | 0.0060 | -3.47 | 0.001 | 3989 | 9 |
| secondary: + ln RQ ratio | 2010-2018 | W50 | ln W50 | 0.0052 | 0.0067 | 0.78 | 0.438 | 2173 | 7 |
| secondary: + ln RQ ratio | 2010-2018 | with ln W50 | ln RQ ratio | 0.0050 | 0.0033 | 1.54 | 0.125 | 2173 | 7 |
| secondary: + ln RQ ratio | 2019-2025 | W50 | ln W50 | -0.0033 | 0.0052 | -0.64 | 0.519 | 1686 | 7 |
| secondary: + ln RQ ratio | 2019-2025 | with ln W50 | ln RQ ratio | -0.0020 | 0.0033 | -0.60 | 0.550 | 1686 | 7 |
| secondary: + ln RQ ratio | 2010-2025 | W50 | ln W50 | -0.0019 | 0.0045 | -0.41 | 0.682 | 3859 | 9 |
| secondary: + ln RQ ratio | 2010-2025 | with ln W50 | ln RQ ratio | 0.0004 | 0.0025 | 0.18 | 0.859 | 3859 | 9 |
| secondary: + ln RQ ratio | 2010-2018 | D5-75 | ln D5-75 | 0.0416 | 0.0071 | 5.86 | 0.000 | 2173 | 7 |
| secondary: + ln RQ ratio | 2010-2018 | with ln D5-75 | ln RQ ratio | 0.0071 | 0.0041 | 1.73 | 0.083 | 2173 | 7 |
| secondary: + ln RQ ratio | 2019-2025 | D5-75 | ln D5-75 | 0.0272 | 0.0095 | 2.88 | 0.004 | 1686 | 7 |
| secondary: + ln RQ ratio | 2019-2025 | with ln D5-75 | ln RQ ratio | 0.0020 | 0.0030 | 0.68 | 0.497 | 1686 | 7 |
| secondary: + ln RQ ratio | 2010-2025 | D5-75 | ln D5-75 | 0.0341 | 0.0071 | 4.78 | 0.000 | 3859 | 9 |
| secondary: + ln RQ ratio | 2010-2025 | with ln D5-75 | ln RQ ratio | 0.0047 | 0.0027 | 1.72 | 0.085 | 3859 | 9 |

Exploratory: FOMC days against equally concentrated other days (FOMC days in).

| group | n | mean d ln VIX | mean residual | se |
|---|---|---|---|---|
| FOMC days | 130 | -0.0173 | -0.0200 | 0.0056 |
| other days, W50 in the shortest third of its RV decile | 1208 | -0.0006 | 0.0007 | 0.0014 |
| other days, the rest | 2651 | 0.0008 | 0.0007 | 0.0009 |

### D-038: thinness x concentration

Stop-rule count (FOMC days out): 687 of 3859 days have no L (17.8%; the rule stops above 20%).

Correlation with ln W50, before any regression: L (a) 0.004; L (b) 0.049.

**Verdict ((a), deciding): no detectable difference** (interaction -0.0078, p 0.613). D5-75: no detectable difference. (b): no detectable difference. VR*(60/10): no detectable difference.

| spec | y | role | x | coef | se | t | p | n | lag |
|---|---|---|---|---|---|---|---|---|---|
| (a) thinness going in | VR** | deciding | ln W50 | -0.0044 | 0.0159 | -0.28 | 0.782 | 3172 | 8 |
| (a) thinness going in | VR** | deciding | L | 0.0345 | 0.0765 | 0.45 | 0.652 | 3172 | 8 |
| (a) thinness going in | VR** | deciding | interaction | -0.0078 | 0.0155 | -0.51 | 0.613 | 3172 | 8 |
| (a) at t5, D5-75 version | VR** | robustness rule | ln D5-75 | 0.0250 | 0.0286 | 0.88 | 0.381 | 3772 | 8 |
| (a) at t5, D5-75 version | VR** | robustness rule | L | -0.1122 | 0.1518 | -0.74 | 0.460 | 3772 | 8 |
| (a) at t5, D5-75 version | VR** | robustness rule | interaction | 0.0198 | 0.0274 | 0.72 | 0.469 | 3772 | 8 |
| (b) price impact inside the burst | VR** | alongside | ln W50 | -0.0053 | 0.0147 | -0.36 | 0.719 | 3859 | 9 |
| (b) price impact inside the burst | VR** | alongside | L | -0.0057 | 0.0227 | -0.25 | 0.803 | 3859 | 9 |
| (b) price impact inside the burst | VR** | alongside | interaction | -0.0019 | 0.0046 | -0.41 | 0.682 | 3859 | 9 |
| (a) with VR*(60/10) | VR*(60/10) | alongside | ln W50 | -0.0396 | 0.0288 | -1.38 | 0.168 | 3172 | 8 |
| (a) with VR*(60/10) | VR*(60/10) | alongside | L | -0.0667 | 0.1423 | -0.47 | 0.639 | 3172 | 8 |
| (a) with VR*(60/10) | VR*(60/10) | alongside | interaction | 0.0096 | 0.0287 | 0.33 | 0.739 | 3172 | 8 |

2x2 (descriptive): mean VR**, middle thirds left out.

| | liquid before the burst | thin before the burst |
|---|---|---|
| concentrated | 0.993 (n 367) | 0.999 (n 346) |
| spread out | 1.010 (n 364) | 0.988 (n 361) |
| FOMC days | 0.965 (n 39) | 0.978 (n 35) |

Holm over the two verdicts: D-037 1.000, D-038 1.000.

### D-039: ln RV inside the deciles (robustness line)

W50: holds (stays a null). D5-75: holds (stays a null).

| spec | x | coef | se | t | p | n | lag |
|---|---|---|---|---|---|---|---|
| registered H1b | ln W50 | -0.0083 | 0.0151 | -0.55 | 0.580 | 3859 | 9 |
| + ln RV | ln W50 | -0.0098 | 0.0152 | -0.65 | 0.517 | 3859 | 9 |
| + ln RV | ln RV | -0.0246 | 0.0141 | -1.75 | 0.080 | 3859 | 9 |
| registered H1b | ln D5-75 | 0.0287 | 0.0287 | 1.00 | 0.318 | 3859 | 9 |
| + ln RV | ln D5-75 | 0.0272 | 0.0287 | 0.95 | 0.343 | 3859 | 9 |
| + ln RV | ln RV | -0.0229 | 0.0144 | -1.59 | 0.111 | 3859 | 9 |
