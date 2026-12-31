# Changelog

All notable changes to `elbow-helper` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.8.0] - 2026-12-31

### Changed

- **os-helper 5.0.0 is the new minimum.** The web app build copies and removes its folders with os-helper (`copy_directory`, `remove_directory`, `temporary_folder`); the blocklist refresh downloads through `osh.http_request`, the figure script runs `rsvg-convert` under `osh.system`. The library itself still calls only functions the browser stub provides.
- **One alias for os-helper, `osh`**, in the command line and the plotting module: the suite's convention.

## [0.7.0] - 2026-12-29

### Changed (breaking)

- **`knee`, `elbow` and `locator` print one envelope, `{"ok", "data", "error"}`.** The result moves under `data`. An abstention is an answer, so `ok` stays true and `--strict` still exits 3. A failure, such as an unreadable series, sets `ok` to false and puts the exception type and its message in `error`. Read `.data.is_clear` where a script read `.is_clear`.

### Added

- **`elbow-helper knee --strict` and `elbow-helper elbow --strict`.** An abstention exits with code 3 (`ABSTAIN_EXIT_CODE`), the JSON printed either way. Without the flag the exit code stays 0. A shell script had to read the JSON to tell a knee from a refusal. Code 3 stays clear of click's usage error (2) and of a failure (1).

### Changed

- **Dependencies keep a floor only.** No requirement has an upper bound any more (`os-helper>=4.3.0` instead of `os-helper>=4.3.0,<5`). A cap published on PyPI stays frozen there, so each major of a sibling forced a release of this package before the two would install together.
- **The JSON envelope comes from os-helper.** The command line builds on `os_helper.envelope` from os-helper 4.4.0, which replaces this package's own copy. What it prints stays the same.
- **The Windows console fix comes from os-helper.** The cp1252 fix of the previous release now calls os-helper's `console_never_refuses_a_character()` in place of a local copy of that function. os-helper 4.3.0 is the new minimum.
- **The MCP (Model Context Protocol) surface runs on FastMCP.** Installing the `[mcp]` extra now pulls `fastmcp` in place of `fastapi-mcp` and its `mcp<2` cap, which clashed with every package needing version 2 of the `mcp` library. Python 3.11 and later get fastmcp 4, built on `mcp` 2.x, while Python 3.10 gets fastmcp 3, which stays on `mcp` 1.x. Every HTTP route is published as a tool at the same `/mcp` path, as before.

### Fixed

- **The quick start runs as written.** It starts with `pip install elbow-helper`, moving the editable installs, which assumed a clone, to "From a clone". It warns that the first call takes 15 to 20 s. The `robust_elbow` block defines its own data (k = 1..24, elbow at 6). A test runs the quick start in English and in French.
- **`elbow-helper-mcp` without its extra prints one line.** A missing extra ended in a traceback that buried the install command. The command, `--help` included, now prints that command (`pip install 'elbow-helper[mcp]'`) on one line and exits 1. A library import of the module raises `ImportError` as before.

## [0.6.0] - 2026-12-19

### Added

- **`Reason.TOO_FEW_SIDE_POINTS`.** The model-confirmation stage reported a candidate with too few samples on one side as `WEAK_SLOPE_CHANGE`, with the detail "the slope barely changes across the candidate: contrast 0 against 0.3 required". No slope had been measured; the stage had returned a contrast of 0 because the window held fewer than three samples. The new code says so. Its `detail` names the side and the sample count in English and French. `diagnostics["segment"]["slope_contrast"]` is `None` instead of 0, with `n_left` and `n_right` beside it. The web app shows a sentence for it in both languages.

### Fixed

- **Scree spectra of signal dimension 3 get their elbow at x = 4.** Near the left end, the slope window held two samples once the one next to the candidate was skipped, so the stage abstained. When exactly three samples remain on that side, the stage now reads the slope from all three, provided their two chord slopes agree within the 0.30 contrast it applies across the knee. If they disagree, the corner lies among them and the answer is `TOO_FEW_SIDE_POINTS`. Three stays the floor because a two-sample slope offers no straightness check. On a rank-1 spectrum of 40 eigenvalues a two-sample slope accepted x = 3 against a true corner at x = 2. With `RobustKneeConfig(min_side_points=2, boundary_min_samples=2, boundary_margin=0.0)`, dimensions 1 and 2 abstain with the new code while ranks 3, 4 and 6 come out exact on 40- and 200-eigenvalue spectra. The default config does not reach the new window, since its boundary filters keep five samples on each side of any candidate. The change was checked on 576 knee-free control curves: straight, flat, noise, lines at three noise levels, sorted noise, pure-noise scree spectra, at four lengths and eight seeds, through both doors. Both configs give the same answers as before the change, two false knees in 576 each, on the same sorted-noise curve.

## [0.5.1] - 2026-12-07

### Fixed

- **`--help` survives a redirected Windows console.** Redirected on Windows (`--help > help.txt`, a CI log), stdout takes the cp1252 code page, which has neither ⭐️ nor →, so the last line of the help killed the command with a `UnicodeEncodeError`. stdout and stderr now print `?` for a character the code page lacks; a test replays the `--help` of each console script on a cp1252 stream.

## [0.5.0] - 2026-11-23

### Added

