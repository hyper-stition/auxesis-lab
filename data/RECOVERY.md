# AUXESIS · SWE Replay v2 — quota recovery

**Post-outage supplement.** The [primary run](PRIMARY.md) includes a Sol quota outage affecting 38 bugs. Recovery reused 263 investigations and 713 entire replay cells unchanged. It restored 37 investigations, including one whose first seven answers survived, and obtained 112 missing writer replies. Another 75 writers received changed evidence. No returned answer was resampled on an unchanged prompt. The two analyses share the same bugs and most responses.

100 paired bugs, 900 one-shot proposals. Preregistration `27bfd06496d55b08174cc13960c7a118ae7ba238`.
H = `anthropic/claude-haiku-5-5` · S = `anthropic/claude-sonnet-5-5` · O = `openai-codex/gpt-6.2-sol`

## Pytest pass rates

The first letter acquired the evidence; the second wrote the patch. Each diagonal is a fresh replay.

| Evidence | H | S | O |
|---|---:|---:|---:|
| H | 58/100 (58.0%) | 58/100 (58.0%) | 69/100 (69.0%) |
| S | 66/100 (66.0%) | 72/100 (72.0%) | 81/100 (81.0%) |
| O | 71/100 (71.0%) | 77/100 (77.0%) | 77/100 (77.0%) |

**Sonnet evidence → Sol writer**: 81/100 (81.0%). **Sol evidence → Sonnet writer**: 77/100 (77.0%). SO − OS: +4.0%, paired 95% CI [-3.2%, +11.3%], exact p=0.3877. Both roles change in this comparison.

## Acquisition and role means

| Model | All files | Mean file recall | All hunks | Mean hunk recall | Investigator | Writer |
|---|---:|---:|---:|---:|---:|---:|
| H | 85.0% | 87.7% | 61.0% | 69.5% | 61.7% | 65.0% |
| S | 94.0% | 96.2% | 79.0% | 87.1% | 73.0% | 69.0% |
| O | 95.0% | 96.7% | 87.0% | 92.7% | 75.0% | 75.7% |

Only explicit read spans count. A hunk requires its full old-side range, including context. Row and column means weight the other role equally.

| Pair | Δ investigator | Δ writer | Ranks inverted | Inversion p | Holm p |
|---|---:|---:|---:|---:|---:|
| H-S | -11.3% | -4.0% | False | 1 | 1 |
| H-O | -13.3% | -10.7% | False | 1 | 1 |
| S-O | -2.0% | -6.7% | False | 1 | 1 |

Taskwise row and column sums; exact sign flips under role-exchangeability, max one-sided p per opposite orientation, double smaller p.

## All switches

