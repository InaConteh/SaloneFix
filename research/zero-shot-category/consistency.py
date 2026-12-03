"""Text-image consistency scoring for the SaloneFix category spike.

RESEARCH SPIKE -- NOT APPLICATION CODE.

Chapter One of ``docs/report/salonefix-project-report.md`` names two problems
this addresses. The *single-source verification gap*: one image and one
description are often insufficient to establish that a problem exists and is
where it was reported. The *automation-error problem*: "an image may be
unclear, the text may contradict the image, or a model may assign a category
confidently and wrongly", so routing every prediction automatically lets such
errors into the institutional workflow unreviewed.

This module scores how well a supplied description agrees with the supplied
photograph, so that a *report* whose two pieces of evidence point in different
directions can be put in front of a human sooner.

What this is not
----------------
The score is a property of two artefacts -- a block of text and an image. It is
not a statement about the person who submitted them, their honesty, or their
intent. Per ``docs/specs/06-ai/ai-strategy-and-build-rules.md`` section 6 this
module emits only ``evidence_inconsistency_detected`` and ``requires_review``.
There is deliberately no vocabulary in this file for accusing anyone of
anything, and none may be added.

A low score has innocent causes that are far more common than contradiction:
a description that is abstract ("this has been a problem for months"), one that
names a location rather than a scene, a photograph taken at night or in rain, or
simply Krio or Sierra Leonean English phrasing that a model trained on web
captions handles poorly. That last case is a fairness concern and a reason the
thresholds below must be calibrated on locally collected text before the output
is shown to anyone.

Usage::

    python consistency.py photo.jpg --text "Big pothole on Wilkinson Road"
    python consistency.py photo.jpg --text-file description.txt --json
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

from categories import PROMPT_VERSION, flatten_prompts
from classify import MODEL_ID, ZeroShotCategoryScorer, utc_now

TASK = "TEXT_IMAGE_CONSISTENCY"

# PLACEHOLDER THRESHOLDS -- not yet calibrated.
#
# SigLIP sigmoid probabilities are low in absolute terms even for captions that
# fit well, and citizen prose is not caption-shaped. These defaults are a
# starting point for the sweep in evaluate.py, NOT findings. Calibrate them on
# locally collected description/photograph pairs before quoting any conflict
# rate, and report the false-positive rate alongside it.
DEFAULT_MIN_SIMILARITY = 0.05
DEFAULT_MAX_SHORTFALL = 0.25


@dataclass(frozen=True)
class ConsistencyPolicy:
    """Thresholds that decide when text and image disagree enough to review.

    Attributes:
        min_similarity: Floor for the description own agreement with the image.
        max_shortfall: Ceiling for how far the description may fall below the
            best-matching category prompt on the same image. A large shortfall
            means the photograph matches a known scene type well while the
            description matches it poorly.
    """

    min_similarity: float = DEFAULT_MIN_SIMILARITY
    max_shortfall: float = DEFAULT_MAX_SHORTFALL


@dataclass(frozen=True)
class ConsistencyScore:
    """Raw agreement measurements for one description/image pair."""

    similarity: float
    """Independent sigmoid probability of the description against the image."""
    best_prompt_similarity: float
    """Same measure for the strongest category prompt on the same image."""
    best_prompt: str
    best_prompt_category: str

    @property
    def shortfall(self) -> float:
        """How far the description falls below the best category prompt.

        Clamped at zero: a description that beats every generic prompt is simply
        a good description, not a negative shortfall.
        """
        return max(0.0, self.best_prompt_similarity - self.similarity)


def decide_conflict(
    score: ConsistencyScore, policy: ConsistencyPolicy
) -> tuple[bool, tuple[str, ...]]:
    """Apply the consistency policy. Pure function, reusable for sweeps."""
    reasons: list[str] = []
    if score.similarity < policy.min_similarity:
        reasons.append("description_weakly_matches_image")
    if score.shortfall > policy.max_shortfall:
        reasons.append("image_matches_other_scene_type_more_closely")
    return bool(reasons), tuple(reasons)


class TextImageConsistencyScorer:
    """Scores a description against an image, reusing one loaded SigLIP model."""

    def __init__(self, scorer: ZeroShotCategoryScorer | None = None, **kwargs) -> None:
        self._scorer = scorer or ZeroShotCategoryScorer(**kwargs)

    @property
    def scorer(self) -> ZeroShotCategoryScorer:
        return self._scorer

    def score_pair(self, image, description: str) -> ConsistencyScore:
        """Score one open image against one description."""
        import torch

        categories = self._scorer.categories
        prompts, owners = flatten_prompts(categories)

        # One forward pass covers the description and every category prompt, so
        # the two measurements are directly comparable.
        texts = [description, *prompts]
        logits = self._scorer.score_texts(image, texts)
        sigmoids = torch.sigmoid(torch.tensor(logits)).tolist()

        description_similarity = float(sigmoids[0])
        prompt_sigmoids = sigmoids[1:]

        best_index = max(
            range(len(prompt_sigmoids)), key=lambda i: prompt_sigmoids[i]
        )
        return ConsistencyScore(
            similarity=description_similarity,
            best_prompt_similarity=float(prompt_sigmoids[best_index]),
            best_prompt=prompts[best_index],
            best_prompt_category=owners[best_index],
        )

    def check(
        self,
        image_path: str | Path,
        description: str,
        *,
        policy: ConsistencyPolicy | None = None,
        report_id: str | None = None,
    ) -> dict:
        """Return an adapter-contract-shaped consistency record.

        Degrades to a populated ``failure`` block rather than raising, so an
        unavailable dependency can never break a human workflow.
        """
        policy = policy or ConsistencyPolicy()
        path = Path(image_path)

        if not description.strip():
            return self._record(
                report_id=report_id,
                path=path,
                result=None,
                failure={
                    "error_type": "ValueError",
                    "message": "No description supplied; nothing to compare.",
                },
                policy=policy,
            )

        try:
            from PIL import Image

            with Image.open(path) as handle:
                image = handle.convert("RGB")
                score = self.score_pair(image, description)
        except Exception as exc:  # noqa: BLE001 - spike must degrade, not crash
            return self._record(
                report_id=report_id,
                path=path,
                result=None,
                failure={"error_type": type(exc).__name__, "message": str(exc)},
                policy=policy,
            )

        conflict, reasons = decide_conflict(score, policy)

        result = {
            "similarity": round(score.similarity, 4),
            "conflict": conflict,
            # Per the AI output rules, the only permitted vocabulary.
            "signals": [
                *reasons,
                *(["evidence_inconsistency_detected"] if conflict else []),
            ],
            "requires_human_review": conflict,
            "recommendation_only": True,
            "comparison": {
                "best_matching_prompt": score.best_prompt,
                "best_matching_prompt_category": score.best_prompt_category,
                "best_matching_prompt_similarity": round(
                    score.best_prompt_similarity, 4
                ),
                "shortfall": round(score.shortfall, 4),
            },
            "interpretation_note": (
                "A low score measures agreement between two artefacts, a text "
                "and an image. It is not a finding about any person. Abstract "
                "wording, a night or rain photograph, or Krio and Sierra "
                "Leonean English phrasing all lower this score without any "
                "inconsistency being present."
            ),
        }
        return self._record(
            report_id=report_id,
            path=path,
            result=result,
            failure=None,
            policy=policy,
        )

    def _record(
        self,
        *,
        report_id: str | None,
        path: Path,
        result: dict | None,
        failure: dict | None,
        policy: ConsistencyPolicy,
    ) -> dict:
        return {
            "report_id": report_id,
            "task": TASK,
            "model_version": f"{self._scorer.model_id}+{PROMPT_VERSION}",
            "result": result,
            "failure": failure,
            "created_at": utc_now(),
            "provenance": {
                "model_id": self._scorer.model_id,
                "prompt_version": PROMPT_VERSION,
                "image": path.name,
                "consistency_policy": {
                    "min_similarity": policy.min_similarity,
                    "max_shortfall": policy.max_shortfall,
                    "calibrated": False,
                },
                "offline": self._scorer.offline,
            },
        }


def _print_human(record: dict) -> None:
    provenance = record["provenance"]
    print(f"image          : {provenance['image']}")
    print(f"model          : {provenance['model_id']}")
    print(f"prompt version : {provenance['prompt_version']}")
    print(f"scored at      : {record['created_at']}")

    if record["failure"] is not None:
        failure = record["failure"]
        print(f"\nFAILED: {failure['error_type']}: {failure['message']}")
        print("No recommendation produced. The human workflow is unaffected.")
        return

    result = record["result"]
    comparison = result["comparison"]
    print(f"\ntext-image similarity      : {result['similarity']:.4f}")
    print(
        f"best category prompt       : {comparison['best_matching_prompt_similarity']:.4f}"
        f"  ({comparison['best_matching_prompt_category']})"
    )
    print(f"  {comparison['best_matching_prompt']}")
    print(f"shortfall                  : {comparison['shortfall']:.4f}")
    flag = "YES" if result["conflict"] else "no"
    print(f"\nevidence inconsistency flag: {flag}")
    if result["signals"]:
        print(f"signals: {', '.join(result['signals'])}")
    print(f"\nNote: {result['interpretation_note']}")
    print(
        "\nThresholds are uncalibrated placeholders. Calibrate on locally "
        "collected pairs before quoting any conflict rate."
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Score a description against a photograph (research spike). "
            "Measures agreement between two artefacts; never a finding about "
            "any person."
        )
    )
    parser.add_argument("image", type=Path, help="path to a local image file")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--text", help="the description to compare")
    group.add_argument(
        "--text-file", type=Path, help="file containing the description"
    )
    parser.add_argument("--report-id", default=None, help="optional report uuid")
    parser.add_argument("--model-id", default=MODEL_ID, help="Hugging Face model id")
    parser.add_argument(
        "--min-similarity", type=float, default=DEFAULT_MIN_SIMILARITY
    )
    parser.add_argument("--max-shortfall", type=float, default=DEFAULT_MAX_SHORTFALL)
    parser.add_argument(
        "--offline",
        action="store_true",
        help="use only the local Hugging Face cache (no network)",
    )
    parser.add_argument("--json", action="store_true", help="print the raw record")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    description = (
        args.text
        if args.text is not None
        else args.text_file.read_text(encoding="utf-8")
    )
    policy = ConsistencyPolicy(
        min_similarity=args.min_similarity, max_shortfall=args.max_shortfall
    )
    checker = TextImageConsistencyScorer(
        ZeroShotCategoryScorer(args.model_id, offline=args.offline)
    )
    record = checker.check(
        args.image, description, policy=policy, report_id=args.report_id
    )

    if args.json:
        print(json.dumps(record, indent=2))
    else:
        _print_human(record)

    return 1 if record["failure"] is not None else 0


if __name__ == "__main__":
    sys.exit(main())