- Every command line ends its `--help` on one line, after a blank one: `⭐️ on GitHub: https://github.com/warith-harchaoui/elbow-helper`. A test checks it for each console script. README.md and LISEZMOI.md carry one invitation to star the repository, right after the paragraph that says what the tool does.

### Changed

- Every module that logs declares `logger = logging.getLogger(__name__)` at the top and logs through it instead of `osh.info(...)`, so each record carries the module's dotted name rather than `os_helper`, and a CLI that configures its own package logger now sees them. Logging is still configured only in the entry point.
- Type hints use the modern syntax (`list[...]`, `X | None`) throughout; ruff UP006/UP007/UP035/UP045 now enforce it (the old exemption in pyproject.toml is gone).

## [0.4.3] - 2026-11-05

### Fixed

- **`elbow-helper-mcp --help` started a server on 8021 and never returned.**
  The entry point called uvicorn straight away and ignored its arguments. It
  is now a click command: `--help` answers, `--host` / `--port` override the
  bind, and a bare run serves on `127.0.0.1:8021` exactly as before. A test
  runs every console script with `--help`.
- **`TRIGGERS.md` and the skill's `references/triggers.md` are identical
  again**, and `scripts/check_triggers.py` and the skill test now fail when
  they differ. The catalogue also stops claiming the CLI reads "a CSV of two
  columns" (it takes `x` and `y` separately, as values, a `.npy` file or a
  CSV column) and names `click` among the core dependencies.

## [0.4.2] - 2026-11-05

### Fixed

- **The published package no longer cites a machine path.** A docstring in
  `elbow_helper._core_cli` named a directory on the author's machine; it now
  names the suite's coding charter by title, and a test refuses any machine
  path or hard-coded absolute path in the repository.

## [0.4.1] - 2026-10-31

### Fixed

- **The published metadata capped `os-helper<4`, so nobody installing from
  the index could reach 4.0.0.** The ceiling was raised in the repository on
  2026-10-31, but a wheel's `Requires-Dist` is frozen at upload: until this
  release the raised ceiling reached no installer at all, and a fresh resolve
  still pulled os-helper 3.1.0. This release is what carries the `<5` to the
  index. This package never calls `hashfile` or `hashfolder`, the two functions
  whose contract 4.0.0 changes, so the ceiling was the only thing in the
  way.

- **`requirements.txt` and the package metadata disagreed, and nothing
  compared them.** `click` was absent from `requirements.txt` although the command line
  has been core since the argparse door was dropped, so
  `pip install -r requirements.txt` built an environment whose CLI could
  not start; the `os-helper` floor there read `>=1.8` against the `>=2.0.0`
  the package demands.
  `tests/test_requirements_mirror_pyproject.py` now holds the two lists
  equal, and was checked red before it was committed.

### Documentation
- **Every example output was from 0.1.4 and none of it was still true.**
  `EXAMPLES.md` / `EXEMPLES.md` were last touched before three detector
  commits that moved where the knee lands, so the pasted numbers had drifted
  release by release with nothing to catch it: the saturating knee read 0.3418
  against a real 0.2785, the RC curve 1.98 tau against 1.644, the bug-discovery
  knee 10.75 against 10.5, and the queueing and cache examples claimed located
  knees at `rho = 0.605` and 691 items when the shipped defaults now abstain on
  both. Every snippet was re-executed and every output block replaced with what
  the run actually printed. Both files are now verified by running each block
  in document order and diffing against the pasted text, so the next drift is
  mechanically detectable rather than invisible.

  The two abstaining examples keep their subject and gain the honest version:
  the default verdict with its `detail`, then the single named threshold that
  buys a point estimate, so the trade is in the config rather than in a
  footnote. `examples/queueing_latency.py` and `examples/cache_hit_rate.py`
  were brought into line — both had trailing comments asserting a knee their
  own code no longer finds — and `examples/exponential_saturation.py`'s
  knee/tau note corrected from 1.9 to 1.6.

- **The spine of the three document pairs** now follows CODING.md rules 16-18.
  `EXAMPLES.md` / `EXEMPLES.md` gained `Table of Contents`, `Setup`,
  `Command line` and `Troubleshooting`; `LANDSCAPE.md` / `PAYSAGE.md` gained
  `Positioning map`, `When to pick what` and `Sources and as-of date`, and the
  star table now precedes the positioning prose rather than following it.

- **The landscape's claims about other people's software are sourced and
  dated.** Versions and declared dependencies for kneed, ruptures, kneebow,
  Yellowbrick and R's `segmented` were checked against each project's own
  published metadata on 2026-10-27. Two write-ups were wrong rather than
  merely undated: kneebow was described as dependency-light when it declares
  matplotlib and scikit-learn, and `KElbowVisualizer` was described as a
  visualizer that leaves the locating to the reader when `locate_elbow=True`
  is its default and runs the same Kneedle construction. `When to pick what`
  states plainly where this package is the wrong choice, short applied curves
  at the shipped defaults included.

- `EXAMPLES.md` had no language-switch links; both files carry the pair now.

### Fixed
- The French `INSUFFICIENT_DATA` message joined two clauses with `, et `,
  which the suite's writing charter forbids. It reads `, puis ` now. No reason
  code, threshold or measurement changed.

## [0.4.0] - 2026-10-25

