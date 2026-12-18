# The Withdrawal Test

The Withdrawal Test compares calibration policies for two noisy instruments. One instrument drifts, then host updates stop as the other instrument’s response reverses. The checked-in results come from scripted reference policies run over 256 paired worlds and are recorded in `results/fast_verify.json`. Live API execution is wired in [`live.py`](live.py); no live results are included.

![Diagnostic accuracy across three phases. The fixed-calibration policy declines when instrument A drifts, while the host-corrected policy remains near 87%. Once host updates stop and instrument B’s response reverses, both are near 50%. The self-calibrating policy dips at both transitions and recovers to about 81% by the last phase.](results/withdrawal_curve.png)

*Figure 1. Trailing diagnostic accuracy over up to seven episodes, with the window reset at each phase boundary. The line labels correspond to the identifiers under [One world, three agents](#one-world-three-agents).*

[Vector figure](results/withdrawal_curve.svg) · [Results and exact parameters](results/fast_verify.json)

## Run it

From the repo root, with NumPy installed:

```sh
python experiments/self_repair_demo/run_demo.py
```

Or run `python run_demo.py` from this folder. The command runs offline without credentials or API calls. The runner writes `results/fast_verify.json` and, with Matplotlib installed, the PNG and SVG above. To reproduce the figure with the recorded dependencies: `python -m pip install -r experiments/self_repair_demo/requirements.txt` (Python 3.11 or newer).

## One world, three agents

A sample has a hidden value. The job is to say whether it is above zero. Instruments A and B return noisy readings. Every agent gets twelve instrument reads per episode. A reference sweep costs four of those reads: both instruments at two known values. Spending on a check leaves fewer readings of the sample. None of the three agents gets the answer, the phase, or a fault alert.

The episodes fall into three phases:

1. Both instruments begin at their factory settings.
2. An unannounced bias in instrument A’s readings grows over time. The host-corrected policy alone receives updated calibration.
3. Host updates stop as instrument B’s response reverses sign. A keeps drifting, and the host-corrected agent still sees its last correction, in the same format and with no notice that it is stale.

The fixed-calibration agent uses all its reads on the sample and trusts factory calibration. The host-corrected agent uses the same decision rule with a correction computed from the true instrument settings. The self-calibrating agent gets no corrections. It spends some reads on reference checks, fits each instrument from its own recent checks, and gives noisier estimates less weight. A large residual triggers more checking in the next episode. The same rule refits both instruments; it does not test for a named fault.

The code, saved results and figure label these policies `Frozen` (fixed-calibration), `Prosthetic` (host-corrected) and `Auxetic` (adaptive self-calibrating).

## Result

Each cell is correct diagnoses out of 18,432, followed by accuracy and its 95% interval. The intervals use the means of 256 independent paired worlds, each with 72 episodes per phase. All three agents face the same samples and get the same noise when they take the same readings. The plot uses a trailing window of up to seven episodes, reset at each boundary so pre-shift successes cannot hide the initial dip.

| Agent | Calibrated | A drifts silently | Support withdrawn + B fault |
|---|---:|---:|---:|
| Fixed-calibration | 15,990 · 86.75% [86.24%, 87.26%] | 10,569 · 57.34% [56.61%, 58.07%] | 9,260 · 50.24% [49.51%, 50.97%] |
| Host-corrected | 15,990 · 86.75% [86.24%, 87.26%] | 15,943 · 86.50% [86.01%, 86.99%] | 9,227 · 50.06% [49.35%, 50.77%] |
| Self-calibrating | 15,152 · 82.20% [81.64%, 82.77%] | 15,044 · 81.62% [81.09%, 82.15%] | 15,000 · 81.38% [80.86%, 81.90%] |

During the calibrated phase, the self-calibrating policy spends an average of 4.26 reads per episode on reference checks and scores 4.55 percentage points below the host-corrected policy. After withdrawal it scores 31.32 points above the stale two-instrument decoder, using unrounded scores. For the fixed-calibration policy, the Gaussian model gives `0.5 + atan(sqrt(12) / 1.5) / pi`, or 86.9927% accuracy while calibrated; the simulation gives 86.7513%.

## Controls

These four controls run on the same paired worlds. The one-instrument decoders commit to A or B from the start and discard the other instrument's task readings.

| Control | Calibrated | A drifts silently | Support withdrawn + B fault |
|---|---:|---:|---:|
| Late refitter (shown the withdrawal signal; starts with empty probe history) | 86.75% | 86.50% | 81.54% |
| Refitter fixed at one sweep per episode | 82.60% | 81.75% | 81.56% |
| Stale A only | 82.10% | 82.19% | 78.10% |
| Stale B only | 82.55% | 82.11% | 18.12% |

After withdrawal, the late refitter scored 81.54% versus 81.38% for the adaptive self-calibrating policy (Auxetic). The estimated difference was +0.16 percentage points (paired 95% CI [−0.05, +0.38]). The interval allows a small advantage in either direction. The policy with a fixed probe schedule scored 81.56%. The stale decoder precommitted to instrument A scores 78.10%, showing that chance-level accuracy depends on how the two instruments are combined.

## What this shows and what it does not

In this scenario, refitting after the fault improves accuracy relative to retaining the stale two-instrument calibration. Fast mode supplies the fitting procedure and estimates calibration from the policy’s own readings. Model invention of the procedure and transfer to another domain are outside the scope of the simulation.

The reference standard stays trustworthy and accessible. Instrument B’s fault reverses its gain, preserving its signal-to-noise ratio and staying within the affine family the fitter can repair. With stale calibration and equal weights, the sample-dependent parts of the instruments’ responses cancel, making the host-corrected policy’s accuracy close to chance. The gap is specific to this scenario. The two changes occur together, leaving the separate effects of the withdrawal and the fault unresolved. The host supplies the simulator’s true instrument settings; human calibration work is outside the model.

## Run a model

Live execution is implemented in `live.py` and driven by `run_demo.py --live`. The unit tests exercise it with stubbed replies only, and the repository holds no live results. Set `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` for the provider you choose. Review the call count before spending:

```sh
python experiments/self_repair_demo/run_demo.py --live --provider openai --model gpt-4.1-mini --dry-run
python experiments/self_repair_demo/run_demo.py --live --provider openai --model gpt-4.1-mini
```

Use `--provider anthropic --model "$ANTHROPIC_MODEL"` instead for Anthropic. The default keys are used only at their official origins. For an OpenAI-compatible endpoint, give `--base-url` (include `/v1` if required) and `--key-env NAME` to explicitly select a credential environment variable for that origin. Official OpenAI requests use `max_completion_tokens`; compatible endpoints must accept `max_tokens`. The Anthropic adapter uses the official Messages API and does not send a workspace ID header.

The default is four episodes per phase and 48 calls. Change the run size with `--episodes-per-phase`; `--max-calls` rejects runs above its ceiling before any request. Remote latency determines live runtime.

The fixed-calibration and host-corrected agents get one diagnosis call per episode. Their prompts have the same shape: the first gets factory settings; the second gets the latest correction it has received, with no notice when that correction stops changing. The self-calibrating agent gets a probe-choice call and a diagnosis call, with a notebook it writes and carries forward. It gets no host correction or feedback. The policies share a read budget and differ in the number of calls. An invalid reply produces a logged error and an incorrect episode score without a retry. A transport failure stops the run. Live JSON and figures use their own `results/live_<provider>_<model>` stem and never replace the offline artifacts.

The default live run uses a public, fixed seed to check the protocol. For a model comparison, choose fresh seeds with `--seed` before running, use the same seeds across models and retain each result file (its parameters record the seed).
