"""Tests for the spike's decision logic. No model, no ML dependencies needed.

``classify`` and ``consistency`` import torch only inside methods, so the
threshold and curve logic can be tested on a bare interpreter. That matters
here: these functions decide when a human gets involved, and they are the part
of the spike most likely to be quoted in the write-up.

Run either way::

    python test_policies.py          # standalone, no pytest required
    python -m pytest test_policies.py -q

These tests are not collected by the application gates: both ``scripts/check.ps1``
and CI run pytest from ``backend/``.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from classify import CategoryScore, ReviewPolicy, decide_review
from consistency import ConsistencyPolicy, ConsistencyScore, decide_conflict
from evaluate import ScoredImage, coverage_curve


def score(code: str, confidence: float, absolute: float = 0.5) -> CategoryScore:
    """Build a CategoryScore without running a model."""
    return CategoryScore(
        code=code,
        name=code.title(),
        confidence=confidence,
        absolute_match=absolute,
        best_prompt=f"prompt for {code}",
        signal=f"signal_{code.lower()}",
    )


# --- review policy ----------------------------------------------------------


def test_clear_winner_is_not_sent_for_review() -> None:
    # Arrange
    scores = [score("ROAD_POTHOLE", 0.90), score("WASTE_MANAGEMENT", 0.05)]

    # Act
    outcome = decide_review(scores, ReviewPolicy())

    # Assert
    assert outcome.requires_human_review is False
    assert outcome.reasons == ()


def test_near_tie_is_sent_for_review_with_both_reasons() -> None:
    scores = [score("ROAD_POTHOLE", 0.40), score("DRAINAGE_FLOODING", 0.38)]

    outcome = decide_review(scores, ReviewPolicy())

    assert outcome.requires_human_review is True
    assert set(outcome.reasons) == {"low_confidence", "close_runner_up"}


def test_confident_ranking_of_irrelevant_options_is_sent_for_review() -> None:
    """High softmax share means nothing if no prompt matched the image.

    This is the case a softmax-only design misses: the model is confident about
    a ranking of four categories, none of which the photograph depicts.
    """
    scores = [
        score("ROAD_POTHOLE", 0.95, absolute=0.01),
        score("WASTE_MANAGEMENT", 0.02, absolute=0.005),
    ]

    outcome = decide_review(scores, ReviewPolicy())

    assert outcome.requires_human_review is True
    assert outcome.reasons == ("weak_absolute_match",)


def test_no_scores_demands_review_rather_than_crashing() -> None:
    outcome = decide_review([], ReviewPolicy())

    assert outcome.requires_human_review is True
    assert outcome.reasons == ("no_category_scored",)


def test_thresholds_are_configurable_not_hardcoded() -> None:
    scores = [score("ROAD_POTHOLE", 0.40), score("DRAINAGE_FLOODING", 0.38)]
    lenient = ReviewPolicy(
        min_confidence=0.30, min_margin=0.01, min_absolute_match=0.0
    )

    assert decide_review(scores, lenient).requires_human_review is False


# --- consistency policy -----------------------------------------------------


def test_agreeing_text_and_image_raise_no_flag() -> None:
    pair = ConsistencyScore(
        similarity=0.40,
        best_prompt_similarity=0.45,
        best_prompt="p",
        best_prompt_category="ROAD_POTHOLE",
    )

    conflict, reasons = decide_conflict(pair, ConsistencyPolicy())

    assert conflict is False
    assert reasons == ()


def test_description_that_barely_matches_the_image_is_flagged() -> None:
    pair = ConsistencyScore(
        similarity=0.01,
        best_prompt_similarity=0.02,
        best_prompt="p",
        best_prompt_category="ROAD_POTHOLE",
    )

    conflict, reasons = decide_conflict(pair, ConsistencyPolicy())

    assert conflict is True
    assert reasons == ("description_weakly_matches_image",)


def test_image_matching_another_scene_type_more_closely_is_flagged() -> None:
    pair = ConsistencyScore(
        similarity=0.10,
        best_prompt_similarity=0.60,
        best_prompt="p",
        best_prompt_category="WASTE_MANAGEMENT",
    )

    assert round(pair.shortfall, 4) == 0.5
    conflict, reasons = decide_conflict(pair, ConsistencyPolicy())

    assert conflict is True
    assert reasons == ("image_matches_other_scene_type_more_closely",)


def test_description_better_than_every_generic_prompt_is_not_penalised() -> None:
    pair = ConsistencyScore(
        similarity=0.80,
        best_prompt_similarity=0.30,
        best_prompt="p",
        best_prompt_category="ROAD_POTHOLE",
    )

    assert pair.shortfall == 0.0
    assert decide_conflict(pair, ConsistencyPolicy())[0] is False


# --- coverage curve ---------------------------------------------------------


def _two_images() -> list[ScoredImage]:
    """One confidently correct image, one near-tied and wrong."""
    return [
        ScoredImage(
            path=Path("a.jpg"),
            true_label="ROAD_POTHOLE",
            scores=(score("ROAD_POTHOLE", 0.92), score("WASTE_MANAGEMENT", 0.03)),
        ),
        ScoredImage(
            path=Path("b.jpg"),
            true_label="DRAINAGE_FLOODING",
            scores=(
                score("WASTE_MANAGEMENT", 0.40),
                score("DRAINAGE_FLOODING", 0.38),
            ),
        ),
    ]


def test_scored_image_reports_prediction_and_correctness() -> None:
    first, second = _two_images()

    assert first.predicted == "ROAD_POTHOLE"
    assert first.correct is True
    assert second.correct is False


def test_coverage_falls_and_accuracy_holds_as_threshold_rises() -> None:
    curve = coverage_curve(_two_images(), min_margin=0.15, min_absolute_match=0.10)

    assert curve[0]["min_confidence"] == 0.30

    # The near-tied image is excluded by the margin rule at every threshold, so
    # the covered set is the single correct image until 0.92 is crossed.
    at_90 = next(p for p in curve if p["min_confidence"] == 0.90)
    assert at_90["covered_n"] == 1
    assert at_90["accuracy_on_covered"] == 1.0

    at_95 = next(p for p in curve if p["min_confidence"] == 0.95)
    assert at_95["covered_n"] == 0
    assert at_95["accuracy_on_covered"] is None


def test_absent_category_coverage_is_none_not_zero() -> None:
    """A category with no images is unmeasurable, not zero-coverage.

    Reporting 0.0 would read as a measured failure for that category.
    """
    curve = coverage_curve(_two_images(), min_margin=0.15, min_absolute_match=0.10)
    at_90 = next(p for p in curve if p["min_confidence"] == 0.90)

    assert at_90["per_category"]["PUBLIC_FACILITIES"]["coverage"] is None
    assert at_90["per_category"]["ROAD_POTHOLE"]["coverage"] == 1.0


# --- standalone runner ------------------------------------------------------


def _main() -> int:
    tests = [
        (name, obj)
        for name, obj in sorted(globals().items())
        if name.startswith("test_") and callable(obj)
    ]
    failed: list[str] = []
    for name, test in tests:
        try:
            test()
        except AssertionError as exc:
            failed.append(f"{name}: {exc or 'assertion failed'}")
            print(f"  FAIL {name}")
        else:
            print(f"  ok   {name}")

    print("\n" + "=" * 68)
    if failed:
        print(f"{len(failed)} of {len(tests)} test(s) FAILED")
        for failure in failed:
            print(f"  - {failure}")
        return 1
    print(f"all {len(tests)} policy tests passed")
    return 0


if __name__ == "__main__":
    sys.exit(_main())