### Changed
- **One command line, built with click.** `elbow-helper` now runs the click
  implementation; the argparse CLI and the `elbow-helper-click` twin are gone,
  with the `[cli]` extra. `click` is a core dependency, the CLI no longer being
  optional.

  `_load_series` moved from the deleted argparse module into `cli.py`: it is
  pure input parsing with no argparse in it, and the click CLI was already
  importing it across the module boundary — so deleting the file would have
  broken the surviving CLI.

- `cli_click.py` is now `cli.py`; `cli_argparse.py` is deleted.
- `os-helper` cap widened to `<4` (os-helper 3.0.0 dropped its own CLI).

### Fixed
- **A malformed `--y-csv` spec, and naming one side twice, were not usage
  errors.** `_load_series` raises a plain `ValueError` for both, and it escaped
  the command group: only the top-level `main()` wrapper caught it, so the
  mistake exited 1 with no usage line — and printed *nothing at all* under
  click's own test runner, which is how it stayed invisible. Both are
  `click.UsageError` now, exit 2 with the usage line, like the "no data given"
  case beside them.
- `--help` offered no `-h`, and the group docstring's numpydoc block **leaked
  into user-facing help**, rendered as one reflowed `"Parameters ----------
  verbose : int"` paragraph. A `\f` truncates the help where it should stop.
- `-V` had no short form.

### Tests
`ArgparseDoor` is gone from the cross-door suite, which now runs CLI + HTTP +
MCP. Three cases lived only on that door and were carried over rather than
deleted: the three file input formats (`--y-npy`, `--y-csv` with and without a
header), the two input-mistake errors above, and `--no-online` genuinely
clearing the flag — itself a regression test, from when argparse declared
`--online` as `store_true, default=True` and left no way to ask for `False`.

The `main()` wrapper test had to change trigger: it used bad input, which is a
usage error now and no longer reaches the wrapper. It fakes a failing core
instead, which is what the wrapper is actually for.

### Migration
`elbow-helper-click <cmd>` becomes `elbow-helper <cmd>`. `pip install
"elbow-helper[cli]"` fails on the unknown extra; plain `pip install
elbow-helper` carries the CLI.

## [0.3.0] — 2026-10-19

### Fixed

- **The plateau protection only worked on data that does not occur.**

  `_plateau_aware_spearman` exists because a saturating curve is mostly flat
  tail, a flat tail is a block of tied ranks under a rank correlation, and so
  **the sharper the knee the worse its plain Spearman** — the shape gate ends
  up anti-correlated with the thing it screens for. The remedy is to collapse
  each plateau to one representative, and the function did exactly that, using
  `np.diff(y) != 0`.

  That is an *exact* inequality. Real measurements are never bit-identical, so
  with any noise at all every neighbour differs, the collapse finds no runs,
  and the function falls back to the plain Spearman it exists to avoid.

  Measured on a hard knee — an 8-unit drop at x=10, then a flat tail:

  | σ | before | after |
  |---|---|---|
  | 0 | knee at 10 | knee at 10 |
  | **0.005** | **abstains** | knee at 10 |
  | 0.01 | abstains | knee at 10 |
  | 0.05 | abstains | knee at 9 |

  σ=0.005 against an 8-unit drop is a signal-to-noise ratio of 1600. ρ fell
  from −1.000 to −0.225 and the 0.60 gate rejected the curve. For a package
  whose first claim is noise-robustness, that was the mirror image of the
  failure it was built to prevent: not guessing on nothing, but refusing
  something obvious.

  Plateaus are now detected within a tolerance read from the curve's own
  noise (`2 × median(|diff|)`, which on a saturating curve is measured from
  the tail and so reads the noise rather than the drop), with two guards:

  - **capped at 2 % of the total range**, so a noise-derived tolerance can
    never grow large enough to collapse a genuine trend and thereby loosen
    the gate it feeds;
  - **runs anchored to their first value, not chained neighbour-to-neighbour**,
    so a slow drift of many tiny steps cannot accumulate into one plateau
    spanning the whole curve.

  Exactly-equal plateaus give a median step of 0, so the tolerance is 0 and the
  previous behaviour is recovered unchanged.

  Verified in both directions: the knee is now found at σ = 0 … 0.1, the
  docstring's own motivating case (a scree spectrum breaking at index 10 of
  200) passes at σ = 0, 0.02 and 0.05, and every curve that must still abstain
  — straight line, pure noise, constant, noisy ramp, two competing knees —
  still does, with the same reason codes.

## [0.2.0] — 2026-10-18

### Added
- **`RobustKneeConfig.language`**: the abstention `detail` is prose, so it now
  follows a language, `"en"` (default) or `"fr"`. Only the wording depends on
  it -- the reason code, every threshold and every measurement are identical
  either way, so switching languages never switches the verdict. The sentences
  live in `explain._STRINGS`, the same shape `plotting._STRINGS` already used
  for its chrome text; the logic deciding *which* clauses apply (which of four
  persistence gates failed, whether held-out error fell short or rose) stays
  written once, which it would not be if the phrasing were pushed out to each
  consumer. French joins clauses with a semicolon rather than a comma, and
  spaces its percent signs.
- **Web app**: the verdict panel shows the detail under the reason code, in the
  page's language -- `glue.analyze` passes the UI language into the config, so
  the engine writes the sentence and the page has nothing to translate.