The first 18 comparisons hold one role fixed. The final comparison swaps both. Wins, losses and ties refer to the left condition. P-values use exact two-sided McNemar tests; [paired Wilson/Newcombe intervals](https://github.com/AndriSignorell/lumen/blob/main/R/binomPairedDiffCI.R) are pointwise. Holm covers all listed contrasts and inversion tests together.

| Cells | W/L/T | Δ | 95% CI | p | Holm p |
|---|---:|---:|---:|---:|---:|
| HH - SH | 6/14/80 | -8.0% | [-16.6%, +0.8%] | 0.11532 | 1 |
| HH - HS | 8/8/84 | +0.0% | [-8.0%, +8.0%] | 1 | 1 |
| HS - SS | 4/18/78 | -14.0% | [-22.7%, -4.9%] | 0.0043435 | 0.083618 |
| SH - SS | 5/11/84 | -6.0% | [-13.9%, +2.0%] | 0.21011 | 1 |
| HO - SO | 2/14/84 | -12.0% | [-19.9%, -4.2%] | 0.0041809 | 0.083618 |
| OH - OS | 6/12/82 | -6.0% | [-14.5%, +2.5%] | 0.23788 | 1 |
| HH - OH | 3/16/81 | -13.0% | [-21.2%, -4.6%] | 0.004425 | 0.083618 |
| HH - HO | 2/13/85 | -11.0% | [-18.4%, -3.4%] | 0.0073853 | 0.12555 |
| HS - OS | 1/20/79 | -19.0% | [-27.2%, -10.5%] | 2.0981e-05 | 0.00046158 |
| SH - SO | 1/16/83 | -15.0% | [-22.9%, -7.2%] | 0.00027466 | 0.0057678 |
| HO - OO | 5/13/82 | -8.0% | [-16.4%, +0.4%] | 0.096252 | 1 |
| OH - OO | 6/12/82 | -6.0% | [-14.5%, +2.5%] | 0.23788 | 1 |
| SH - OH | 4/9/87 | -5.0% | [-12.2%, +2.3%] | 0.26685 | 1 |
| HS - HO | 5/16/79 | -11.0% | [-19.7%, -2.0%] | 0.026604 | 0.42566 |
| SS - OS | 7/12/81 | -5.0% | [-13.7%, +3.8%] | 0.35928 | 1 |
| SS - SO | 4/13/83 | -9.0% | [-17.2%, -0.8%] | 0.049042 | 0.73563 |
| SO - OO | 6/2/92 | +4.0% | [-2.0%, +10.2%] | 0.28906 | 1 |
| OS - OO | 8/8/84 | +0.0% | [-8.2%, +8.2%] | 1 | 1 |
| SO - OS | 8/4/88 | +4.0% | [-3.2%, +11.3%] | 0.3877 | 1 |

## Conditional passes

| Cell | File 0 | File 1 | Hunk 0 | Hunk 1 |
|---|---:|---:|---:|---:|
| HH | 2/15 (13.3%) | 56/85 (65.9%) | 9/39 (23.1%) | 49/61 (80.3%) |
| HS | 1/15 (6.7%) | 57/85 (67.1%) | 11/39 (28.2%) | 47/61 (77.0%) |
| HO | 3/15 (20.0%) | 66/85 (77.6%) | 15/39 (38.5%) | 54/61 (88.5%) |
| SH | 2/6 (33.3%) | 64/94 (68.1%) | 9/21 (42.9%) | 57/79 (72.2%) |
| SS | 2/6 (33.3%) | 70/94 (74.5%) | 10/21 (47.6%) | 62/79 (78.5%) |
| SO | 3/6 (50.0%) | 78/94 (83.0%) | 14/21 (66.7%) | 67/79 (84.8%) |
| OH | 1/5 (20.0%) | 70/95 (73.7%) | 6/13 (46.2%) | 65/87 (74.7%) |
| OS | 1/5 (20.0%) | 76/95 (80.0%) | 4/13 (30.8%) | 73/87 (83.9%) |
| OO | 1/5 (20.0%) | 76/95 (80.0%) | 7/13 (53.8%) | 70/87 (80.5%) |

## Path disclosure and repositories

The tag records literal file paths, filenames or distinctive dotted module paths in the original issue. It cannot detect memorization. Counts below are descriptive and share tasks across columns.

| Stratum | n | HH | HS | HO | SH | SS | SO | OH | OS | OO |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| path False | 91 | 51/91 (56.0%) | 53/91 (58.2%) | 62/91 (68.1%) | 59/91 (64.8%) | 65/91 (71.4%) | 74/91 (81.3%) | 64/91 (70.3%) | 70/91 (76.9%) | 70/91 (76.9%) |
| path True | 9 | 7/9 (77.8%) | 5/9 (55.6%) | 7/9 (77.8%) | 7/9 (77.8%) | 7/9 (77.8%) | 7/9 (77.8%) | 7/9 (77.8%) | 7/9 (77.8%) | 7/9 (77.8%) |
| django/django | 26 | 16/26 (61.5%) | 18/26 (69.2%) | 21/26 (80.8%) | 18/26 (69.2%) | 19/26 (73.1%) | 23/26 (88.5%) | 18/26 (69.2%) | 24/26 (92.3%) | 25/26 (96.2%) |
| pallets/flask | 1 | 1/1 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) |
| pydata/xarray | 20 | 15/20 (75.0%) | 12/20 (60.0%) | 15/20 (75.0%) | 14/20 (70.0%) | 14/20 (70.0%) | 15/20 (75.0%) | 16/20 (80.0%) | 15/20 (75.0%) | 15/20 (75.0%) |
| sphinx-doc/sphinx | 26 | 12/26 (46.2%) | 16/26 (61.5%) | 16/26 (61.5%) | 19/26 (73.1%) | 19/26 (73.1%) | 21/26 (80.8%) | 19/26 (73.1%) | 17/26 (65.4%) | 18/26 (69.2%) |
| sympy/sympy | 27 | 14/27 (51.9%) | 11/27 (40.7%) | 16/27 (59.3%) | 14/27 (51.9%) | 19/27 (70.4%) | 21/27 (77.8%) | 17/27 (63.0%) | 20/27 (74.1%) | 18/27 (66.7%) |

## Formatting sensitivity

