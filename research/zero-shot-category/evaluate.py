"""Evaluate zero-shot category suggestion on a locally labelled image folder.

RESEARCH SPIKE -- NOT APPLICATION CODE.

Reads a labelled folder (one subfolder per category code, see
``samples/README.md``), scores every image through :mod:`classify`, and reports:

* per-category precision, recall, F1 and support -- disaggregated, because a
  pooled figure hides exactly the per-category weakness that decides whether a
  category recommendation is usable;
* a confusion matrix, which shows *which* categories are mistaken for which;
* an accuracy-versus-coverage curve as the review threshold varies, which is
  the number that actually matters for a human-in-the-loop design: how much
  moderator work could be skipped, and at what cost in correctness.

There is deliberately no single headline accuracy figure. A pooled accuracy
over four categories with a handful of images each is not a finding, and
quoting one would misrepresent this spike.

Usage::

    python evaluate.py                     # defaults to ./samples
    python evaluate.py --samples path/to/labelled --json-out run.json --offline
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

from categories import EXPECTED_CODES, PROMPT_VERSION, build_categories
from classify import (
    DEFAULT_MIN_ABSOLUTE_MATCH,
    DEFAULT_MIN_CONFIDENCE,
    DEFAULT_MIN_MARGIN,
    MODEL_ID,
    CategoryScore,
    ReviewPolicy,
    ZeroShotCategoryScorer,
    utc_now,
    decide_review,
)

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

# Below this many images in a category, per-category metrics are too noisy to
# interpret and the report says so rather than printing them bare.
SMALL_SAMPLE_WARNING = 10

# Review-threshold sweep for the accuracy-versus-coverage curve.
SWEEP_START = 0.30
SWEEP_STOP = 0.95
SWEEP_STEP = 0.05


@dataclass(frozen=True)
class ScoredImage:
    """One evaluated image: its true label and its full ranked scores."""

    path: Path
    true_label: str
    scores: tuple[CategoryScore, ...]

    @property
    def predicted(self) -> str:
        return self.scores[0].code

    @property
    def correct(self) -> bool:
        return self.predicted == self.true_label


def discover_images(samples_dir: Path) -> tuple[list[tuple[Path, str]], list[str]]:
    """Find labelled images under ``samples_dir``.

    Returns the (path, label) pairs and any warnings worth printing.

    Raises:
        FileNotFoundError: the samples directory does not exist.
        ValueError: no labelled images were found.
    """
    if not samples_dir.is_dir():
        raise FileNotFoundError(
            f"No samples directory at {samples_dir}. Create one subfolder per "
            f"category code ({', '.join(EXPECTED_CODES)}) and drop your locally "
            "collected photographs in. See samples/README.md."
        )

    pairs: list[tuple[Path, str]] = []
    warnings: list[str] = []
    valid = set(EXPECTED_CODES)

    for child in sorted(samples_dir.iterdir()):
        if not child.is_dir():
            continue
        label = child.name
        if label not in valid:
            warnings.append(
                f"skipped folder {label!r}: not one of the four live category "
                "codes. Rename it or remove it."
            )
            continue
        found = [
            item
            for item in sorted(child.iterdir())
            if item.is_file() and item.suffix.lower() in IMAGE_SUFFIXES
        ]
        if not found:
            warnings.append(f"category {label} has no images yet")
        pairs.extend((item, label) for item in found)

    missing = valid - {label for _, label in pairs}
    for label in sorted(missing):
        warnings.append(
            f"category {label} contributed no images: its recall cannot be "
            "measured and its row below is meaningless"
        )

    if not pairs:
        raise ValueError(
            f"Found no images under {samples_dir}. Expected subfolders named "
            f"{', '.join(EXPECTED_CODES)} containing image files "
            f"({', '.join(sorted(IMAGE_SUFFIXES))}). See samples/README.md."
        )

    return pairs, warnings


def score_folder(
    pairs: Sequence[tuple[Path, str]], scorer: ZeroShotCategoryScorer
) -> tuple[list[ScoredImage], list[str]]:
    """Score every image once. Returns the scored images and any failures."""
    from PIL import Image

    scored: list[ScoredImage] = []
    failures: list[str] = []

    for index, (path, label) in enumerate(pairs, start=1):
        print(f"  [{index}/{len(pairs)}] {label}/{path.name}", flush=True)
        try:
            with Image.open(path) as handle:
                image = handle.convert("RGB")
                scores = scorer.score_image(image)
        except Exception as exc:  # noqa: BLE001 - record and continue
            failures.append(f"{label}/{path.name}: {type(exc).__name__}: {exc}")
            continue
        scored.append(
            ScoredImage(path=path, true_label=label, scores=tuple(scores))
        )

    return scored, failures


def per_category_table(
    scored: Sequence[ScoredImage], policy: ReviewPolicy
) -> list[dict]:
    """Per-category precision, recall, F1, support and review load.

    ``flagged_for_review`` is counted under the *configured* policy, so the
    column agrees with the thresholds printed in the run header.
    """
    from sklearn.metrics import precision_recall_fscore_support

    y_true = [item.true_label for item in scored]
    y_pred = [item.predicted for item in scored]

    precision, recall, f1, support = precision_recall_fscore_support(
        y_true, y_pred, labels=list(EXPECTED_CODES), zero_division=0
    )

    rows = []
    for index, code in enumerate(EXPECTED_CODES):
        in_category = [item for item in scored if item.true_label == code]
        flagged = [
            item
            for item in in_category
            if decide_review(item.scores, policy).requires_human_review
        ]
        rows.append(
            {
                "category": code,
                "precision": float(precision[index]),
                "recall": float(recall[index]),
                "f1": float(f1[index]),
                "support": int(support[index]),
                "flagged_for_review": len(flagged),
            }
        )
    return rows


def confusion(scored: Sequence[ScoredImage]) -> list[list[int]]:
    """Confusion matrix over the four categories, true rows by predicted cols."""
    from sklearn.metrics import confusion_matrix

    matrix = confusion_matrix(
        [item.true_label for item in scored],
        [item.predicted for item in scored],
        labels=list(EXPECTED_CODES),
    )
    return [[int(value) for value in row] for row in matrix]


def coverage_curve(
    scored: Sequence[ScoredImage],
    *,
    min_margin: float,
    min_absolute_match: float,
) -> list[dict]:
    """Accuracy versus coverage as the confidence threshold varies.

    *Coverage* is the share of images the policy would let through without
    human review. *Accuracy on covered* is how often the suggestion was right
    among exactly those. The margin and absolute-match floors are held at their
    configured values so the curve varies one thing at a time.

    Per-category coverage is included because a threshold that looks acceptable
    pooled can still send almost every image of one category to review.
    """
    steps = int(round((SWEEP_STOP - SWEEP_START) / SWEEP_STEP)) + 1
    curve: list[dict] = []

    for step in range(steps):
        threshold = round(SWEEP_START + step * SWEEP_STEP, 2)
        policy = ReviewPolicy(
            min_confidence=threshold,
            min_margin=min_margin,
            min_absolute_match=min_absolute_match,
        )
        covered = [
            item
            for item in scored
            if not decide_review(item.scores, policy).requires_human_review
        ]
        correct = [item for item in covered if item.correct]

        per_category = {}
        for code in EXPECTED_CODES:
            total = sum(1 for item in scored if item.true_label == code)
            auto = sum(1 for item in covered if item.true_label == code)
            per_category[code] = {
                "covered": auto,
                "total": total,
                "coverage": (auto / total) if total else None,
            }

        curve.append(
            {
                "min_confidence": threshold,
                "coverage": len(covered) / len(scored) if scored else 0.0,
                "covered_n": len(covered),
                "accuracy_on_covered": (
                    len(correct) / len(covered) if covered else None
                ),
                "per_category": per_category,
            }
        )

    return curve


# --- reporting --------------------------------------------------------------


def _print_header(
    scorer: ZeroShotCategoryScorer,
    samples_dir: Path,
    n: int,
    policy: ReviewPolicy,
) -> None:
    print("=" * 78)
    print("SaloneFix zero-shot category spike -- evaluation run")
    print("=" * 78)
    print(f"model id       : {scorer.model_id}")
    print(f"prompt version : {PROMPT_VERSION}")
    print(f"device         : {scorer.device}")
    print(f"offline        : {scorer.offline}")
    print(f"samples        : {samples_dir}")
    print(f"images scored  : {n}")
    print(f"run at         : {utc_now()}")
    print(
        f"review policy  : min_confidence={policy.min_confidence} "
        f"min_margin={policy.min_margin} "
        f"min_absolute_match={policy.min_absolute_match}"
    )
    print(
        "\nThese are recommendations measured against human labels. Nothing "
        "here\nis a determination about truth, about any report, or about any "
        "person."
    )


def _print_per_category(rows: Sequence[dict]) -> None:
    print("\n" + "-" * 78)
    print("PER-CATEGORY RESULTS (no pooled headline figure -- see module docstring)")
    print("-" * 78)
    print(
        f"{'category':<20}{'precision':>10}{'recall':>9}{'F1':>8}"
        f"{'support':>9}{'flagged':>9}"
    )
    for row in rows:
        print(
            f"{row['category']:<20}{row['precision']:>10.3f}{row['recall']:>9.3f}"
            f"{row['f1']:>8.3f}{row['support']:>9d}{row['flagged_for_review']:>9d}"
        )
    print(
        "\n'flagged' counts images the configured review policy would send to "
        "a moderator."
    )

    thin = [row["category"] for row in rows if row["support"] < SMALL_SAMPLE_WARNING]
    if thin:
        print(
            f"\nCAUTION: fewer than {SMALL_SAMPLE_WARNING} images in "
            f"{', '.join(thin)}. Treat those rows as an indication of direction "
            "only; a single image moves precision and recall by a large step at "
            "this sample size. Do not quote them as measured performance."
        )


def _print_confusion(matrix: Sequence[Sequence[int]]) -> None:
    print("\n" + "-" * 78)
    print("CONFUSION MATRIX (rows = human label, columns = suggested category)")
    print("-" * 78)
    short = [code[:11] for code in EXPECTED_CODES]
    print(f"{'':<20}" + "".join(f"{name:>13}" for name in short))
    for index, code in enumerate(EXPECTED_CODES):
        row = "".join(f"{value:>13d}" for value in matrix[index])
        print(f"{code:<20}{row}")


def _print_curve(curve: Sequence[dict], policy: ReviewPolicy) -> None:
    print("\n" + "-" * 78)
    print("ACCURACY VERSUS COVERAGE as the review threshold varies")
    print("-" * 78)
    print(
        f"(min_margin held at {policy.min_margin}, "
        f"min_absolute_match at {policy.min_absolute_match})"
    )
    print(
        "\ncoverage        = share of images auto-handled, i.e. NOT sent to a "
        "moderator"
        "\naccuracy        = correctness among exactly those auto-handled images"
    )
    print(
        f"\n{'threshold':>10}{'coverage':>10}{'n':>6}{'accuracy':>10}"
        + "".join(f"{code[:9]:>11}" for code in EXPECTED_CODES)
    )
    for point in curve:
        accuracy = point["accuracy_on_covered"]
        accuracy_text = f"{accuracy:>10.3f}" if accuracy is not None else f"{'--':>10}"
        per_category = "".join(
            (
                f"{point['per_category'][code]['coverage']:>11.2f}"
                if point["per_category"][code]["coverage"] is not None
                else f"{'--':>11}"
            )
            for code in EXPECTED_CODES
        )
        print(
            f"{point['min_confidence']:>10.2f}{point['coverage']:>10.3f}"
            f"{point['covered_n']:>6d}{accuracy_text}{per_category}"
        )
    print(
        "\nThe four right-hand columns are per-category coverage. A threshold "
        "whose\npooled coverage looks acceptable can still route nearly every "
        "image of one\ncategory to review; that is the number to read before "
        "choosing a threshold."
    )


def _print_interpretation(rows: Sequence[dict], scored: Sequence[ScoredImage]) -> None:
    print("\n" + "-" * 78)
    print("HOW TO READ THIS")
    print("-" * 78)
    weakest = min(rows, key=lambda row: row["f1"]) if rows else None
    total = len(scored)
    print(
        f"- {total} image(s) were scored against four category prompts with no "
        "training\n  data of any kind. Every number is zero-shot."
    )
    if weakest is not None:
        print(
            f"- Weakest category by F1: {weakest['category']} "
            f"({weakest['f1']:.3f}). A category recommendation is only as useful "
            "as\n  its worst category, because that is where a moderator is "
            "misled."
        )
    print(
        "- A promising result here is a reason to write it up as a finding, not "
        "a reason\n  to wire the model into the application. The human-only "
        "baseline must be\n  frozen first (CLAUDE.md; AI spec sections 1-2)."
    )


def run(
    samples_dir: Path,
    *,
    model_id: str = MODEL_ID,
    offline: bool = False,
    policy: ReviewPolicy | None = None,
    json_out: Path | None = None,
) -> int:
    """Score a labelled folder and print the disaggregated report."""
    policy = policy or ReviewPolicy()
    pairs, warnings = discover_images(samples_dir)

    scorer = ZeroShotCategoryScorer(model_id, offline=offline)
    source = (
        "local cache only"
        if scorer.offline
        else "downloads on first run, then uses the cache"
    )
    print(f"Loading {model_id} ({source})...")
    print(f"Scoring {len(pairs)} image(s):")
    scored, failures = score_folder(pairs, scorer)

    if not scored:
        print("\nNo image could be scored. Failures:")
        for failure in failures:
            print(f"  - {failure}")
        return 1

    rows = per_category_table(scored, policy)
    matrix = confusion(scored)
    curve = coverage_curve(
        scored,
        min_margin=policy.min_margin,
        min_absolute_match=policy.min_absolute_match,
    )

    _print_header(scorer, samples_dir, len(scored), policy)
    if warnings:
        print("\nWarnings:")
        for warning in warnings:
            print(f"  - {warning}")
    if failures:
        print("\nImages that could not be scored:")
        for failure in failures:
            print(f"  - {failure}")

    _print_per_category(rows)
    _print_confusion(matrix)
    _print_curve(curve, policy)
    _print_interpretation(rows, scored)

    if json_out is not None:
        record = {
            "task": "CATEGORY_SUGGESTION_EVALUATION",
            "model_id": model_id,
            "prompt_version": PROMPT_VERSION,
            "model_version": f"{model_id}+{PROMPT_VERSION}",
            "created_at": utc_now(),
            "device": scorer.device,
            "offline": scorer.offline,
            "samples_dir": str(samples_dir),
            "review_policy": {
                "min_confidence": policy.min_confidence,
                "min_margin": policy.min_margin,
                "min_absolute_match": policy.min_absolute_match,
            },
            "images_scored": len(scored),
            "per_category": rows,
            "confusion_matrix": {
                "labels": list(EXPECTED_CODES),
                "rows_are_true_labels": True,
                "matrix": matrix,
            },
            "coverage_curve": curve,
            "warnings": warnings,
            "failures": failures,
            "images": [
                {
                    "file": item.path.name,
                    "true_label": item.true_label,
                    "suggested": item.predicted,
                    "correct": item.correct,
                    "ranked": [
                        {
                            "category": score.code,
                            "confidence": round(score.confidence, 4),
                            "absolute_match": round(score.absolute_match, 4),
                            "matched_prompt": score.best_prompt,
                        }
                        for score in item.scores
                    ],
                }
                for item in scored
            ],
            "notes": (
                "Recommendations measured against human labels. Not a "
                "determination about truth, any report, or any person. "
                "Reproduce with the model_id and prompt_version recorded above."
            ),
        }
        json_out.write_text(json.dumps(record, indent=2), encoding="utf-8")
        print(f"\nRun record written to {json_out}")

    return 0


def build_parser() -> argparse.ArgumentParser:
    default_samples = Path(__file__).resolve().parent / "samples"
    parser = argparse.ArgumentParser(
        description=(
            "Evaluate zero-shot SaloneFix category suggestion on a locally "
            "labelled image folder (research spike)."
        )
    )
    parser.add_argument(
        "--samples",
        type=Path,
        default=default_samples,
        help="labelled folder, one subfolder per category code",
    )
    parser.add_argument("--model-id", default=MODEL_ID, help="Hugging Face model id")
    parser.add_argument(
        "--min-confidence", type=float, default=DEFAULT_MIN_CONFIDENCE
    )
    parser.add_argument("--min-margin", type=float, default=DEFAULT_MIN_MARGIN)
    parser.add_argument(
        "--min-absolute-match", type=float, default=DEFAULT_MIN_ABSOLUTE_MATCH
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="use only the local Hugging Face cache (no network)",
    )
    parser.add_argument(
        "--json-out", type=Path, default=None, help="write a reproducible run record"
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    # Fail loudly if the prompt set has drifted from the seeded categories.
    build_categories()
    try:
        return run(
            args.samples,
            model_id=args.model_id,
            offline=args.offline,
            policy=ReviewPolicy(
                min_confidence=args.min_confidence,
                min_margin=args.min_margin,
                min_absolute_match=args.min_absolute_match,
            ),
            json_out=args.json_out,
        )
    except (FileNotFoundError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
