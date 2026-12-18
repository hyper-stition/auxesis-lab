# Replay data and research protocol

[Explore](https://hyper-stition.github.io/auxesis-lab/#replay) · [Recovered report](RECOVERY.md) · [Primary report](PRIMARY.md) · [Run another harness](../HARNESS.md)

## What the files contain

- `cases.json`: 100 issue records in the **post-outage** analysis. Each contains `id`, `repo`, `commit`, `issue`, the literal path tag `mentioned`, test selectors (`regressions`, `controls`), a license filename, `readers` and `cells`. Codes: H = Claude Haiku 5.5, S = Claude Sonnet 5.5, O = GPT-6.2 Sol. A cell key concatenates investigator and writer, in that order.
- Each reader contributes a `packet` of merged `snippets` with one-based inclusive ranges and `tests` with observed output. `coverage` describes overlap with the official fix, including old-side context. File coverage is a proxy for acquisition, not a guarantee that the bug was understood.
- Each cell contains `diff` for applied edits, `candidate` for recoverable rejected blocks, `states` for the actual pytest node outcomes, process `code`, `applied`, `failure`, `strict` and `pass_test`. Where no block was returned there is no patch to display. Personal home-directory segments and emails in issue descriptions are masked. Free-form model commentary, private system paths, stderr, credentials and account records are excluded. Line excerpts and diffs are untrusted text: do not execute them on a personal machine.
- `primary.json` and `recovery.json` contain the two analyses. Long commit IDs in these files and reports refer to the original research checkout. The public repository is a clean distribution, not that checkout. `investigator.txt` and `writer.txt` are the original system instructions.

## Sampling and scoring

We screened the [SWE-bench Verified test split](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) for fast native Windows execution. We prioritised issues without a literal gold path or distinctive module reference. Five qualification tasks precede the 100 distinct cases here. The sample contains 27 SymPy, 26 Django, 26 Sphinx, 20 xarray and one Flask issue. Every selected regression failed after applying the official test patch to base, then passed with the gold patch. Up to three controls had to pass at both stages. This design trades benchmark breadth for paired comparison at fixed cost.

At most eight read-only actions: list, grep, read 180 lines / 14,000 characters, or run an existing test. Neither official fix nor benchmark test patch was shown. Only read spans and test traces survived into the packet. Every writer was a fresh, tool-free invocation. Search blocks needed one exact occurrence against the original file. Overlapping, unsafe or malformed proposals failed transactionally. Every named regression and control had to pass. An alternative fix can pass without matching the gold file set.

The primary run suffered quota interruptions on 38 bugs. The recovery rule was fixed separately after the outage and before supplemental inference. Preserve every answered investigation prefix; issue another writer request only for a quota exit or a different input. The final 900 cells contain 713 reused cells, 112 previously missing answers and 75 new answers to changed prompts. Paired tests condition on discordances. The reports give unadjusted two-sided McNemar tests, pointwise paired Newcombe intervals and Holm adjustments across 18 switches, the two cross-family orientations compared with one another, and three inversion tests.

## Sources and rights

[SWE-bench: Can Language Models Resolve Real-World GitHub Issues?](https://arxiv.org/abs/2310.06770) — Jimenez et al. Issue material and selected test names derive from the public Verified corpus. Source excerpts and generated diffs concern [Django](https://github.com/django/django), [SymPy](https://github.com/sympy/sympy), [Sphinx](https://github.com/sphinx-doc/sphinx), [xarray](https://github.com/pydata/xarray) and [Flask](https://github.com/pallets/flask). Upstream copyright and license terms remain in force; `license` in each case selects the exact [base-revision notice](licenses/). Diffs are proposed modifications, not upstream releases. The interactive viewer links every span to its original commit. No affiliation with or endorsement by the projects or providers is implied.