Strict scores zero a proposal with extra text, a packet whose investigation included any non-strict turn, or both. These are scoring sensitivities, not counterfactual re-investigations.

| Model | Strict turns | Strict proposals |
|---|---:|---:|
| H | 363/578 (62.8%) | 202/300 (67.3%) |
| S | 367/580 (63.3%) | 91/300 (30.3%) |
| O | 734/734 (100.0%) | 298/300 (99.3%) |

| Cell | Strict actions | Strict patch | Both |
|---|---:|---:|---:|
| HH | 13/100 (13.0%) | 44/100 (44.0%) | 13/100 (13.0%) |
| HS | 13/100 (13.0%) | 25/100 (25.0%) | 10/100 (10.0%) |
| HO | 12/100 (12.0%) | 69/100 (69.0%) | 12/100 (12.0%) |
| SH | 9/100 (9.0%) | 49/100 (49.0%) | 7/100 (7.0%) |
| SS | 10/100 (10.0%) | 29/100 (29.0%) | 5/100 (5.0%) |
| SO | 10/100 (10.0%) | 81/100 (81.0%) | 10/100 (10.0%) |
| OH | 71/100 (71.0%) | 52/100 (52.0%) | 52/100 (52.0%) |
| OS | 77/100 (77.0%) | 33/100 (33.0%) | 33/100 (33.0%) |
| OO | 77/100 (77.0%) | 77/100 (77.0%) | 77/100 (77.0%) |

## Failures and operations

Recovery took 14,778.3 seconds including pauses. Two additional `usage_limit_reached` exits paused recovery without entering the scores. The 450 new answered calls comprised 376 Sol, 37 Haiku and 37 Sonnet calls. Provider totals below count the reconstructed matrix, excluding superseded attempts. There were 12 investigation test traces. All 839 applied proposals returned per-node pytest outcomes. AWS: $0; authenticated omp usage is not a dollar-cost estimate.
Malformed actions 4/1892; unapplied blocks 93/1239 across 61/900 proposals. Atomic patches count every rejected block; an absent or unparseable answer contributes one failed block.
Missing gold files count investigations and can overlap patch failures. Remaining categories partition unsuccessful replay cells.

- Failures: `{"ambiguous_match": 19, "malformed_block": 5, "missing_file": 4, "missing_gold_file": 26, "no_blocks": 20, "no_match": 13, "pytest_control_fail": 0, "pytest_regression_fail": 210, "timeout": 0}`
- Action errors: `{"invalid_action": 7, "malformed_action": 4}`
- anthropic: `{"attempts": 1758, "backoff_seconds": 0, "calls": 1758, "errors": {}, "minimum_limit": 2, "rate_limits": 0}`
- openai-codex: `{"attempts": 1034, "backoff_seconds": 0, "calls": 1034, "errors": {}, "minimum_limit": 2, "rate_limits": 0}`

## Interpretation

Two comparisons survived Holm adjustment across 22 tests. With Sonnet writing, changing the investigator from Haiku to Sol gained 19 percentage points (20 wins, one loss). On 11 of those 20 wins, the patch written from Haiku’s evidence had applied and failed the regression. On the other nine it never applied. Sol covered every gold hunk on 14 wins where Haiku missed at least one. These counts describe the discordant cases; they do not isolate the causal contribution of individual spans.

With Sonnet investigating, switching the writer from Haiku to Sol gained 15 points (16 wins, one loss). In 15 of the 16 wins, Haiku’s patch applied and failed the regression. Enforcing a different patch syntax alone would therefore leave most of the observed gap unexplained.

The role means ranked Sol above Sonnet above Haiku for both search and writing. Sol search with Haiku writing passed 71% versus 58% for Haiku search with Sonnet writing. This 13-point difference changes both roles. Every bug was assigned externally, so the study does not test the open-choice separation in Paper VI.

With Sol writing, the comparison between Sonnet search (81%) and Sol search (77%) was statistically inconclusive: six wins against two losses, paired 95% CI [−2.0, +10.2] percentage points, exact *p* = 0.289. This is a different comparison from exchanging both roles. The highest-scoring cell, Sonnet → Sol, exceeded the reverse pairing by four points, but only 12 bugs distinguished them. Its interval permits a small disadvantage or an advantage above ten points. These results do not establish that the best pair beats Sol self-replay, or that the two roles call for different model families.
The [Verified](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) subset was selected for Windows reproducibility and path disclosure. Repositories cluster, controls are a fast subset, and each prompt gets one draw. The intervals assume exchangeable independent bugs. Exact matching still measures transcription as well as code reasoning.