### Changed
- **`LISEZ-MOI.md` is now `LISEZMOI.md`**, the name the other fourteen packages in
  the suite use. The hyphenated spelling is the better French; the unhyphenated one
  is what every sibling repository, and anyone scanning them, already expects. The
  web app's Markdown corpus referenced the old name in code, so that moved with it.
- **`os-helper` is pinned `>=2.0.0,<3`** instead of `>=1.8`, matching every
  other member of the suite. The old floor admitted an os-helper 1.x that
  predates the current `init_logging` / `folder_name_ext` surface this package
  calls, and the missing upper bound let a future 2.x-incompatible release
  resolve in unannounced -- a breakage that would surface as an AttributeError
  at run time rather than as a resolver error at install time.
- **`pyproject.toml` gains `[tool.ruff]`**, and `ruff` joins the `dev` extra.
  `.githooks/pre-push` blocks a push on `ruff check` or `ruff format`, but the
  project had no ruff configuration at all, so the gate enforced whatever the
  installed ruff happened to default to. Those defaults widened between
  releases and the repository went red with 292 findings in code nobody had
  touched. The configuration now states what this project lints for: `E4`,
  `E7`, `E9`, `W`, `F`, `I`, `B`, `BLE`, `C4`, `UP`, `RUF`, with the typing
  modernization rules (`UP006`/`UP035`/`UP045`) off because the package is
  written consistently the other way and converting it would be a
  six-thousand-line diff, and with `B905`, `RUF001`, `RUF002`, `RUF022` and
  `UP032` off for reasons stated at each one. Ruff is also held to Python
  files: 0.16 began reformatting Python blocks inside Markdown, which would
  have exploded the hand-written teaching examples in both READMEs and both
  EXAMPLES files. The 54 real findings that remained are fixed, including two
  implicit `Optional` annotations and five import blocks whose local helpers
  ruff had been sorting as third-party.

### Fixed
- **`bootstrap.bootstrap_knee`**: `ClearKnee.ci90` could exclude `ClearKnee.
  knee_x`. The point estimate comes from the scale-space cluster, while the
  interval came from the raw percentiles of the bootstrap replicates, which
  re-find the knee of the *smoothed* signal they are drawn from; nothing tied
  the two together. On the measurement suite 20 of 28 accepted knees came back
  with an interval excluding their own estimate, e.g. `knee_x=6.5` published
  next to `ci90=(7.5, 7.5)`. A caller cannot act on two contradictory numbers,
  and `plotting.py` drew the marker outside its own band. The bootstrap now
  reports the replicate *spread* translated onto the knee it qualifies: the
  width is bit-for-bit unchanged, so `max_ci90_width` gates exactly what it
  gated, and containment follows from `lo <= median <= hi` with no clamping.
  The displacement between the two reads stays visible as `median_shift`,
  measured against its own threshold. Now 0 of 30.
- **`config.fine_scale_span` 1 -> 0**: a cluster's location is read from its
  finest smoothing scale alone. Pooling the two finest scales does not average
  away a jitter, it splits the difference with a drift, and smoothing displaces
  a corner one way only. On curves whose breakpoint is unambiguous the finest
  scale alone is accurate to 0.18 samples on average against 0.50 for the pair.
  Exact plateaus are now recovered exactly (breakpoints at 21, 41, 61, 81
  reported as 21, 41, 61, 81, previously 21.5, 41.5, 61.5, 81) and the
  benchmark's exponentials match their Kneedle reference exactly.
- **`metrics.passes_basic_filters`**: the boundary margin is now the wider of
  `boundary_margin` (a fraction of the range) and the new
  `boundary_min_samples` (a count), because the two things it guards against
  scale differently. As a pure fraction it silently got stricter the longer the
  curve was: at n=200 a 0.10 margin discards the first 20 samples. Worse than
  missing an early knee, it rejected the knee at its true position while
  keeping the copy the coarse smoothing scales had dragged further in -- a
  200-point curve whose plateau begins at index 11 had candidates at 11, 13,
  14, 15 and 18 all thrown out, and answered 21. `boundary_margin` drops
  0.10 -> 0.03, calibrated by sweeping it against 160 no-knee control curves:
  the false-positive count is flat at 1/160 across 0.10 down to 0.01, so the
  margin was not buying conservatism, while detection saturates at 0.04.
  Exact-plateau recovery 4/5 -> 5/5 and factor-rank recovery 2/4 -> 4/4.

### Added
- **`NoClearKnee.detail` and `elbow_helper.explain`**: every abstention now
  carries a plain-language sentence naming the gate that closed, the value
  measured and the threshold it had to clear, with positions in the caller's
  own x units rather than the normalized ones the gate works in. A `Reason`
  code says *which* gate; it cannot say whether the curve is hopeless or merely
  under-measured, and those call for opposite responses. The sentence is
  mirrored into `diagnostics["detail"]`, so the CLI, HTTP API and MCP server
  carry it through `dataclasses.asdict` with no change of their own. `Reason`
  codes are untouched, so anything matching on them keeps working.
