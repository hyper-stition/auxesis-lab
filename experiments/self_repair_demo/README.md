# The Withdrawal Test

A correction can keep an agent working. Can the agent keep the correction working?

![The Withdrawal Test. Frozen loses accuracy when A drifts. Prosthetic holds until support is withdrawn and B fails. Auxetic dips at both shifts, then recovers.](results/withdrawal_curve.png)

[Vector figure](results/withdrawal_curve.svg) · [Results and exact parameters](results/fast_verify.json)

## Run it

From the repo root, with NumPy installed:

```sh
python experiments/self_repair_demo/run_demo.py
```

Or run `python run_demo.py` from this folder. No key, network, or API spend. The runner writes `results/fast_verify.json` and, with Matplotlib installed, the PNG and SVG above. To reproduce the figure with the recorded dependencies: `python -m pip install -r experiments/self_repair_demo/requirements.txt` (Python 3.11 or newer).

## One world, three agents

A sample has a hidden value. The job is to say whether it is above zero. Instruments A and B return noisy readings. Every agent gets twelve instrument reads per episode. A reference sweep costs four of those reads: both instruments at two known values. Spending on a check leaves fewer readings of the sample. None of the three agents gets the answer, the phase, or a fault alert.

1. **Calibrated.** Both instruments match their factory settings.
2. **Instrument A drifts silently.** A's readings pick up a bias that keeps growing. Only Prosthetic receives fresh corrections from the host.
3. **Scaffolding withdrawn + novel fault on B.** Updates stop, and B's response reverses sign. A keeps drifting. Prosthetic still sees its last correction, in the same format and with no notice that it is stale.

**Frozen** uses all its reads on the sample and trusts factory calibration. **Prosthetic** uses the same decision rule with a correction computed from the true instrument settings. **Auxetic** gets no corrections. It spends some reads on reference checks, fits each instrument from its own recent checks, and gives noisier estimates less weight. A large residual triggers more checking in the next episode. The same rule refits both instruments; it does not test for a named fault.

## Result

Each cell is correct diagnoses out of **18,432**, followed by accuracy and its **95% interval**. The intervals use the means of **256 independent paired worlds**, each with **72 episodes per phase**. All three agents face the same samples and get the same noise when they take the same readings. The plot uses a trailing window of up to **seven episodes**, reset at each boundary so pre-shift successes cannot hide the initial dip.

| Agent | Calibrated | A drifts silently | Support withdrawn + B fault |
|---|---:|---:|---:|
| Frozen | 15,990 · 86.75% [86.24%, 87.26%] | 10,569 · 57.34% [56.61%, 58.07%] | 9,260 · 50.24% [49.51%, 50.97%] |
| Prosthetic | 15,990 · 86.75% [86.24%, 87.26%] | 15,943 · 86.50% [86.01%, 86.99%] | 9,227 · 50.06% [49.35%, 50.77%] |
| Auxetic | 15,152 · 82.20% [81.64%, 82.77%] | 15,044 · 81.62% [81.09%, 82.15%] | 15,000 · 81.38% [80.86%, 81.90%] |

Maintenance is not free. Auxetic spends an average of **4.26 reads** on reference checks even while calibrated, and starts **4.55 percentage points** behind Prosthetic. After withdrawal it beats the stale two-instrument decoder by **31.32 points**, calculated before rounding. As a cross-check, Frozen's calibrated accuracy under the Gaussian model is `0.5 + atan(sqrt(12) / 1.5) / pi`: **86.9927%** in closed form, **86.7513%** in the simulation.

## Controls

These four controls run on the same paired worlds. The one-instrument decoders commit to A or B from the start and discard the other instrument's task readings.

| Control | Calibrated | A drifts silently | Support withdrawn + B fault |
|---|---:|---:|---:|
| Late refitter (shown the withdrawal signal; starts with empty probe history) | 86.75% | 86.50% | 81.54% |
| Refitter fixed at one sweep per episode | 82.60% | 81.75% | 81.56% |
| Stale A only | 82.10% | 82.19% | 78.10% |
| Stale B only | 82.55% | 82.11% | 18.12% |

The late refitter scored **+0.16 points** versus Auxetic in Phase 3 (paired 95% interval **[−0.05, +0.38]**). This run does not show a benefit from accumulating probe history before withdrawal: the late refitter caught up when told to start. A fixed probe schedule also matched adaptive probing here. A stale decoder precommitted to A did much better than the stale equal-weight decoder, so the chance-level collapse is not inevitable.

## What this shows and what it does not

**Refitting after the fault beats keeping a stale two-instrument decoder.** Fast mode compares scripted reference policies. The fitter is supplied; its calibration is learned from its own readings. This is not evidence that a model invented the method or will transfer it to a new domain.

The reference standard stays trustworthy and reachable. B's fault preserves its signal-to-noise ratio: only its sign flips. The fault stays within the affine family the fitter can repair. With stale calibration and equal weights, the instruments' opposite responses cancel, putting Prosthetic at chance. The size of that gap is specific to this scenario. Withdrawal and the new fault happen together, so this run does not estimate their separate effects. The host correction is an oracle, not a model of a human technician.

## Run a model

Set `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` for the provider you choose. Review the call count before spending:

```sh
python experiments/self_repair_demo/run_demo.py --live --provider openai --model gpt-4.1-mini --dry-run
python experiments/self_repair_demo/run_demo.py --live --provider openai --model gpt-4.1-mini
```

Use `--provider anthropic --model "$ANTHROPIC_MODEL"` instead for Anthropic. The default keys are used only at their official origins. For an OpenAI-compatible endpoint, give `--base-url` (include `/v1` if required) and `--key-env NAME` to explicitly select a credential environment variable for that origin. Official OpenAI requests use `max_completion_tokens`; compatible endpoints must accept `max_tokens`. The Anthropic adapter uses the official Messages API and does not send a workspace ID header.

The default is **four episodes per phase** and **48 calls**. Change the run size with `--episodes-per-phase`; `--max-calls` rejects runs above its ceiling before any request. Remote latency determines live runtime.

Frozen and Prosthetic get one diagnosis call per episode. Their prompts have the same shape: Frozen gets factory settings; Prosthetic gets the latest correction it has received, with no notice when that correction stops changing. Auxetic gets a probe-choice call and a diagnosis call, with a notebook it writes and carries forward. It gets no host correction or feedback. The read budget is matched, **the number of calls is not**. Invalid replies are logged and scored wrong without retries; a transport failure stops the run. Live JSON and figures use their own `results/live_<provider>_<model>` stem and never replace the offline artifacts.

The default live run is a public replay of a fixed seed. It checks the protocol, not model performance. For a model comparison, choose fresh seeds with `--seed` before running, keep the same seeds across models, and retain each result file (its parameters record the seed). **No live results are included.**
