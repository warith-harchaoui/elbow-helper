"""Knees close to the left end of a curve: scree spectra of small rank.

A PCA scree spectrum of signal dimension ``d`` bends at ``x = d + 1``, a few
samples from the left end. The slope window there runs off the data. These
tests pin what the detector says about such knees: it finds the ones its
slope test can measure, it names the ones it cannot with
``TOO_FEW_SIDE_POINTS`` rather than claiming the slope barely changed, and the
edge window it uses for them lets no knee-free curve through.

Author
------
Warith Harchaoui, <warithmetics@deraison.ai>
"""

from __future__ import annotations

import numpy as np
import pytest

from elbow_helper import ClearKnee, NoClearKnee, Reason, RobustKneeConfig, robust_elbow
from elbow_helper.segmented import _edge_window_bends, _side_mask

# The config a scree user reaches for: let candidates sit two samples from
# the end. Replicate counts are the fast fixture's.
EDGE = RobustKneeConfig(
    min_side_points=2,
    boundary_min_samples=2,
    boundary_margin=0.0,
    random_seed=0,
    bootstrap_replicates=80,
    null_replicates=150,
)


def scree(d: int, p: int) -> tuple[np.ndarray, np.ndarray]:
    """Eigenvalues of a rank-``d`` signal in ``p`` dimensions, descending."""
    rng = np.random.RandomState(0)
    q, _ = np.linalg.qr(rng.randn(p, d))
    x = (rng.randn(300, d) * np.linspace(12, 8, d)) @ q.T + 0.3 * rng.randn(300, p)
    ev = np.linalg.eigvalsh(np.cov(x.T))[::-1]
    return np.arange(1, p + 1.0), ev


@pytest.mark.parametrize("d", [3, 4])
def test_a_rank_3_or_4_scree_knee_is_found_on_a_short_spectrum(d):
    x, y = scree(d, 40)
    r = robust_elbow(x, y, config=EDGE)
    assert isinstance(r, ClearKnee), (r.reason, r.detail)
    assert r.knee_x == d + 1


@pytest.mark.slow
@pytest.mark.parametrize("d", [3, 4, 6])
def test_a_small_rank_scree_knee_is_found_on_a_long_spectrum(d):
    x, y = scree(d, 200)
    r = robust_elbow(x, y, config=EDGE)
    assert isinstance(r, ClearKnee), (r.reason, r.detail)
    assert r.knee_x == d + 1


@pytest.mark.parametrize("d,p", [(1, 40), (1, 200), (2, 40), (2, 200)])
def test_a_rank_1_or_2_scree_says_the_slope_was_never_measured(d, p):
    """One or two samples left of the knee give no slope to compare.

    Before ``TOO_FEW_SIDE_POINTS`` existed these came back as
    ``WEAK_SLOPE_CHANGE`` with a contrast of 0, which claims a measurement
    nobody made. Rank 1 at p=200 is the harder case: the candidate drifts to
    x=4, three samples sit to its left, yet the true corner lies among them.
    It has to abstain, not report x=4.
    """
    x, y = scree(d, p)
    r = robust_elbow(x, y, config=EDGE)
    assert isinstance(r, NoClearKnee)
    assert r.reason == Reason.TOO_FEW_SIDE_POINTS, (r.reason, r.detail)
    assert r.diagnostics["segment"]["slope_contrast"] is None
    assert any(ch.isdigit() for ch in r.detail)


def test_the_new_reason_is_explained_in_both_languages():
    x, y = scree(1, 40)
    en = robust_elbow(x, y, config=EDGE)
    fr = robust_elbow(x, y, config=EDGE.with_(language="fr"))
    assert en.reason == fr.reason == Reason.TOO_FEW_SIDE_POINTS
    assert "left" in en.detail
    assert "gauche" in fr.detail
    assert en.detail != fr.detail


def test_the_edge_window_takes_every_sample_when_exactly_three_remain():
    x = np.linspace(0.0, 1.0, 41)
    k = x[3]
    mask, edge = _side_mask(x, k, 0.03, 0.15, "left", 3)
    assert edge
    assert np.flatnonzero(mask).tolist() == [0, 1, 2]
    # Four samples to the left: the older window skipping the adjacent one
    # still applies, and it is not the edge window.
    mask, edge = _side_mask(x, x[4], 0.03, 0.15, "left", 3)
    assert not edge
    assert np.flatnonzero(mask).tolist() == [0, 1, 2]


def test_an_edge_window_holding_the_corner_is_refused():
    x = np.array([0.0, 0.1, 0.2])
    straight = np.array([1.0, 0.8, 0.6])
    cornered = np.array([1.0, 0.1, 0.09])
    every = np.ones(3, dtype=bool)
    assert not _edge_window_bends(x, straight, every, 0.30)
    assert _edge_window_bends(x, cornered, every, 0.30)


def _knee_free(family: str, n: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = np.linspace(0.0, 1.0, n)
    if family == "line+noise":
        return 1 - 0.8 * t + rng.normal(0, 0.05, n)
    if family == "sorted noise":
        return np.sort(rng.normal(size=n))[::-1]
    z = rng.normal(size=(300, n))
    return np.linalg.eigvalsh(np.cov(z.T))[::-1]  # pure-noise scree


@pytest.mark.slow
@pytest.mark.parametrize("family", ["line+noise", "sorted noise", "noise scree"])
def test_the_edge_window_lets_no_knee_free_curve_through(family):
    """Knee-free curves stay knee-free under the edge-friendly config.

    Short curves are where the edge window opens most often. Every answer
    here has to be an abstention; the bootstrap and the null test carry the
    guard, the slope contrast alone does not.
    """
    for n in (20, 40):
        for seed in range(4):
            y = _knee_free(family, n, seed)
            r = robust_elbow(np.arange(1, n + 1.0), y, config=EDGE)
            assert isinstance(r, NoClearKnee), (family, n, seed, r.knee_x)
