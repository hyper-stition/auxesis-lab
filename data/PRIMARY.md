# AUXESIS · SWE Replay v2 — main

**Primary run: provider outage.** Sol returned `usage_limit_reached` on 404 process attempts, including three retries. This left 289 unanswered investigation turns across 37 bugs and 112 unanswered writer calls. Accounting for shared evidence, 187 cells on 38 bugs were exposed. The frozen tables retain the original denominators and failures. Comparisons involving Sol measure availability as well as performance; their p-values cannot identify a model-skill difference. The four Haiku/Sonnet-only cells had no provider exits.

The [quota-recovery supplement](RECOVERY.md) keeps the original answers unless an unanswered call or a changed evidence packet required a new one. It uses the same bugs and is not an independent replication.

100 paired bugs, 900 one-shot proposals. Preregistration `23904d6e532df65468bd384e13bee7b5e8a4bb07`.
H = `anthropic/claude-haiku-5-5` · S = `anthropic/claude-sonnet-5-5` · O = `openai-codex/gpt-6.2-sol`

## Pytest pass rates

The first letter acquired the evidence; the second wrote the patch. Each diagonal is a fresh replay.

| Evidence | H | S | O |
|---|---:|---:|---:|
| H | 58/100 (58.0%) | 58/100 (58.0%) | 44/100 (44.0%) |
| S | 66/100 (66.0%) | 72/100 (72.0%) | 53/100 (53.0%) |
| O | 50/100 (50.0%) | 60/100 (60.0%) | 48/100 (48.0%) |

**Sonnet evidence → Sol writer**: 53/100 (53.0%). **Sol evidence → Sonnet writer**: 60/100 (60.0%). SO − OS: -7.0%, paired 95% CI [-15.0%, +1.2%], exact p=0.14346. Both roles change in this comparison.

## Acquisition and role means

| Model | All files | Mean file recall | All hunks | Mean hunk recall | Investigator | Writer |
|---|---:|---:|---:|---:|---:|---:|
| H | 85.0% | 87.7% | 61.0% | 69.5% | 53.3% | 58.0% |
| S | 94.0% | 96.2% | 79.0% | 87.1% | 63.7% | 63.3% |
| O | 60.0% | 61.2% | 54.0% | 58.0% | 52.7% | 48.3% |

Only explicit read spans count. A hunk requires its full old-side range, including context. Row and column means weight the other role equally.

| Pair | Δ investigator | Δ writer | Ranks inverted | Inversion p | Holm p |
|---|---:|---:|---:|---:|---:|
| H-S | -10.3% | -5.3% | False | 1 | 1 |
| H-O | +0.7% | +9.7% | False | 1 | 1 |
| S-O | +11.0% | +15.0% | False | 1 | 1 |

Taskwise row and column sums; exact sign flips under role-exchangeability, max one-sided p per opposite orientation, double smaller p.

## All switches

