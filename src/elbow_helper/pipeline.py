"""Phase 9 — the public ``robust_knee`` orchestration.

Chains preprocessing -> inner search -> segmented confirmation -> bootstrap ->
null test, short-circuiting to an explicit :class:`NoClearKnee` at the first
gate that fails and accumulating diagnostics at every stage. Only a candidate
that survives *all* gates is returned as a :class:`ClearKnee`.

Author
------
Warith Harchaoui, <warithmetics@deraison.ai>
"""

from __future__ import annotations

import logging

import numpy as np

from .bootstrap import bootstrap_knee
from .config import RobustKneeConfig
from .explain import detail_for
from .null_test import no_knee_null_test
from .preprocessing import Abstain, prepare_curve
from .search import run_search
from .types import ClearKnee, KneeResult, NoClearKnee, Reason

logger = logging.getLogger(__name__)


def robust_knee(
    x,
    y=None,
    curve: str | None = None,
    direction: str | None = None,
    config: RobustKneeConfig | None = None,
) -> KneeResult:
    """Detect a knee conservatively or abstain with a reason.

    Parameters
    ----------
    x, y : array-like
        The curve: ``x[i]`` maps to ``y[i]``. ``x`` need not be sorted or
        unique; preprocessing handles cleaning, sorting, deduplication and
        normalization. ``y`` may be omitted, in which case ``x`` is taken to
        be the sequence of y-values alone and the implicit x-axis
        ``0, 1, ..., n-1`` is used.
    curve : str, optional
        ``"concave"`` (knees) or ``"convex"`` (elbows). If omitted, inferred
        from the data: a curve lying above the chord connecting its
        endpoints is concave, below is convex.
    direction : str, optional
        ``"increasing"`` or ``"decreasing"``. If omitted, inferred from the
        sign of the trend between ``x`` and ``y``.
    config : RobustKneeConfig, optional
        Thresholds and replicate counts. Defaults to :class:`RobustKneeConfig`.

    Returns
    -------
    KneeResult
        A :class:`ClearKnee` (with location, 90% interval and diagnostics) or a
        :class:`NoClearKnee` (with a reason code and diagnostics).
    """
    if y is None:
        y = x
        x = np.arange(len(np.asarray(y).ravel()), dtype=float)

    config = config or RobustKneeConfig()
    diagnostics: dict = {"curve": curve or "auto", "direction": direction or "auto"}

    try:
        prepared = prepare_curve(x, y, curve, direction, config)
    except Abstain as a:
        diagnostics.update(a.diagnostics)
        return _abstain(a.reason, diagnostics, a.diagnostics.get("detail", ""))

    diagnostics.update(
        curve=prepared.curve,
        direction=prepared.direction,
        n=prepared.n,
        spearman=round(prepared.spearman, 4),
        violation_rate=round(prepared.violation_rate, 4),
    )

    try:
        result = run_search(prepared, config, confirm=True)
        diagnostics.update(
            n_candidates=result.n_candidates, n_filtered=result.n_filtered
        )
        if not result.detected:
            return _abstain(result.reason, diagnostics, result.detail)

        cluster = result.cluster
        seg = result.segment
        diagnostics["knee_x_norm"] = round(result.knee_x_norm, 5)
        diagnostics["cluster"] = {
            "support": cluster.support,
            "support_frac": round(cluster.support_frac, 3),
            "consecutive_scales": cluster.consecutive_scales,
            "sensitivity_support": round(cluster.sensitivity_support, 3),
            "mad": round(cluster.mad, 4),
            "neighbor_shift": round(cluster.neighbor_shift, 4),
        }
        diagnostics["segment"] = {
            # ``None`` when a side had too few samples to read a slope from:
            # no contrast was measured, so none is reported.
            "slope_contrast": (
                None if np.isnan(seg.slope_contrast) else round(seg.slope_contrast, 3)
            ),
            "n_left": seg.n_left,
            "n_right": seg.n_right,
            "bic_improvement": round(seg.bic_improvement, 2),
            "cv_improvement": round(seg.cv_improvement, 3),
            "passes": seg.passes,
        }
        if not seg.passes:
            return _abstain(
                seg.reason,
                diagnostics,
                detail_for(seg.reason, prepared, config, seg=seg),
            )

        boot = bootstrap_knee(prepared, result.knee_x_norm, config)
        diagnostics["bootstrap"] = {
            "detection_rate": round(boot.detection_rate, 3),
            "ci90_norm": [round(boot.ci90[0], 4), round(boot.ci90[1], 4)],
            "ci90_width": round(boot.ci90_width, 4),
            "primary_cluster_rate": round(boot.primary_cluster_rate, 3),
            "secondary_cluster_rate": round(boot.secondary_cluster_rate, 3),
            "median_shift": round(boot.median_shift, 4),
            "passes": boot.passes,
        }
        if not boot.passes:
            return _abstain(
                boot.reason,
                diagnostics,
                detail_for(boot.reason, prepared, config, boot=boot),
            )

        null = no_knee_null_test(prepared, result.statistic, result.knee_x_norm, config)
        diagnostics["null"] = {
            "p_value": round(null.p_value, 4),
            "replicates": null.null_replicates,
            "passes": null.passes,
        }
        if not null.passes:
            return _abstain(
                null.reason,
                diagnostics,
                detail_for(null.reason, prepared, config, null=null),
            )

        # Accepted: map back to data units.
        knee_x = prepared.denormalize_x(result.knee_x_norm)
        ci90 = (
            prepared.denormalize_x(boot.ci90[0]),
            prepared.denormalize_x(boot.ci90[1]),
        )
        knee_index = int(np.argmin(np.abs(prepared.x_norm - result.knee_x_norm)))
        sensitivity = float(
            np.median([m.sensitivity for m in cluster.members])
            if cluster.members
            else 1.0
        )

        logger.info(
            f"[elbow-helper] CLEAR_KNEE at x={knee_x:.4g} "
            f"(detection_rate={boot.detection_rate:.2f}, null_p={null.p_value:.3g})"
        )
        return ClearKnee(
            reason=Reason.CLEAR_KNEE,
            diagnostics=diagnostics,
            knee_x=knee_x,
            knee_x_norm=result.knee_x_norm,
            knee_index=knee_index,
            ci90=ci90,
            detection_rate=boot.detection_rate,
            smoothing_window=result.window or 1,
            sensitivity=sensitivity,
            prominence=cluster.median_prominence,
            slope_contrast=seg.slope_contrast,
            bic_improvement=seg.bic_improvement,
            null_p_value=null.p_value,
        )

    except Abstain as a:
        diagnostics.update(a.diagnostics)
        return _abstain(a.reason, diagnostics, a.diagnostics.get("detail", ""))
    except Exception as exc:  # noqa: BLE001 — numerical safety net, never crash the caller
        logger.warning(f"[elbow-helper] internal failure: {exc}")
        diagnostics["error"] = str(exc)
        return _abstain(Reason.INTERNAL_NUMERICAL_FAILURE, diagnostics, str(exc))


