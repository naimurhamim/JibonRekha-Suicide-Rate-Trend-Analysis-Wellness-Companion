"""Clinical scoring engine for the wellness check-in.

Takes a dict of {question_id: selected_value | None} and produces:
    - Per-scale raw scores + bands
    - WHO-5 wellbeing percentage (0-100)
    - Composite "wellness score" (0-100, higher = better)
    - Per-axis radar values (mood/anxiety/stress/sleep/social/energy)
    - Crisis flags (PHQ-9 Q9 nonzero, severe-band combos)
    - Low-confidence flag if too many items skipped

All formulas align with the published scale conventions:
    PHQ-9: 0-27, bands 0-4 / 5-9 / 10-14 / 15-19 / 20-27
    GAD-7: 0-21, bands 0-4 / 5-9 / 10-14 / 15-21
    PSS-4: 0-16, with items 2 & 3 reverse-scored
    WHO-5: raw 0-25 (each item 0-5), final % = raw * 4

Note: our questions use a 0-3 Likert. To map onto WHO-5's 0-5 scale we
multiply each item's contribution by 5/3 so the raw 0-25 range still holds.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping

from .questions import QUESTIONS, SAFETY_QUESTION_ID, ScaleName, get_question


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
WHO5_LIKERT_TO_NATIVE = 5 / 3   # our 0-3 → WHO-5 native 0-5 multiplier
PSS4_LIKERT_TO_NATIVE = 4 / 3   # our 0-3 → PSS-4 native 0-4 multiplier
LOW_CONFIDENCE_SKIP_FRACTION = 0.30  # >30% items skipped in any scale → flag


# ---------------------------------------------------------------------------
# Result dataclass
# ---------------------------------------------------------------------------
@dataclass
class ScaleScore:
    name: ScaleName
    raw: float          # raw scale score (e.g., PHQ-9 0-27)
    max_raw: float      # max possible for this scale
    band: str           # i18n key for band label, e.g., "band.mild"
    band_severity: int  # 0 (best) … 4 (worst), used for ordering
    skipped_items: int
    total_items: int
    extra: dict = field(default_factory=dict)


@dataclass
class ScoringResult:
    scales: dict[ScaleName, ScaleScore]
    axes: dict[str, float]                  # 0-100 per radar axis (higher = better)
    wellness_score: float                   # 0-100 composite (higher = better)
    safety_flag: bool                       # PHQ-9 Q9 > 0
    crisis_flag: bool                       # severe-band trigger combo
    low_confidence: bool                    # too many skipped items in any scale
    answered_count: int
    total_count: int


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------
def _scale_items_for(scale: ScaleName) -> list[tuple[int, int, bool]]:
    """Return list of (question_id, scale_item, reverse) for a given scale."""
    out: list[tuple[int, int, bool]] = []
    for q in QUESTIONS:
        for m in q.maps:
            if m.scale == scale:
                out.append((q.id, m.item, m.reverse))
    return out


def _item_score(answer: int, reverse: bool) -> int:
    return (3 - answer) if reverse else answer


def _band_phq9(raw: float) -> tuple[str, int]:
    if raw <= 4:    return "band.minimal", 0
    if raw <= 9:    return "band.mild", 1
    if raw <= 14:   return "band.moderate", 2
    if raw <= 19:   return "band.mod_severe", 3
    return "band.severe", 4


def _band_gad7(raw: float) -> tuple[str, int]:
    if raw <= 4:    return "band.minimal", 0
    if raw <= 9:    return "band.mild", 1
    if raw <= 14:   return "band.moderate", 2
    return "band.severe", 4


def _band_pss4(raw: float) -> tuple[str, int]:
    # PSS-4 (0-16): no universal cutoffs; thirds-based bands.
    if raw <= 5:    return "band.low_stress", 0
    if raw <= 10:   return "band.moderate_stress", 2
    return "band.high_stress", 4


def _band_who5(percentage: float) -> tuple[str, int]:
    # WHO-5 cutoff: < 50 indicates poor wellbeing / possible depression
    if percentage < 50:
        return "band.low_wellbeing", 4
    return "band.good_wellbeing", 0


# ---------------------------------------------------------------------------
# Per-scale scorers (with mean-imputation for skipped items)
# ---------------------------------------------------------------------------
def _score_scale(
    scale: ScaleName,
    answers: Mapping[int, int | None],
) -> ScaleScore:
    items = _scale_items_for(scale)
    # Group multiple mappings per item: keep all, but unique by (question_id, item)
    # so that repeated mappings to same item don't double-count.
    seen_items: dict[int, list[tuple[int, bool]]] = {}
    for qid, item, rev in items:
        seen_items.setdefault(item, []).append((qid, rev))

    # Score each scale item — average across all questions that map to it.
    item_scores: dict[int, float | None] = {}
    for item, mappings in seen_items.items():
        contribs: list[float] = []
        for qid, rev in mappings:
            ans = answers.get(qid)
            if ans is None:
                continue
            contribs.append(float(_item_score(ans, rev)))
        item_scores[item] = (sum(contribs) / len(contribs)) if contribs else None

    answered = [v for v in item_scores.values() if v is not None]
    skipped = sum(1 for v in item_scores.values() if v is None)
    total_items = len(item_scores)

    if not answered:
        # Everything skipped — neutral fallback per scale
        fallback_band = {
            "PHQ9": ("band.minimal", 0),
            "GAD7": ("band.minimal", 0),
            "PSS4": ("band.low_stress", 0),
            "WHO5": ("band.good_wellbeing", 0),
        }[scale]
        return ScaleScore(
            name=scale, raw=0.0,
            max_raw=_max_for(scale),
            band=fallback_band[0], band_severity=fallback_band[1],
            skipped_items=skipped, total_items=total_items,
            extra={"percentage": 0.0} if scale == "WHO5" else {},
        )

    mean_answered = sum(answered) / len(answered)
    # Mean imputation for skipped items
    imputed_total = sum(answered) + mean_answered * skipped

    extra: dict = {}
    if scale == "WHO5":
        # Convert each 0-3 item contribution to native 0-5, sum 0-25, then ×4 for %
        raw_native = imputed_total * WHO5_LIKERT_TO_NATIVE
        percentage = raw_native * 4.0
        band, severity = _band_who5(percentage)
        extra["percentage"] = round(percentage, 1)
        return ScaleScore(
            name=scale, raw=round(raw_native, 2), max_raw=25.0,
            band=band, band_severity=severity,
            skipped_items=skipped, total_items=total_items, extra=extra,
        )

    raw = round(imputed_total, 2)
    if scale == "PHQ9":
        band, severity = _band_phq9(raw)
        max_raw = 27.0
    elif scale == "GAD7":
        band, severity = _band_gad7(raw)
        max_raw = 21.0
    elif scale == "PSS4":
        # Convert each 0-3 item contribution to native 0-4 so total is 0-16
        raw = round(imputed_total * PSS4_LIKERT_TO_NATIVE, 2)
        band, severity = _band_pss4(raw)
        max_raw = 16.0
    else:
        raise ValueError(f"Unknown scale: {scale}")

    return ScaleScore(
        name=scale, raw=raw, max_raw=max_raw,
        band=band, band_severity=severity,
        skipped_items=skipped, total_items=total_items, extra=extra,
    )


def _max_for(scale: ScaleName) -> float:
    return {"PHQ9": 27.0, "GAD7": 21.0, "PSS4": 16.0, "WHO5": 25.0}[scale]


# ---------------------------------------------------------------------------
# Radar axes (0-100, higher = better)
# ---------------------------------------------------------------------------
def _compute_axes(answers: Mapping[int, int | None]) -> dict[str, float]:
    """Compute 6 wellness axes from raw answers.

    Each axis aggregates the *positive-direction* score from all questions
    tagged with that axis. Higher = healthier.
    """
    axes: dict[str, list[float]] = {
        "mood": [], "anxiety": [], "stress": [],
        "sleep": [], "social": [], "energy": [],
    }
    for q in QUESTIONS:
        ans = answers.get(q.id)
        if ans is None:
            continue
        # Convert raw answer to a 0-3 "distress score" via PHQ/GAD direction.
        # If question's primary mapping is reverse, the user's positive answer
        # already means low distress, so distress = 3 - ans.
        primary = q.maps[0]
        distress = (3 - ans) if primary.reverse else ans
        # Convert to "wellness contribution" 0-100 (higher = better)
        wellness_contrib = (1 - distress / 3.0) * 100.0
        for axis in q.axes:
            if axis in axes:
                axes[axis].append(wellness_contrib)

    # Fill empty axes with neutral 50 (no signal)
    return {
        axis: round(sum(vals) / len(vals), 1) if vals else 50.0
        for axis, vals in axes.items()
    }


# ---------------------------------------------------------------------------
# Composite wellness score
# ---------------------------------------------------------------------------
def _composite_score(
    phq9: ScaleScore, gad7: ScaleScore, who5: ScaleScore
) -> float:
    """Blend WHO-5% with inverted PHQ-9 / GAD-7 percentages.

    Formula:
        0.50 * WHO-5 %
      + 0.25 * (100 - PHQ-9/27 * 100)
      + 0.25 * (100 - GAD-7/21 * 100)
    """
    who5_pct = float(who5.extra.get("percentage", 0.0))
    phq9_inv = 100.0 - (phq9.raw / 27.0 * 100.0)
    gad7_inv = 100.0 - (gad7.raw / 21.0 * 100.0)
    score = 0.5 * who5_pct + 0.25 * phq9_inv + 0.25 * gad7_inv
    return round(max(0.0, min(100.0, score)), 1)


# ---------------------------------------------------------------------------
# Public entrypoint
# ---------------------------------------------------------------------------
def score(answers: Mapping[int, int | None]) -> ScoringResult:
    """Score a complete (or partial) set of answers.

    Parameters
    ----------
    answers : mapping question_id -> selected_value (0-3) or None for skipped.
    """
    # Normalize: ensure all 18 question ids are keys
    normalized: dict[int, int | None] = {q.id: answers.get(q.id) for q in QUESTIONS}

    scales: dict[ScaleName, ScaleScore] = {
        "PHQ9": _score_scale("PHQ9", normalized),
        "GAD7": _score_scale("GAD7", normalized),
        "PSS4": _score_scale("PSS4", normalized),
        "WHO5": _score_scale("WHO5", normalized),
    }

    axes = _compute_axes(normalized)
    wellness_score = _composite_score(scales["PHQ9"], scales["GAD7"], scales["WHO5"])

    safety_answer = normalized.get(SAFETY_QUESTION_ID)
    safety_flag = bool(safety_answer is not None and safety_answer > 0)

    # Crisis trigger combinations
    crisis_flag = (
        safety_flag
        or scales["PHQ9"].raw >= 20.0
        or scales["GAD7"].raw >= 15.0
    )

    low_confidence = any(
        s.skipped_items / max(s.total_items, 1) > LOW_CONFIDENCE_SKIP_FRACTION
        for s in scales.values()
    )

    answered_count = sum(1 for v in normalized.values() if v is not None)

    return ScoringResult(
        scales=scales,
        axes=axes,
        wellness_score=wellness_score,
        safety_flag=safety_flag,
        crisis_flag=crisis_flag,
        low_confidence=low_confidence,
        answered_count=answered_count,
        total_count=len(QUESTIONS),
    )


def feature_vector(result: ScoringResult) -> list[float]:
    """Flatten a ScoringResult to a numeric feature vector for the classifier.

    Order is fixed:
        [phq9_raw, gad7_raw, pss4_raw, who5_pct,
         mood, anxiety, stress, sleep, social, energy]
    """
    return [
        result.scales["PHQ9"].raw,
        result.scales["GAD7"].raw,
        result.scales["PSS4"].raw,
        float(result.scales["WHO5"].extra.get("percentage", 0.0)),
        result.axes["mood"],
        result.axes["anxiety"],
        result.axes["stress"],
        result.axes["sleep"],
        result.axes["social"],
        result.axes["energy"],
    ]


FEATURE_NAMES: list[str] = [
    "phq9_raw", "gad7_raw", "pss4_raw", "who5_pct",
    "axis_mood", "axis_anxiety", "axis_stress",
    "axis_sleep", "axis_social", "axis_energy",
]


__all__ = [
    "ScoringResult",
    "ScaleScore",
    "FEATURE_NAMES",
    "score",
    "feature_vector",
    "LOW_CONFIDENCE_SKIP_FRACTION",
]