Each comparison holds one role fixed. Wins, losses and ties refer to the left condition. P-values use exact two-sided McNemar tests; [paired Wilson/Newcombe intervals](https://github.com/AndriSignorell/lumen/blob/main/R/binomPairedDiffCI.R) are pointwise. Holm covers all listed contrasts and inversion tests together.

| Cells | W/L/T | Δ | 95% CI | p | Holm p |
|---|---:|---:|---:|---:|---:|
| HH - SH | 6/14/80 | -8.0% | [-16.6%, +0.8%] | 0.11532 | 1 |
| HH - HS | 8/8/84 | +0.0% | [-8.0%, +8.0%] | 1 | 1 |
| HS - SS | 4/18/78 | -14.0% | [-22.7%, -4.9%] | 0.0043435 | 0.082527 |
| SH - SS | 5/11/84 | -6.0% | [-13.9%, +2.0%] | 0.21011 | 1 |
| HO - SO | 0/9/91 | -9.0% | [-14.7%, -3.1%] | 0.0039062 | 0.078125 |
| OH - OS | 6/16/78 | -10.0% | [-18.9%, -0.8%] | 0.052479 | 0.68222 |
| HH - OH | 17/9/74 | +8.0% | [-2.0%, +17.7%] | 0.16864 | 1 |
| HH - HO | 20/6/74 | +14.0% | [+4.1%, +23.4%] | 0.0093553 | 0.1684 |
| HS - OS | 9/11/80 | -2.0% | [-10.8%, +6.9%] | 0.8238 | 1 |
| SH - SO | 20/7/73 | +13.0% | [+2.9%, +22.7%] | 0.019157 | 0.28736 |
| HO - OO | 3/7/90 | -4.0% | [-10.3%, +2.4%] | 0.34375 | 1 |
| OH - OO | 8/6/86 | +2.0% | [-5.5%, +9.4%] | 0.79053 | 1 |
| SH - OH | 20/4/76 | +16.0% | [+6.6%, +24.9%] | 0.0015439 | 0.032421 |
| HS - HO | 21/7/72 | +14.0% | [+3.7%, +23.7%] | 0.012541 | 0.2009 |
| SS - OS | 19/7/74 | +12.0% | [+2.0%, +21.6%] | 0.028959 | 0.40543 |
| SS - SO | 26/7/67 | +19.0% | [+8.0%, +29.3%] | 0.0013187 | 0.029012 |
| SO - OO | 5/0/95 | +5.0% | [+0.3%, +9.6%] | 0.0625 | 0.75 |
| OS - OO | 16/4/80 | +12.0% | [+3.3%, +20.3%] | 0.011818 | 0.2009 |
| SO - OS | 5/12/83 | -7.0% | [-15.0%, +1.2%] | 0.14346 | 1 |

## Conditional passes

| Cell | File 0 | File 1 | Hunk 0 | Hunk 1 |
|---|---:|---:|---:|---:|
| HH | 2/15 (13.3%) | 56/85 (65.9%) | 9/39 (23.1%) | 49/61 (80.3%) |
| HS | 1/15 (6.7%) | 57/85 (67.1%) | 11/39 (28.2%) | 47/61 (77.0%) |
| HO | 3/15 (20.0%) | 41/85 (48.2%) | 8/39 (20.5%) | 36/61 (59.0%) |
| SH | 2/6 (33.3%) | 64/94 (68.1%) | 9/21 (42.9%) | 57/79 (72.2%) |
| SS | 2/6 (33.3%) | 70/94 (74.5%) | 10/21 (47.6%) | 62/79 (78.5%) |
| SO | 3/6 (50.0%) | 50/94 (53.2%) | 11/21 (52.4%) | 42/79 (53.2%) |
| OH | 5/40 (12.5%) | 45/60 (75.0%) | 9/46 (19.6%) | 41/54 (75.9%) |
| OS | 11/40 (27.5%) | 49/60 (81.7%) | 13/46 (28.3%) | 47/54 (87.0%) |
| OO | 1/40 (2.5%) | 47/60 (78.3%) | 5/46 (10.9%) | 43/54 (79.6%) |

## Path disclosure and repositories

The tag records literal file paths, filenames or distinctive dotted module paths in the original issue. It cannot detect memorization. Counts below are descriptive and share tasks across columns.

| Stratum | n | HH | HS | HO | SH | SS | SO | OH | OS | OO |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| path False | 91 | 51/91 (56.0%) | 53/91 (58.2%) | 38/91 (41.8%) | 59/91 (64.8%) | 65/91 (71.4%) | 47/91 (51.6%) | 44/91 (48.4%) | 54/91 (59.3%) | 42/91 (46.2%) |
| path True | 9 | 7/9 (77.8%) | 5/9 (55.6%) | 6/9 (66.7%) | 7/9 (77.8%) | 7/9 (77.8%) | 6/9 (66.7%) | 6/9 (66.7%) | 6/9 (66.7%) | 6/9 (66.7%) |
| django/django | 26 | 16/26 (61.5%) | 18/26 (69.2%) | 15/26 (57.7%) | 18/26 (69.2%) | 19/26 (73.1%) | 17/26 (65.4%) | 16/26 (61.5%) | 17/26 (65.4%) | 17/26 (65.4%) |
| pallets/flask | 1 | 1/1 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) |
| pydata/xarray | 20 | 15/20 (75.0%) | 12/20 (60.0%) | 9/20 (45.0%) | 14/20 (70.0%) | 14/20 (70.0%) | 9/20 (45.0%) | 10/20 (50.0%) | 12/20 (60.0%) | 9/20 (45.0%) |
| sphinx-doc/sphinx | 26 | 12/26 (46.2%) | 16/26 (61.5%) | 9/26 (34.6%) | 19/26 (73.1%) | 19/26 (73.1%) | 14/26 (53.8%) | 13/26 (50.0%) | 16/26 (61.5%) | 10/26 (38.5%) |
| sympy/sympy | 27 | 14/27 (51.9%) | 11/27 (40.7%) | 10/27 (37.0%) | 14/27 (51.9%) | 19/27 (70.4%) | 12/27 (44.4%) | 10/27 (37.0%) | 14/27 (51.9%) | 11/27 (40.7%) |