def _abstain(reason: str, diagnostics: dict, detail: str) -> NoClearKnee:
    """Build an abstention that says what closed the gate, not just which one.

    A reason code alone leaves a user unable to tell a hopeless curve from an
    under-measured one, and those call for opposite responses. ``detail``
    carries the measured value and the threshold it missed; it is mirrored
    into ``diagnostics`` so every door -- library, CLI, HTTP, MCP -- hands it
    on without each having to know about a new field.

    Parameters
    ----------
    reason : str
        The :class:`~elbow_helper.types.Reason` code.
    diagnostics : dict
        Accumulated stage diagnostics, updated in place with ``detail``.
    detail : str
        The plain-language account, possibly empty.

    Returns
    -------
    NoClearKnee
        The abstention to return to the caller.
    """
    if detail:
        diagnostics["detail"] = detail
        logger.info(f"[elbow-helper] abstain: {reason} -- {detail}")
    else:
        logger.info(f"[elbow-helper] abstain: {reason}")
    return NoClearKnee(reason=reason, diagnostics=diagnostics, detail=detail)


def robust_elbow(x, y=None, config: RobustKneeConfig | None = None) -> KneeResult:
    """Convenience wrapper for the classic convex-decreasing *elbow*.

    Equivalent to :func:`robust_knee` with ``curve="convex"`` and
    ``direction="decreasing"``, the k-means inertia / scree-plot case.
    ``y`` may be omitted, as in :func:`robust_knee`.
    """
    if y is None:
        y = x
        x = np.arange(len(np.asarray(y).ravel()), dtype=float)
    return robust_knee(x, y, curve="convex", direction="decreasing", config=config)