- **README / LISEZ-MOI**: a section on curves spanning orders of magnitude.
  The detector works on the curve normalized to the unit square, so a `y` that
  falls across several decades has everything past its first few points crushed
  into the bottom percent of that square, and the corner of *that* shape is not
  the corner the reader sees. k-means inertia is the common case: raw, it
  answers k=6-7 (where the Kneedle construction also puts it); on
  `log(inertia)` it answers exactly 8, the true cluster count, on every seed.
- **Static web app (`webapp/`)**: the site deployed at
  https://deraison.ai/elbow-helper, built on the standpoint model.
  `webapp/build.py` composes a relocatable `webapp/dist/`: the app page
  (`gui.html`, bilingual EN/FR with language and theme toggles) runs the real
  pipeline in the visitor's browser via Pyodide (`backend-pyodide.js` +
  `glue.py`; `os_helper_stub.py` stands in for os-helper, whose psutil
  dependency has no WebAssembly build). Seven presets reproduce the published
  examples seed for seed; the verdict, the diagnostic SVG and the evidence
  trail are computed client-side, with SVG/PNG export. The deployment carries
  the full SEO/GEO surface (canonical + Open Graph/Twitter head, JSON-LD,
  1200x630 OG card, favicon/PWA set, robots.txt, sitemap.xml, llms.txt,
  llms-full.txt, humans.txt plus the raw Markdown corpus) and the same
  lead-magnet gate as standpoint: a public bilingual landing (`index.php`),
  professional-email magic links (HMAC-signed, file-based, no database),
  cookie-gated serving of the app files through `gate/serve.php` and
  per-user JSONL activity logs. Both READMEs now link the web app.

## [0.1.7] - 2026-09-03

### Fixed
- **`candidates.generate_candidates`**: a failed `KneeLocator` construction at
  a given (smoothing window, sensitivity) grid point was silently swallowed
  (`except Exception: continue`) with no trace at all, unlike every other
  numerical-safety-net catch in this codebase (`pipeline.py`,
  `multi_pipeline.py`), which logs a warning and a diagnostic reason. A
  degenerate combination failing occasionally is expected and not logged at
  warning level, but a real regression breaking every grid point at once
  would have looked identical to "no knee found" with zero diagnostic
  signal. Now logged at debug level with the window/sensitivity pair and the
  exception message.

## [0.1.6] - 2026-08-24

### Fixed
- **`elbow_helper.smoothing.smooth_curve`** (`method="moving_average"`): an
  even smoothing window produced an asymmetric kernel, shifting the whole
  smoothed curve by half a sample (found by testing: a linear ramp's moving
  average, which should reproduce the ramp exactly at every interior point,
  came out shifted by +0.5 for even windows). The window is now forced to
  the nearest odd size below it, matching the always-odd Gaussian kernel's
  centering. Affects `preprocessing.infer_curve_direction` and
  `preprocessing._direction_violation_rate`, both of which call
  `smooth_curve` with an unrounded, possibly-even window
  (`max(5, n // 8)`), so this could bias the auto-detected `curve`/
  `direction` and the direction-violation screen on some curve lengths.
- Ralph Eyeball Loop pass on `doc/ELBOW-en.tex`/`doc/LIKELIHOOD-en.tex`:
  two real layout defects found and fixed by rendering every table and
  `tikzpicture` and inspecting it — a Laplace-approximation figure's curve
  labels running into the plotted line at its peak (re-anchored), and two
  words hyphenated mid-word inside a narrow table column (rewrapped at the
  word boundary). Both documents recompile with zero overfull/underfull/
  undefined-reference warnings.

### Changed
- CI restructured for speed: `pytest` and `ruff` now run as two separate,
  fast jobs on Python 3.12 for every push and pull request, instead of one
  job sweeping four Python versions. The full 3.10-3.13 compatibility
  matrix still runs, on a weekly schedule and on manual dispatch, so the
  version guarantee documented in `README.md`/`LISEZ-MOI.md` holds without
  slowing down the default gate.
- Added a `pre-push` git hook (`.githooks/pre-push`, opt in via `git config
  core.hooksPath .githooks`, documented in the new `CONTRIBUTING.md`) that
  blocks a push on a lint or test failure locally, running `ruff check`,
  `ruff format --check`, and the full `pytest` suite before CI ever sees
  the commit.
- Consolidated the test suite from 114 tests to 85, with higher coverage
  (69 missed lines instead of 76, out of 1793). `test_cli_argparse.py`,
  `test_cli_click.py`, `test_api.py`, and `test_mcp_server.py` — 45 tests
  that mostly hand-duplicated the same handful of scenarios (a clear knee
  accepted, the y-only shorthand, elbow rejecting that shorthand,
  diagnostics returning an SVG, the locator's raw payload) once per door —
  are now `test_doors.py`: one behavioral test per scenario that drives
  every door (argparse CLI, click CLI, HTTP API, MCP) through a small
  adapter, so each scenario verifies parity across the whole surface
  instead of whichever doors someone remembered to copy it into.
  `test_doctests.py`'s five one-per-module tests are now one loop. Two new
  tests close a real coverage gap in `pipeline.py`'s bootstrap/null-test
  gate-failure paths and its numerical-safety-net exception handler,
  previously only 83% covered.

## [0.1.5] - 2026-08-17

### Fixed
- **`KneeLocator`** raised spurious NumPy `RuntimeWarning`s on degenerate
  curves: a single-point curve triggered `"Mean of empty slice"` computing
  the sensitivity threshold's mean step (never actually reached by a
  single-point curve, so `0.0` is a safe stand-in), and a constant or
  single-point curve's min-max normalization divided by a zero range
  (`0/0 = NaN` by design, correctly propagating to an abstain, but noisy).
  Both warnings are now suppressed without changing the abstain behavior;
  a regression test turns `RuntimeWarning` into an error to prove it.