## Formatting sensitivity

Strict scores zero a proposal with extra text, a packet whose investigation included any non-strict turn, or both. These are scoring sensitivities, not counterfactual re-investigations.

| Model | Strict turns | Strict proposals |
|---|---:|---:|
| H | 363/578 (62.8%) | 182/300 (60.7%) |
| S | 367/580 (63.3%) | 83/300 (27.7%) |
| O | 471/760 (62.0%) | 186/300 (62.0%) |

| Cell | Strict actions | Strict patch | Both |
|---|---:|---:|---:|
| HH | 13/100 (13.0%) | 44/100 (44.0%) | 13/100 (13.0%) |
| HS | 13/100 (13.0%) | 25/100 (25.0%) | 10/100 (10.0%) |
| HO | 10/100 (10.0%) | 44/100 (44.0%) | 10/100 (10.0%) |
| SH | 9/100 (9.0%) | 49/100 (49.0%) | 7/100 (7.0%) |
| SS | 10/100 (10.0%) | 29/100 (29.0%) | 5/100 (5.0%) |
| SO | 4/100 (4.0%) | 53/100 (53.0%) | 4/100 (4.0%) |
| OH | 46/100 (46.0%) | 39/100 (39.0%) | 36/100 (36.0%) |
| OS | 50/100 (50.0%) | 25/100 (25.0%) | 23/100 (23.0%) |
| OO | 48/100 (48.0%) | 48/100 (48.0%) | 48/100 (48.0%) |

## Failures and operations

8194.4 seconds elapsed; 0 harness crashes; 8 test traces. AWS: $0. Authenticated omp usage is not a dollar-cost estimate.
Malformed actions 4/1918; unapplied blocks 256/1113 across 224/900 proposals. Atomic patches count every rejected block; an absent or unparseable answer contributes one failed block.
Missing gold files count investigations and can overlap patch failures. Remaining categories partition unsuccessful replay cells.

- Failures: `{"ambiguous_match": 15, "malformed_block": 5, "missing_file": 4, "missing_gold_file": 61, "no_blocks": 184, "no_match": 16, "pytest_control_fail": 0, "pytest_regression_fail": 167, "timeout": 0}`
- Action errors: `{"exit": 289, "invalid_action": 7, "malformed_action": 4}`
- anthropic: `{"attempts": 1758, "backoff_seconds": 0, "calls": 1758, "errors": {}, "minimum_limit": 2, "rate_limits": 0}`
- openai-codex: `{"attempts": 1063, "backoff_seconds": 8.107, "calls": 1060, "errors": {"exit": 401}, "minimum_limit": 1, "rate_limits": 3}`

## Interpretation

Holm-adjusted detections: SH - OH, SS - SO.
Only 1 of 19 cell contrasts have fewer than six discordances; for each such contrast even a unanimous split cannot reach raw two-sided p < .05.
The [Verified](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) subset was selected for Windows reproducibility and path disclosure. Repositories cluster, controls are a fast subset, and each prompt gets one draw. The intervals assume exchangeable independent bugs. Exact matching still measures transcription as well as code reasoning.
