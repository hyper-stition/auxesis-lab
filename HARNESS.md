# Testing your own models

[Overview](README.md) · [API source](auxesis.py) · [Complete reference implementation](example.py) · [Tests](test_lab.py)

Use this code to test a model on [the grid puzzle](https://auxesis.feint.cc/lab/#theorem), compare models on the same set of [software bugs](https://auxesis.feint.cc/lab/#replay), or supply your own tasks. It requires Python 3.10 or later. Run the examples from the repository root.

## 1. Run the grid experiment offline

```sh
python example.py
python example.py --jsonl > trials.jsonl
python auxesis.py score --file trials.jsonl
```

Four independent fair bits fill the upper left 2 × 2 block of a 3 × 3 grid. Even parity in every row and column fixes the other five cells, giving 16 equally likely worlds. Each program chooses a column and gives its three digits. We pair every grid with each possible row or column clue. The first two digits determine the third, so the input contains only those two digits and their location.

The `parity` solver gets 24 of 48 answers right with a row and 48 of 48 with a column. The `constant` solver always answers `1 000` (column 1 contains three zeros) and scores 12 of 48 with either clue. These commands need no packages, account or network access.

Add a writer with any of the following. A limit of 1 makes **two** external calls, one per investigator. The complete example makes 96. Only run live providers when you accept their costs. The model name must be installed or available to you.

```sh
# Ollama or another local OpenAI-compatible endpoint
python example.py --limit 1 --model llama3.2

# Remote chat/completions; pass only the environment variable NAME
python example.py --limit 1 --base-url https://api.openai.com/v1 --key-env OPENAI_API_KEY --model gpt-4.1-mini

# Any fresh process that reads a UTF-8 prompt on stdin and writes only its answer
python example.py --limit 1 --cmd ollama run llama3.2
```

`--cmd` must come last. Use a fresh session with tools, history and repository context disabled. No text from the command is evaluated by the harness. A command has the privileges of your account: only run trusted executables. The HTTP adapter sends one user message, supports extra API parameters via `chat(..., **options)` and reads `choices[0].message.content`. For a different transport, pass a Python callable from prompt string to answer string. Exceptions, timeouts and empty provider replies stop the run rather than silently becoming negative labels.

## 2. Attach an existing harness

```python
from auxesis import matrix, replay
from example import tasks, reader, parity_writer, grade, INSTRUCTION

rows = replay(tasks(), {'row': reader('row'), 'column': reader('column')},
              {'parity': parity_writer}, grade, instruction=INSTRUCTION)
print(matrix(rows))
```

The four interfaces are independent:

| Interface | Contract |
|---|---|
| `tasks` | Iterable of dictionaries with unique `id`, `issue` and any private grader fields. |
| `investigators[name](public_task)` | Gets only `id` and `issue`. Return `{'snippets': [...], 'tests': [...]}`. A snippet has `path`, one-based `start`, and `text` (lines joined with LF, no extra newline). Optional `end` is inclusive. A test has `target`, `code`, `output` and optional `truncated`. |
| `writers[name](text)` | Receives only the common instruction, issue and canonical observations. Instantiate a fresh session inside this callback. No source label, scores, actions or reasoning. |
| `grade(task, answer)` | Return `0` or `1`. The grader owns any checkout and execution sandbox. Never run a generated patch on the host merely because it parsed. |

The engine merges adjacent and overlapping spans, rejects inconsistent source text, sorts paths and test targets, and drops extraneous fields. The investigator must populate observations from trusted reads; no serializer can identify commentary smuggled into the source text itself. Keep costs, action budgets, task snapshots and instructions matched. Do not share hidden state across callbacks. The engine takes any rectangular matrix, including fresh self-replay on the diagonal.

## 3. Test a model on the 300 saved searches

```sh
python auxesis.py export --id sympy__sympy-15017 --file example-prompts.jsonl
python auxesis.py export --file all-prompts.jsonl
```

Each JSON line contains `id`, `investigator` and `prompt`. Pass **only** `prompt` to the writer, with the common [writer instruction](data/writer.txt) as its system prompt. Investigator and ID are routing fields. Do not give the writer `cases.json`: it contains evaluation labels. Exports recreate the public issue and observation text; issue paths and email addresses have been de-identified where necessary. Output uses exclusive creation to avoid overwriting prior runs.

To import results from any harness, emit one JSON object per task and cell. `answer` and `prompt_sha256` are optional. Only the four fields below are required.

```json
{"id":"sympy__sympy-15017","investigator":"O","writer":"my-model","passed":1}
```

Run `python auxesis.py score --file results.jsonl`. The scorer rejects duplicates, non-binary grades and unequal task sets. It cannot infer an entirely absent investigator or task: check your manifest first. A paid evaluation should checkpoint the provider response before grading, retain outage diagnostics separately and freeze its retry policy before collecting data.

## What is reproduced here

`python auxesis.py` checks archived pytest outcomes against the named regressions and controls and recomputes the nine counts and 18 paired tests. It does not invoke any model or rerun 900 patches. To run a new SWE study, supply an isolated grader backed by your own checkout or [SWE-bench harness](https://github.com/SWE-bench/SWE-bench). The original study used a targeted Windows-native test subset, **not** the official Docker grader. Changing the grader defines a new study. See [data provenance](data/README.md).