### Documentation
- Glossed previously-bare technical terms (blocked cross-validation, the
  Bonferroni-gated permutation test, PCA) in `README.md`/`LISEZ-MOI.md`,
  and removed punctuation-dash asides from five module docstrings' prose.

## [0.1.4] - 2026-08-16

### Fixed
- **`elbow_helper.plotting.render_svg_multi`** (and `plot_multi_diagnostics`):
  an empty `(x, y)` crashed with `"zero-size array to reduction operation
  minimum which has no identity"` on `x.min()`; a length-mismatched
  `(x, y)` crashed with `IndexError` while sorting `y` by `x`'s own index
  order. Both failures hit before `robust_knees` ever got a chance to
  abstain with a clean reason code, the same failure mode CHANGELOG 0.1.3
  already fixed once for `KneeLocator`. Both inputs now render the abstain
  card instead.
- **argparse CLI**: `elbow-helper locator --online` was declared with
  `action="store_true", default=True`, so the flag could only ever leave
  `online` at its default `True`; there was no way to pass `online=False`
  through this CLI, unlike the click twin's `--online/--no-online` pair.
  Now uses `argparse.BooleanOptionalAction`, so `--online`/`--no-online`
  both work and match the click twin.
- **Docs**: `README.md`, `LISEZ-MOI.md`, `EXAMPLES.md`, `EXEMPLES.md`, and
  `PAYSAGE.md` still linked to `doc/ELBOW-fr.tex` / `doc/LIKELIHOOD-fr.tex`
  and their compiled PDFs, removed from `doc/` earlier this session when
  the math notes' scope narrowed to English only. Updated every reference
  to point at the English notes, with `LISEZ-MOI.md`/`EXEMPLES.md`/
  `PAYSAGE.md` now stating plainly that the math notes are English-only
  while the rest of the docs keep their French twin. Also cleaned the same
  dangling `ELBOW-fr.tex` mentions out of code comments/docstrings in
  `src/elbow_helper/plotting.py`, `tests/test_multiknee.py`, and
  `tests/test_real_world_examples.py`.

### Added
- **`tests/test_cli_argparse.py`**: `_load_series`'s `--*-npy`/`--*-csv`
  loading paths (shared by both CLI doors) and the x-only shorthand
  branch of `_xy_from_args` had no test in either CLI's test file.
  `cli_argparse.py` is now at 100% line coverage (was 77%).
- **`tests/test_plotting.py`**: `elbow_helper.plotting` (334 statements, the
  package's largest module) had no dedicated test file, only indirect
  coverage through the CLI's `diagnostics` subcommand and its own module
  doctests. Added direct tests for `render_svg`'s clear/abstain/
  `raw_axis`+`log_y` paths, `render_svg_multi`'s valid/invalid paths (the
  two crashes above were both found writing these), and the `out=`
  file-writing branches of `plot_multi_diagnostics`/
  `plot_diagnostics_panels`.
- **`tests/test_doctests.py`**: the `>>> ...` examples embedded in
  `_core_cli.py`, `cli_argparse.py`, `plotting.py`, `api.py`, and
  `mcp_server.py` were never actually executed by `pytest -q`
  (`pyproject.toml` scopes `testpaths` to `tests/` with no
  `--doctest-modules`), so they could drift from real behaviour
  unnoticed. Now run via `doctest.testmod` as part of the regular suite.

## [0.1.3] - 2026-08-15

### Fixed
- **`KneeLocator`**: an empty `(x, y)` input used to surface as a confusing
  `"zero-size array to reduction operation minimum which has no identity"`
  deep inside curve normalization, instead of a clear error at the actual
  boundary. Now raises `ValueError` immediately. Reachable via the
  unguarded `/locator` HTTP route and the CLI `locator` subcommand (unlike
  `robust_knee`/`robust_elbow`, which have their own numerical-safety net).
- **API**: `/locator`'s `ValueError` (e.g. the empty-input case above)
  collapsed into FastAPI's generic 500. Added a `ValueError` exception
  handler mapping it to 400.
- **CLI**: a library exception now prints one clean `Error: ...` line to
  stderr and exits 1, instead of a raw Python traceback, on both CLI
  twins. `elbow-helper-click`'s console-script entry point now points at a
  new `cli_click.main()` wrapper (was the bare `cli` group).

## [0.1.2] - 2026-08-14

### Added
- **`requirements.txt` / `requirements-dev.txt` / `environment.yaml`**, bringing
  the project in line with the rest of the suite's manifests. `requirements.txt`
  mirrors `pyproject.toml`'s `[project].dependencies`; `requirements-dev.txt`
  points at the `[dev]` extra; `environment.yaml` is a minimal conda env that
  hands off to `requirements.txt`, so it never drifts out of sync. README.md /
  LISEZ-MOI.md's Installation sections now mention the conda path.
