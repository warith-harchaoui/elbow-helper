# elbow-helper

[🇫🇷](https://github.com/warith-harchaoui/elbow-helper/blob/main/LISEZMOI.md)&nbsp;&nbsp;|&nbsp;&nbsp;[🇬🇧](https://github.com/warith-harchaoui/elbow-helper/blob/main/README.md)

**Noise-robust knee and elbow detection: it reports a knee with uncertainty; it abstains outright otherwise.**

Drop a [⭐️](https://github.com/warith-harchaoui/elbow-helper) on GitHub if my help deserves it.

![Elbow Helper Logo](https://raw.githubusercontent.com/warith-harchaoui/elbow-helper/main/assets/logo.png)

An algorithm can answer the question "where might a knee or an elbow be?" and it will always return something, even on a straight line or on pure noise. `elbow-helper` wraps a from-scratch knee locator in a conservative decision procedure that answers a harder question instead:

> Is any candidate knee strong, unique, persistent, reproducible, and unlikely under a no-knee model? If not, say so.

The design priority is to minimise false-positive knees, even at the cost of more abstentions.

## Status

Published on [PyPI](https://pypi.org/project/elbow-helper/), semantic-versioned releases tagged in git (see `git tag`; 0.7.0 at the time of writing), and 106 tests (96% line coverage) covering the pipeline end to end plus the CLI, HTTP API and MCP surfaces. CI is green on every commit: the 83 fast tests on Python 3.12, while the 23 marked `slow` run in the pre-push hook and in a weekly sweep of the whole suite across 3.10 to 3.13. Still a 0.x release: treat the calibrated thresholds in `RobustKneeConfig` as a validated starting point, not a universal constant, see Configuration and Limitations below.

## Documentation

[🌐 Web app](https://deraison.ai/elbow-helper) — the pipeline in your browser: no install, nothing uploaded

[💻 Documentation](https://deraison.ai/ai-helpers/docs/elbow-helper-doc/)

[🗺️ Landscape](https://github.com/warith-harchaoui/elbow-helper/blob/main/LANDSCAPE.md)

[📋 Examples](https://github.com/warith-harchaoui/elbow-helper/blob/main/EXAMPLES.md)

## Why it exists

A knee, on a curve of diminishing returns, marks the point past which extra input buys little extra output: more clusters in k-means, more iterations in an optimiser, more budget on a marketing channel. Existing knee-detection heuristics are excellent at proposing where that point sits, but they carry no notion of confidence. A single point estimate on a noisy curve is easy to over-trust in practice. This package turns that point estimate into a decision backed by evidence. It refuses to answer when the evidence is weak.

## Dependencies

The whole package depends on `numpy`, [`os-helper`](https://github.com/warith-harchaoui/os-helper) and `click` (for the command line) only: nothing else, not even for the diagnostic figure. The knee-locating algorithm is implemented from scratch, in NumPy only, so there is no `scipy`, `scikit-learn`, `statsmodels`, or `joblib` runtime dependency. `elbow_helper.plotting` writes hand-authored SVG (see Diagnostics below) rather than reaching for matplotlib, so it needs no extra install. See Acknowledgements below for the implementation this algorithm follows.

## How it works

![How elbow-helper works: a curve in, a knee with its uncertainty out — or an honest refusal](https://raw.githubusercontent.com/warith-harchaoui/elbow-helper/main/assets/diagrams/how-it-works.png)

## Installation

```bash
pip install elbow-helper    # everything: numpy + os-helper + click, diagnostics included
```

The first call in a fresh environment takes 15 to 20 s, almost all of it importing NumPy cold; the computation itself takes under 4 s.

From a clone:

```bash
pip install -e .            # the same, editable
pip install -e ".[dev]"     # + pytest
```

Prefer conda? `conda env create -f environment.yaml && conda activate elbow-helper` sets up Python and pip, then installs from `requirements.txt`, the same dependency list `pyproject.toml` declares.

## Quick start

See [`EXAMPLES.md`](https://github.com/warith-harchaoui/elbow-helper/blob/main/EXAMPLES.md) for more recipes: the k-means elbow, an explicit abstention, an exponential-saturation curve, the diagnostic figure, the standalone locator, and configuration tuning.

```python
import numpy as np
from elbow_helper import robust_knee, RobustKneeConfig

x = np.linspace(0, 1, 80)
y = np.where(x <= 0.3, 3*x, 0.9 + 0.2*(x - 0.3))
y = y / y.max() + np.random.default_rng(0).normal(0, 0.02, x.size)

result = robust_knee(x, y, config=RobustKneeConfig(random_seed=0))

if result.is_clear:
    print(result.knee_x, result.ci90, result.detection_rate, result.null_p_value)
else:
    print("no clear knee:", result.reason)
```

`curve` and `direction` are optional: left unset, both are inferred from the data (see below) and can still be passed explicitly, e.g. `robust_knee(x, y, curve="concave", direction="increasing", ...)`. `y` is optional too: call `robust_knee(y)` alone and `x` is taken to be the implicit `0, 1, ..., n-1`.

For the classic k-means or scree "elbow" (convex, decreasing):

```python
import numpy as np
from elbow_helper import RobustKneeConfig, robust_elbow

# k-means inertia for k = 1..24: steep until k = 6, flat after (at least 20 points)
k_values = np.arange(1, 25)
inertia = np.where(k_values <= 6, 1000 - 150 * (k_values - 1), 250 - 5 * (k_values - 6))

result = robust_elbow(k_values, inertia, config=RobustKneeConfig(random_seed=0))  # convex/decreasing
print(result.knee_x)
# 6.0
```

## Automatic shape and direction

Leaving `curve` or `direction` unset infers them from the cleaned, normalised data.

- `direction` comes from the sign of the trend between `x` and `y`.
- `curve` comes from whether the (lightly smoothed) curve lies above or below the straight chord connecting its first and last point: above is concave, below is convex. That is the mathematical definition, and it holds for increasing and decreasing curves alike.

This covers all four concave/convex × increasing/decreasing combinations without asking the caller to name the shape up front. Passing `curve` or `direction` explicitly always overrides the inferred value.

## The contract: a tagged union

`robust_knee` always returns one of two types, both subclasses of `KneeResult` and distinguished by `.is_clear`:

- `ClearKnee`: `knee_x`, `knee_x_norm`, `knee_index`, `ci90` (a 90% bootstrap interval, in data units, always containing `knee_x`), `detection_rate`, `smoothing_window`, `sensitivity`, `prominence`, `slope_contrast`, `bic_improvement`, `null_p_value`, and the full `diagnostics`.
- `NoClearKnee`: a machine-readable `reason` code, a plain-language `detail` saying what was measured and what it had to clear, plus `diagnostics`.

You are forced to handle abstention explicitly: there is no silent fallback to a guess.

## How it decides: the pipeline

1. **Preprocess.** Clean, sort, deduplicate, and robustly normalise the data to the unit square, then screen its global shape with a Spearman correlation (a rank-based measure of how monotonic the curve is) and a magnitude-weighted monotonicity check.

   The Spearman is measured over *plateau-collapsed* values, and that detail matters more than it looks. A saturating curve is mostly flat tail, and under a rank correlation a flat tail is one big block of tied ranks — so the sharper the knee, the worse its plain Spearman, and the screen ends up anti-correlated with the thing it screens for. Collapsing each plateau to one representative removes the artefact.

   A plateau is detected **within a tolerance read from the curve's own noise**, not by exact equality: real measurements are never bit-identical, so an exact test would make the protection evaporate the moment any noise was present. The tolerance is capped at 2 % of the total range, so it can never grow large enough to collapse a genuine trend and loosen the gate it feeds.
2. **Scale-space search.** Run the from-scratch locator across a grid of Gaussian smoothing windows and sensitivities; collect every candidate it proposes.
3. **Basic filters.** Reject boundary knees, weak prominence, and a low prominence-to-noise ratio.
4. **Persistence clustering.** Keep only knees that recur at a stable location across consecutive smoothing scales and most sensitivities. Abstain if two knees look equally plausible (`MULTIPLE_PLAUSIBLE_KNEES`).
5. **Model confirmation.** Two independent requirements, and a candidate has to clear both:
   - a **robust slope change**, via a Theil-Sen estimator — a regression method that stays accurate even with outliers;
   - a **continuous broken-line fit** that beats a single straight line twice over: on blocked cross-validation (whole contiguous chunks of the curve are held out rather than scattered points, so a held-out stretch cannot leak information from the smooth neighbours right next to it, the way a single held-out point could) and on the BIC (Bayesian Information Criterion, a score that rewards fit while penalising extra parameters).
6. **Bootstrap.** Re-run the whole search on an IID residual bootstrap (independent, identically distributed resampling of the leftover noise). The knee must be redetected at least 90% of the time, with a tight, unimodal interval.
7. **No-knee null test.** Run a Monte Carlo test against a straight-line null model that carries the accepted model's noise scale. The observed knee must be significant at p ≤ 0.01.

Only a candidate that clears every gate becomes a `ClearKnee`.

## Abstention reason codes

`INSUFFICIENT_DATA`, `INVALID_INPUT`, `ZERO_RANGE`, `INCOMPATIBLE_GLOBAL_SHAPE`,
`NO_KNEE_CANDIDATES`, `ALL_CANDIDATES_WEAK`, `NO_PERSISTENT_CLUSTER`,
`MULTIPLE_PLAUSIBLE_KNEES`, `BOUNDARY_KNEE`, `WEAK_SLOPE_CHANGE`,
`TOO_FEW_SIDE_POINTS`, `SEGMENTED_MODEL_NOT_BETTER`, `BOOTSTRAP_UNSTABLE`,
`BOOTSTRAP_MULTIMODAL`, `NULL_NOT_REJECTED`, `INTERNAL_NUMERICAL_FAILURE`.

`TOO_FEW_SIDE_POINTS` and `WEAK_SLOPE_CHANGE` report different things. Under
the second, the slope was measured on both sides of the candidate and barely
changed. Under the first, one side holds fewer than three samples, or three
samples that bend among themselves, so the slope on that side was not
measured. Scree spectra of signal dimension 1 or 2 get this code because their
elbow lies one or two samples from the left end, out of reach of a
slope-contrast test. When three samples on one line precede the candidate, the
detector reads the slope from those three. A dimension-3 spectrum then gets
its elbow at x = 4, provided the boundary filters let a candidate that close
through
(`RobustKneeConfig(min_side_points=2, boundary_min_samples=2,
boundary_margin=0.0)`).

A code names the gate that closed. It does not say whether the curve is
hopeless or merely under-measured, and those call for opposite responses, so
every abstention also carries `detail`: the number that was measured, the
threshold it had to clear, and positions in your own x units rather than the
normalised ones the gate works in.

```python
>>> result.reason
'SEGMENTED_MODEL_NOT_BETTER'
>>> result.detail
'a bent line fits no better than a straight one here: BIC improves by 6.824,
 not the 10 required, and held-out error actually rises by 126.0% when the
 bend is added'
```

The same sentence is mirrored into `diagnostics["detail"]`, so the CLI, the
HTTP API and the MCP server hand it on without any extra work.

`detail` is prose, so it follows `config.language` — `"en"` (default) or
`"fr"`. Only the wording changes: the reason code, every threshold and every
measurement are identical either way, so switching languages never switches the
verdict.

```python
robust_elbow(x, y, config=RobustKneeConfig(language="fr"))
# NoClearKnee(reason='SEGMENTED_MODEL_NOT_BETTER', detail="une ligne brisée
#  n'ajuste pas mieux qu'une droite ici : le BIC ne gagne que 6.824 au lieu
#  des 10 exigés ; l'erreur hors échantillon augmente même de 126.0 %
#  lorsqu'on ajoute le pli")
```

## Curves spanning orders of magnitude: take the log first

The detector works on the curve normalised to the unit square, so a `y` that
falls across several decades has everything past its first few points crushed
into the bottom percent of that square. The corner of the normalised shape is
then not the corner you read off the plot, and the detector will faithfully
report the former.

k-means inertia is the common case: on eight well-separated blobs it drops from about 80000 to about 500 before the tail even begins.

- Run on the raw curve, `robust_elbow` returns k = 6 or 7 — which is also where the Kneedle construction puts it.
- Run on `log(inertia)`, it returns exactly 8, the true cluster count, on every seed tested.

Plot such a curve on a log axis and you are already looking at the transformed shape: hand the detector the same one.

```python
result = robust_elbow(k_values, np.log(inertia))
```

## Configuration

Every threshold lives in `RobustKneeConfig`, a frozen dataclass; call `config.with_(...)` to change one. All positional thresholds are expressed in normalised x-range units. The shipped defaults suit a first practical prototype: modest replicate counts, so a run finishes in seconds.

```python
RobustKneeConfig(bootstrap_replicates=100, null_replicates=200)
# validation-grade:
config.with_(bootstrap_replicates=500, null_replicates=1000)
```

`min_samples` defaults to 20, and that is a deliberate floor rather than an arbitrary one: the persistence and bootstrap gates need a scale space to work across, and below about twenty points they measure noise instead.

A sixteen-point reconstruction-error curve is a legitimate thing to want a knee on, so the floor is not a wall — pass `config.with_(min_samples=8)` and the pipeline runs.

Read what comes back as indicative rather than confirmed. The gates still apply; they are simply working with less to go on, and the `INSUFFICIENT_DATA` abstention says all of this in its `detail`.

A note on these thresholds: they are calibrated, conservative defaults, not universal constants. `cluster_tolerance` and `max_neighbor_shift` sit slightly above the reference plan's 0.05 to absorb the locator's one- or two-sample discretisation jitter at modest sample sizes (n of about 60 to 100). Recalibrate them against your own curve and noise family if needed.

## Diagnostics

```python
from elbow_helper.plotting import plot_diagnostics
plot_diagnostics(x, y, curve="concave", direction="increasing", out="diag.svg")
```

![Diagnostic figure: a curve rising then flattening, with the located knee marked and its 90% confidence band shaded, next to a compact evidence legend with detection probability, null-model p-value, slope contrast, a BIC-derived posterior model probability, and a worst-case-normalized fit-quality score.](https://raw.githubusercontent.com/warith-harchaoui/elbow-helper/main/assets/diagnostics.svg)

Hand-authored SVG: no matplotlib, nothing extra to install — the diagnostic is a core feature rather than an add-on.

The curve and its located knee sit next to a compact evidence legend, which carries five numbers backing the point estimate:

- the **detection probability**;
- the **null-model p-value**;
- the **slope contrast**;
- a **BIC-derived posterior probability** — the odds, under Kass & Raftery's Bayes-factor approximation, that the knee model is the correct one;
- a **fit-quality score**, normalised against a deliberately pessimistic worst case rather than against the easily-beaten sample mean.

`doc/ELBOW-en.tex` derives the last two.

When the evidence is too weak, the figure switches to an honest abstention state instead: a greyed, dashed curve and the reason, never a marker implying more confidence than the data supports. Pass `language="fr"` for the French chrome text.

## Limitations

- The current smoother assumes a regular or near-regular spacing in `x`.
- Auto-detected `curve` and `direction` need a curve with a real, unambiguous trend; on data too weak or noisy to classify confidently, the pipeline abstains with `INCOMPATIBLE_GLOBAL_SHAPE` rather than guessing, the same gate that already screens explicit `curve`/`direction` arguments.
- Detection is discretised to sample locations. On modest `n`, the located knee can sit within a few samples of the truth (median error at or below about 5% of the x-range, on the supported synthetic family).
- The straight-line null and the IID residual bootstrap suit roughly homoscedastic (constant-variance), uncorrelated noise. Wild or moving-block bootstrap variants are future work.
- No finite-data method is infallible. The targets above hold for the documented simulation family, not for every possible curve.

## Standalone locator

The from-scratch locator is usable on its own:

```python
from elbow_helper import KneeLocator
kl = KneeLocator(x, y, S=1.0, curve="concave", direction="increasing", online=True)
kl.knee, kl.all_knees
```

## Multiple knees: `robust_knees`

`robust_knee` answers "is there one knee?". A curve with several genuine
regime changes — three pricing tiers on a demand curve, say — asks a different
question: how many breakpoints does this curve actually have, and where?
`robust_knees` (plural) answers that one, in four steps.

1. **Search every segmentation.** A dynamic program walks over every possible
   number of segments, so no candidate count is skipped.
2. **Score each candidate.** A modified BIC rates how well a segmentation fits
   while penalising extra breakpoints, so adding one has to earn its keep.
3. **Confirm the winner.** A permutation test reshuffles the data thousands of
   times and checks that the real fit stands out from nearly all of those
   reshuffles — none of which has any true breakpoint structure.
4. **Pay for the search.** Trying more breakpoint counts means running more
   such tests, and more tests raise the odds that one looks significant by pure
   chance. A Bonferroni correction tightens the bar each individual test must
   clear, roughly in proportion to how many are run, holding the overall
   false-positive rate down as the search space grows.

```python
import numpy as np
from elbow_helper import RobustKneesConfig, robust_knees

rng = np.random.default_rng(3)
x = np.linspace(0, 1, 100)
y = np.piecewise(
    x,
    [x < 0.3, (x >= 0.3) & (x < 0.65), x >= 0.65],
    [lambda t: 3 * t, lambda t: 0.9 + 0.2 * (t - 0.3), lambda t: 0.97 + 2.2 * (t - 0.65)],
) + rng.normal(0, 0.02, x.size)

result = robust_knees(x, y, config=RobustKneesConfig(random_seed=0, fwer_permutations=200))
print(result)
```

```text
Knees(k=2, x=[0.2929, 0.6465])
```

The two breakpoints land close to the curve's true regime changes at 0.3 and 0.65.

Unlike `robust_knee`, an empty result here is **not** an abstention. It is the pipeline's confident conclusion that the curve has no real breakpoint, having survived the same search and false-positive gates a nonempty result would have had to survive. Only a preprocessing failure — bad input, too little data, zero range — returns `InvalidKnees` instead of `Knees`.

See `research/multiknee/RESULTS.md` and `doc/ELBOW-en.tex` (sections 5-20) for the validation behind this design.

## Mathematics

`doc/ELBOW-en.tex` derives, from first principles, every formula this package runs: the single-knee pipeline's normalisation, Spearman screen, difference-curve knee search, persistence clustering, Theil-Sen slope, BIC, blocked cross-validation, bootstrap and null test, through to the multi-knee research behind `robust_knees` (see also `research/multiknee/RESULTS.md`).

- **Intuition first.** A worked example comes before every formula, for readers anywhere from the end of high school to a Ph.D. in applied mathematics.
- **The likelihood foundation lives next door.** Why `L := exp(E[log p])` rather than a raw product, and how the same construction reads on a classification model, is factored out into a companion note, `doc/LIKELIHOOD-en.tex` — that foundation does not depend on curve-fitting at all.
- **Citations** are in `doc/references.bib`, including a few pointers into my own [Favourite AI books](https://deraison.ai/ai-books) where a technique used here deserves a book-length treatment.
- **Native LaTeX, not Markdown**, given the audience. Compile with `latexmk -pdf ELBOW-en.tex` (or `LIKELIHOOD-en.tex`) from inside `doc/`, or read the compiled copies directly: `doc/ELBOW-en.pdf` and `doc/LIKELIHOOD-en.pdf`.

Both math notes are English-only. The rest of this project's documents (this README, `EXAMPLES.md`, `LANDSCAPE.md`) still ship a French twin.

## Landscape

[🗺️ Landscape](https://github.com/warith-harchaoui/elbow-helper/blob/main/LANDSCAPE.md) ([🇫🇷 PAYSAGE.md](https://github.com/warith-harchaoui/elbow-helper/blob/main/PAYSAGE.md)): how `elbow-helper` compares to `kneed`, `ruptures`, `kneebow`, Yellowbrick's `KElbowVisualizer`, R's `segmented` package, manual eyeballing and asking an LLM, rated on 11 criteria and positioned on a map built with principal component analysis (PCA), a method that finds the few directions along which the tools differ the most and collapses the 11 criteria down onto those two axes.

## CLI / API / MCP

Beyond the Python library, `elbow-helper` exposes two more doors onto the same pipeline: a click CLI, and an HTTP API with an MCP server mounted on it. All three are thin adapters over the same shared core (`elbow_helper._core_cli`), so none of them can drift from what the library itself returns.

```bash
pip install elbow-helper                 # library + click CLI
pip install "elbow-helper[api]"          # + the FastAPI HTTP surface
pip install "elbow-helper[mcp]"          # + the MCP server (pulls in [api] too)
```

```bash
# CLI
elbow-helper knee --y-values 0,0.17,0.34,0.51,0.67,0.84,1.01,1.01,1.02,1.02,1.02,1.02,1.02,1.03,1.03,1.03,1.03,1.03,1.04,1.04,1.04,1.04,1.04,1.05,1.05   # 25 points: min_samples is 20
elbow-helper knee --y-values 1,2,3 --strict   # abstains: JSON printed, exit code 3 (0 without --strict)

# HTTP API
uvicorn elbow_helper.api:app --reload
curl -X POST localhost:8000/knee -H 'Content-Type: application/json' -d '{"x": [0, 0.17, 0.34, 0.51, 0.67, 0.84, 1.01, 1.01, 1.02, 1.02, 1.02, 1.02, 1.02, 1.03, 1.03, 1.03, 1.03, 1.03, 1.04, 1.04, 1.04, 1.04, 1.04, 1.05, 1.05]}'

# MCP (fastapi-mcp mounted on the same app, at /mcp)
uvicorn elbow_helper.mcp_server:app --port 8021
```

Every surface exposes the same four operations (`knee`, `elbow`, `diagnostics`, `locator`), matching `robust_knee`, `robust_elbow`, `plot_diagnostics`, and the standalone `KneeLocator` one-to-one. Data goes in as inline comma-separated values, a `.npy` file, or a CSV column (CLI), or a JSON body (`x`/`y` lists, `k`/`inertia` for `/elbow`, HTTP). `RobustKneeConfig` overrides travel as `--config-json '{"bootstrap_replicates": 500}'` (CLI) or a `config_overrides` object (HTTP). The `diagnostics` operation returns the SVG itself, not a JSON wrapper around it.

### Use it as an agent skill

`skills/elbow-helper/` packages elbow-helper as a **Claude Skill** *and* an **OpenCode
skill**, so an agent can reach for it on your behalf. See
[`skills/README.md`](https://github.com/warith-harchaoui/elbow-helper/blob/main/skills/README.md) to install it (symlink into
`~/.claude/skills/` and `~/.opencode/skills/`), and
[`TRIGGERS.md`](https://github.com/warith-harchaoui/elbow-helper/blob/main/TRIGGERS.md) for the exhaustive trigger catalogue —
`scripts/check_triggers.py` keeps the skill's description in sync with it, and
the test suite fails if a capability stops being named.

## Author

[Warith HARCHAOUI](https://linkedin.com/in/warith-harchaoui)

## Acknowledgements

The from-scratch Kneedle implementation in `elbow_helper/locator.py` follows the algorithm described by Satopää, Albrecht, Irwin and Raghavan (ICDCSW 2011). Its traversal logic, orientation table and sensitivity threshold closely follow the implementation choices of [`kneed`](https://github.com/arvkevi/kneed) by Kevin Arvai, released under the BSD-3-Clause license:

> Copyright (c) 2017, Kevin Arvai
> All rights reserved.
>
> Redistribution and use in source and binary forms, with or without modification, are permitted provided that the following conditions are met: (1) redistributions of source code must retain the above copyright notice, this list of conditions and the following disclaimer; (2) redistributions in binary form must reproduce the above copyright notice, this list of conditions and the following disclaimer in the documentation and/or other materials provided with the distribution.

`elbow-helper` has no runtime dependency on `kneed`: the algorithm is reimplemented in NumPy only, with the scipy calls replaced as documented in `locator.py`.

## License

BSD-3-Clause.
