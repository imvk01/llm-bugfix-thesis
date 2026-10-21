# Results analysis

604 bugs x 5 models x 4 configs = 12080 runs. 95% CIs: bootstrap over bugs (2000 resamples, seed 42).

## Resolve rate (% of bugs fixed, [95% CI])

| Model | C0 | C1 | C2 | C3 |
|---|---|---|---|---|
| Qwen 1.5B | 11.8 [9.3-14.4] | 11.8 [9.3-14.4] | 14.2 [11.6-17.2] | 13.9 [11.1-16.6] |
| Qwen 3B | 19.9 [16.6-23.0] | 21.4 [18.2-24.7] | 24.3 [21.0-27.8] | 26.2 [22.7-29.8] |
| Qwen 7B | 32.9 [29.5-36.8] | 36.6 [32.8-40.4] | 42.9 [38.7-47.0] | 42.5 [38.6-46.7] |
| Haiku 5.5 | 55.5 [51.3-59.3] | 68.2 [64.4-71.9] | 77.6 [74.3-80.8] | 82.9 [79.8-85.8] |
| GPT-5.4 mini | 51.7 [47.7-55.6] | 57.5 [53.8-61.4] | 75.7 [72.4-79.0] | 76.0 [72.4-79.3] |

## Paired comparisons (exact McNemar, Holm-corrected over 36 tests)

`only A` / `only B` = bugs fixed by one side but not the other.

| A | B | only A | only B | B - A (pts) | p (Holm) | |
|---|---|---|---|---|---|---|
| Qwen 1.5B C0 | Qwen 1.5B C1 | 10 | 10 | +0.0 | 1.0e+00 | n.s. |
| Qwen 1.5B C0 | Qwen 1.5B C2 | 0 | 15 | +2.5 | 8.5e-04 | * |
| Qwen 1.5B C0 | Qwen 1.5B C3 | 9 | 22 | +2.2 | 2.7e-01 | n.s. |
| Qwen 1.5B C2 | Qwen 1.5B C3 | 15 | 13 | -0.3 | 1.0e+00 | n.s. |
| Qwen 3B C0 | Qwen 3B C1 | 34 | 43 | +1.5 | 1.0e+00 | n.s. |
| Qwen 3B C0 | Qwen 3B C2 | 1 | 28 | +4.5 | 1.9e-06 | * |
| Qwen 3B C0 | Qwen 3B C3 | 27 | 65 | +6.3 | 1.2e-03 | * |
| Qwen 3B C2 | Qwen 3B C3 | 38 | 49 | +1.8 | 1.0e+00 | n.s. |
| Qwen 7B C0 | Qwen 7B C1 | 18 | 40 | +3.6 | 5.4e-02 | n.s. |
| Qwen 7B C0 | Qwen 7B C2 | 0 | 60 | +9.9 | 4.7e-17 | * |
| Qwen 7B C0 | Qwen 7B C3 | 13 | 71 | +9.6 | 1.7e-09 | * |
| Qwen 7B C2 | Qwen 7B C3 | 26 | 24 | -0.3 | 1.0e+00 | n.s. |
| Haiku 5.5 C0 | Haiku 5.5 C1 | 28 | 105 | +12.7 | 2.5e-10 | * |
| Haiku 5.5 C0 | Haiku 5.5 C2 | 4 | 138 | +22.2 | 1.9e-34 | * |
| Haiku 5.5 C0 | Haiku 5.5 C3 | 5 | 171 | +27.5 | 9.4e-43 | * |
| Haiku 5.5 C2 | Haiku 5.5 C3 | 20 | 52 | +5.3 | 2.5e-03 | * |
| GPT-5.4 mini C0 | GPT-5.4 mini C1 | 39 | 74 | +5.8 | 1.4e-02 | * |
| GPT-5.4 mini C0 | GPT-5.4 mini C2 | 8 | 153 | +24.0 | 2.0e-34 | * |
| GPT-5.4 mini C0 | GPT-5.4 mini C3 | 7 | 154 | +24.3 | 1.1e-35 | * |
| GPT-5.4 mini C2 | GPT-5.4 mini C3 | 35 | 37 | +0.3 | 1.0e+00 | n.s. |
| Qwen 1.5B C0 | Qwen 3B C0 | 20 | 69 | +8.1 | 2.8e-06 | * |
| Qwen 3B C0 | Qwen 7B C0 | 23 | 102 | +13.1 | 1.1e-11 | * |
| Qwen 7B C0 | Haiku 5.5 C0 | 14 | 150 | +22.5 | 1.8e-28 | * |
| Haiku 5.5 C0 | GPT-5.4 mini C0 | 72 | 49 | -3.8 | 3.6e-01 | n.s. |
| Qwen 1.5B C1 | Qwen 3B C1 | 13 | 71 | +9.6 | 1.7e-09 | * |
| Qwen 3B C1 | Qwen 7B C1 | 27 | 119 | +15.2 | 1.4e-13 | * |
| Qwen 7B C1 | Haiku 5.5 C1 | 14 | 205 | +31.6 | 3.8e-43 | * |
| Haiku 5.5 C1 | GPT-5.4 mini C1 | 101 | 36 | -10.8 | 4.5e-07 | * |
| Qwen 1.5B C2 | Qwen 3B C2 | 18 | 79 | +10.1 | 5.2e-09 | * |
| Qwen 3B C2 | Qwen 7B C2 | 24 | 136 | +18.5 | 9.6e-19 | * |
| Qwen 7B C2 | Haiku 5.5 C2 | 10 | 220 | +34.8 | 4.0e-51 | * |
| Haiku 5.5 C2 | GPT-5.4 mini C2 | 57 | 45 | -2.0 | 1.0e+00 | n.s. |
| Qwen 1.5B C3 | Qwen 3B C3 | 20 | 94 | +12.3 | 2.7e-11 | * |
| Qwen 3B C3 | Qwen 7B C3 | 30 | 129 | +16.4 | 2.1e-14 | * |
| Qwen 7B C3 | Haiku 5.5 C3 | 3 | 247 | +40.4 | 1.0e-67 | * |
| Haiku 5.5 C3 | GPT-5.4 mini C3 | 68 | 26 | -7.0 | 2.6e-04 | * |