- **`robust_knees` section in README.md / LISEZ-MOI.md**: the plural multi-knee
  API was fully public and tested but only mentioned in passing. Added a
  concise section to both, output verified against the actual code.

### Fixed
- **Three stale example outputs in `EXAMPLES.md` / `EXEMPLES.md`** no longer
  matched `examples/*.py`'s current behavior despite identical code and seed:
  `clear_knee.py` (`knee_x` 0.304 to 0.3418), `kmeans_elbow.py` (`knee_x` 8.0
  to 9), `no_knee.py` (abstention reason `INCOMPATIBLE_GLOBAL_SHAPE` to
  `NO_PERSISTENT_CLUSTER`). Updated all three to the verified current output.

## [0.1.1] - 2026-08-09

### Changed

- **CI ran `ruff check` but never `ruff format --check`**, so formatting
  drifted across 36 test files (line wrapping). Reformatted the tree and
  added the missing CI step.

## [0.1.0] - 2026-08-09

First public release: tagged, GitHub-released, and published to PyPI.

### Added
- **`doc/LIKELIHOOD-en.tex` / `doc/LIKELIHOOD-fr.tex`**, a new companion note
  factoring out the general likelihood foundation from `ELBOW-en.tex` /
  `ELBOW-fr.tex`, since that foundation does not depend on curve-fitting:
  why `L := exp(E[log p])` rather than the textbook raw product; Jensen's
  inequality and Shannon entropy; a temperature-indexed refinement
  (power-tilted families, Rényi entropy, the free-energy/entropy
  Legendre-transform dictionary borrowed from equilibrium statistical
  mechanics); Cramér's large deviations and the Chernoff information
  (distinguished from the Chernoff-Stein lemma); Wald's martingale and
  the Sequential Probability Ratio Test; a full estimator analysis of
  $L$ (bias and variance via the delta method, verified by Monte Carlo
  simulation) alongside a proof that the raw product is not an
  estimator of anything fixed; and two worked instantiations, each with
  its own generative-model diagram and a dedicated figure: categorical
  classification (a 45-example, 3-class simulation) and regression under
  Gaussian noise (conditional-density bells drawn on the fitted line).
  `ELBOW-en.tex` / `ELBOW-fr.tex`'s own Section 1 now states the Gaussian
  instantiation directly and points to the companion note for the
  general theory; `references.bib` gains `cramer1938`, `chernoff1952`,
  `wald1945`, `mackay2003information` and `touchette2009`. New figures
  `temperature_sweep`, `classification_density` and `regression_density`
  (EN+FR). `README.md` / `LISEZ-MOI.md` updated to reference both new
  documents.
- **`MATH-en.tex` / `MATH-fr.tex` renamed to `ELBOW-en.tex` /
  `ELBOW-fr.tex`** (`git mv`, history preserved), a clearer name for the
  project's own mathematics note; every reference across `doc/`, `src/`,
  `tests/`, `README.md`, `LISEZ-MOI.md`, `CHANGELOG.md`, `EXAMPLES.md`,
  `LANDSCAPE.md` and `PAYSAGE.md` updated accordingly. The four
  `research/multiknee/RESULTS.md` citations in `ELBOW-en.tex` /
  `ELBOW-fr.tex` were replaced by inline verified numbers and a new
  two-panel comparison figure (`multiknee_comparison`, EN+FR: exact-k
  accuracy ranked across ten DP/greedy times BIC/mBIC/ICL/FWER
  combinations, and false-positive rate on flat data), citing
  `research/multiknee/compare.py` instead of the static summary file.