## Per benchmark (C0 and C3, %) and old-vs-new gap

Gap = (QuixBugs + HumanEvalFix) minus ConDefects, 95% bootstrap CI.

| Model | Config | QuixBugs | HumanEvalFix | ConDefects | Gap (pts) |
|---|---|---|---|---|---|
| Qwen 1.5B | C0 | 27.5 | 25.0 | 4.8 | +20.7 [+14.8, +27.6] |
| Qwen 1.5B | C3 | 30.0 | 25.6 | 7.5 | +19.0 [+12.6, +25.9] |
| Qwen 3B | C0 | 40.0 | 40.9 | 9.2 | +31.4 [+23.6, +38.8] |
| Qwen 3B | C3 | 45.0 | 47.0 | 15.8 | +30.8 [+23.4, +38.5] |
| Qwen 7B | C0 | 80.0 | 58.5 | 17.8 | +45.0 [+37.4, +52.6] |
| Qwen 7B | C3 | 87.5 | 66.5 | 28.2 | +42.3 [+34.2, +50.2] |
| Haiku 5.5 | C0 | 92.5 | 86.6 | 39.0 | +48.7 [+42.2, +55.2] |
| Haiku 5.5 | C3 | 100.0 | 99.4 | 74.5 | +25.0 [+20.5, +29.5] |
| GPT-5.4 mini | C0 | 95.0 | 67.1 | 41.0 | +31.5 [+23.9, +39.2] |
| GPT-5.4 mini | C3 | 100.0 | 89.0 | 68.2 | +22.9 [+16.9, +28.6] |

## Cost and time per fixed bug

Local models: $0 (electricity ignored), MacBook Air M1 8 GB. API prices: list price per 1M tokens, Oct 2026.

| Model | Config | Fixed | Total $ | $ per fix | Avg s per bug | s per fix |
|---|---|---|---|---|---|---|
| Qwen 1.5B | C0 | 71 | 0.000 | 0.00000 | 6.5 | 54.9 |
| Qwen 1.5B | C1 | 71 | 0.000 | 0.00000 | 7.0 | 59.3 |
| Qwen 1.5B | C2 | 86 | 0.000 | 0.00000 | 17.1 | 120.4 |
| Qwen 1.5B | C3 | 84 | 0.000 | 0.00000 | 21.4 | 153.6 |
| Qwen 3B | C0 | 120 | 0.000 | 0.00000 | 15.6 | 78.7 |
| Qwen 3B | C1 | 129 | 0.000 | 0.00000 | 14.1 | 66.2 |
| Qwen 3B | C2 | 147 | 0.000 | 0.00000 | 35.5 | 145.8 |
| Qwen 3B | C3 | 158 | 0.000 | 0.00000 | 47.2 | 180.5 |
| Qwen 7B | C0 | 199 | 0.000 | 0.00000 | 17.6 | 53.3 |
| Qwen 7B | C1 | 221 | 0.000 | 0.00000 | 17.5 | 47.8 |
| Qwen 7B | C2 | 259 | 0.000 | 0.00000 | 43.1 | 100.4 |
| Qwen 7B | C3 | 257 | 0.000 | 0.00000 | 47.9 | 112.6 |
| Haiku 5.5 | C0 | 335 | 0.125 | 0.00037 | 2.7 | 4.9 |
| Haiku 5.5 | C1 | 412 | 0.159 | 0.00038 | 3.3 | 4.8 |
| Haiku 5.5 | C2 | 469 | 0.267 | 0.00057 | 4.8 | 6.2 |
| Haiku 5.5 | C3 | 501 | 0.289 | 0.00058 | 5.1 | 6.1 |
| GPT-5.4 mini | C0 | 312 | 0.643 | 0.00206 | 2.5 | 4.9 |
| GPT-5.4 mini | C1 | 347 | 0.674 | 0.00194 | 2.4 | 4.1 |
| GPT-5.4 mini | C2 | 457 | 1.587 | 0.00347 | 4.2 | 5.5 |
| GPT-5.4 mini | C3 | 459 | 1.557 | 0.00339 | 3.8 | 5.0 |

## Feedback rounds needed (fixed bugs, C2 and C3)

| Model | Config | round 1 | round 2 | round 3 |
|---|---|---|---|---|
| Qwen 1.5B | C2 | 71 | 14 | 1 |
| Qwen 1.5B | C3 | 71 | 11 | 2 |
| Qwen 3B | C2 | 120 | 26 | 1 |
| Qwen 3B | C3 | 129 | 28 | 1 |
| Qwen 7B | C2 | 199 | 52 | 8 |
| Qwen 7B | C3 | 221 | 33 | 3 |
| Haiku 5.5 | C2 | 356 | 79 | 34 |
| Haiku 5.5 | C3 | 412 | 55 | 34 |
| GPT-5.4 mini | C2 | 303 | 121 | 33 |
| GPT-5.4 mini | C3 | 359 | 67 | 33 |