- **CLI, HTTP API, and MCP surfaces**, mirroring the `ai-helpers` suite's
  standard architecture (the suite's `CODING.md` §19-§23): a new
  `elbow_helper._core_cli` shared core (`do_knee`/`do_elbow`/
  `do_diagnostics`/`do_locator`, JSON-safe serialization of `ClearKnee`/
  `NoClearKnee` including numpy-scalar coercion) backs four adapters:
  `cli_argparse.py` (always installed; subcommands `knee`/`elbow`/
  `diagnostics`/`locator`, three ways to pass a curve: inline comma-separated
  values, a `.npy` path, or a CSV column), `cli_click.py` (`[cli]` extra,
  identical commands), `api.py` (`[api]` extra, FastAPI; each route carries
  an explicit `operation_id`), and `mcp_server.py` (`[mcp]` extra,
  `fastapi-mcp` mounted on a copy of the API app; never a standalone tool
  server). New console scripts `elbow-helper`, `elbow-helper-click`,
  `elbow-helper-mcp`. New tests: `test_cli_argparse.py`, `test_cli_click.py`,
  `test_api.py`, `test_mcp_server.py`. New README.md/LISEZ-MOI.md "CLI / API
  / MCP" section. `pyproject.toml` description/keywords also had a stray
  pre-Acknowledgements "Kneedle" mention cleaned up (missed by the earlier
  sweep; `.toml` wasn't in that pass's file-type filter).
- **`EXAMPLES.md`**: a runnable cookbook (a clear knee, the k-means elbow, an
  explicit abstention, a `1 - exp(-t/tau)` saturation curve, a queueing-
  latency capacity-planning knee, cache-sizing diminishing returns, a
  release-engineering "when to stop testing" knee, the diagnostic figure,
  the standalone locator, configuration tuning), linked from both README.md
  and LISEZ-MOI.md, each generated figure now embedded directly in the page.
  `examples/exponential_saturation.py`, `examples/queueing_latency.py`,
  `examples/cache_hit_rate.py` and `examples/bug_discovery_rate.py` added
  alongside the existing example scripts.
- **Four new worked-example sections in `ELBOW-en.tex` / `ELBOW-fr.tex`**:
  an exponential-saturation knee (`1 - exp(-t/tau)`, matching
  `examples/exponential_saturation.py`), a convex/increasing queueing-
  latency knee (`examples/queueing_latency.py`), a concave/increasing
  cache-sizing knee built from a Michaelis-Menten curve rather than an
  exponential (`examples/cache_hit_rate.py`), and a convex/decreasing
  release-engineering knee (`examples/bug_discovery_rate.py`), each with
  its own generated figure. Fixed a real `elbow_helper.plotting.render_svg`
  layout bug surfaced by the queueing-latency and exponential-saturation
  figures: the knee callout pill could overlap the fixed evidence-legend
  box whenever the knee sat high and left-of-center (an early-saturating or
  fast-rising curve); the callout now falls back to sit left of the legend
  when the two would collide.
- **`robust_knee`**: a conservative wrapper around a from-scratch difference-curve
  implementation. Reports a knee with an uncertainty estimate, or explicitly
  abstains, rather than always returning a point estimate on a noisy or
  knee-less curve. The whole package depends on `numpy` + `os-helper` only.
- **`robust_knees`** (multi-knee API): segmentation-based detection of
  multiple knees along a curve, with a full bilingual (FR/EN) mathematical
  writeup and real-world worked examples (k-means, PCA).
- Bilingual competitive-landscape page (`LANDSCAPE.md` / `PAYSAGE.md`), with
  the positioning map generated via `standpoint` (replacing an earlier
  Vega-Lite quadrant chart).

### Changed
- **`elbow_helper.plotting` no longer uses matplotlib.** `plot_diagnostics`
  now renders a hand-authored, self-contained SVG (Catmull-Rom spline, house
  palette, additive dark-mode block; no runtime image library) instead of a
  four-panel matplotlib figure. The `[plot]` extra is gone: diagnostics are a
  **core** feature, nothing extra to install. The new figure shows the curve
  with the located knee and its 90% CI band (or an honest greyed/dashed
  abstention state with the reason, when the evidence is too weak) next to a
  compact evidence legend: detection probability, null-model p-value, slope
  contrast, and a BIC-derived posterior model probability. That last number
  is not the raw `bic_improvement` nats: a raw ΔBIC has no natural
  ceiling, so it is converted through Kass and Raftery's (1995) Bayes-factor
  approximation (`BF ~= exp(bic_improvement / 2)`, posterior probability
  `BF / (1 + BF)`) into a bounded [0, 1] reading, e.g. "99.9%", that means
  the same thing regardless of curve length or noise scale
  (`ClearKnee.bic_improvement` itself is untouched, still raw nats, still
  the same public API field). Supports `language="fr"`.
  `examples/diagnostic_plot.py` and the README/LISEZ-MOI.md Diagnostics
  sections updated to match, with a real generated figure
  (`assets/diagnostics.svg`) embedded in both.
- **`MATH-en.md` / `MATH-fr.md` replaced by `ELBOW-en.tex` / `ELBOW-fr.tex`**:
  the mathematics writeup is now native LaTeX (`amsmath`, `natbib` against
  `references.bib`, numbered equations, a proper table of contents) rather
  than markdown, given the target audience (readers from the end of high
  school through a Ph.D. in applied mathematics). Compile with
  `latexmk -pdf` (or `pdflatex` + `bibtex` + `pdflatex` ×2); `ELBOW-en.pdf` /
  `ELBOW-fr.pdf` are the checked-in compiled copies. Every reference to the
  old `.md` filenames (README, LISEZ-MOI.md, LANDSCAPE.md, PAYSAGE.md, and
  source docstrings) updated to point at the `.tex` sources.
- **The locator module and its test file renamed for naming consistency**
  (`src/elbow_helper/locator.py`, `tests/test_locator.py`), and every
  prose mention of the algorithm's name across the codebase, tests, README,
  LISEZ-MOI.md, LANDSCAPE.md, PAYSAGE.md and the ELBOW-en/fr.tex writeups
  reworded to describe it generically ("the locator", "the difference-curve
  method", ...). The name now appears exactly once per language, in the
  README/LISEZ-MOI.md Acknowledgements section, where the original paper is
  cited by title. No public API change: `KneeLocator`, `KneeCandidate` and
  every other exported name were already free of the word.

### Fixed
- CI push trigger was scoped to `branches: [main]` while the repo's actual
  default branch is `master`; the test workflow had never once run on a
  real push. Corrected to `master`.
- `requires-python = ">=3.9"` while the hard dependency `os-helper` requires
  `>=3.10` on every published version, so the 3.9 CI matrix leg could never
  resolve. Dropped 3.9, floor is now `>=3.10`.
- Assorted `ruff` cleanup: unused imports (`dataclasses.field`,
  `typing.Callable`/`Tuple`/`Optional`) and dead local variables in the
  `research/multiknee/` prototype scripts and `elbow_helper/clustering.py`.

