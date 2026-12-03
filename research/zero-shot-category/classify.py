"""Zero-shot SaloneFix category suggestion with SigLIP 2.

RESEARCH SPIKE -- NOT APPLICATION CODE.

This module lives entirely outside the running system. It imports nothing from
``backend/app`` and contributes nothing to ``backend/requirements.txt``. Its
output is a *recommendation for a human moderator to accept, correct or ignore*.
It is not a determination about truth, about whether a report is genuine, or
about any person. Nothing here may reach a moderator screen or influence a
lifecycle transition until the human-only baseline is frozen and the product
owner authorises the phase transition (CLAUDE.md; ``docs/specs/06-ai/
ai-strategy-and-build-rules.md`` sections 1-2).

Why zero-shot: the open pothole and waste datasets depict no Freetown street
scene, so no training set exists for this setting. A zero-shot image-text model
needs none -- only a small locally collected, locally labelled set for
*evaluation*, which is what ``evaluate.py`` consumes.

Usage::

    python classify.py path/to/photo.jpg
    python classify.py photo.jpg --json --report-id 7f3a...  --offline
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

from categories import PROMPT_VERSION, Category, build_categories, flatten_prompts

# --- Fixed research configuration ------------------------------------------

MODEL_ID = "google/siglip2-base-patch16-224"
TASK = "CATEGORY_SUGGESTION"

# SigLIP text towers are trained with a fixed-length text input; the processor
# must be called with padding="max_length" or scores are not comparable.
TEXT_MAX_LENGTH = 64

# Review-policy defaults. All three are configurable, and all three are swept by
# evaluate.py rather than being presented as settled values.
DEFAULT_MIN_CONFIDENCE = 0.65
DEFAULT_MIN_MARGIN = 0.15
DEFAULT_MIN_ABSOLUTE_MATCH = 0.10


@dataclass(frozen=True)
class ReviewPolicy:
    """Thresholds that decide when a suggestion must go to a human.

    Attributes:
        min_confidence: Floor for the top category share of the four-way
            softmax. Below it, the model is not discriminating between
            categories.
        min_margin: Floor for the gap between the top and second category
            share. A small gap means two categories fit about equally well.
        min_absolute_match: Floor for the strongest independent (sigmoid)
            prompt probability. Below it, *nothing* in the image matched any
            category well, even if one category happens to lead the softmax.
    """

    min_confidence: float = DEFAULT_MIN_CONFIDENCE
    min_margin: float = DEFAULT_MIN_MARGIN
    min_absolute_match: float = DEFAULT_MIN_ABSOLUTE_MATCH


@dataclass(frozen=True)
class CategoryScore:
    """Per-category score for one image."""

    code: str
    name: str
    confidence: float
    """Share of the four-way softmax over categories -- a relative score."""
    absolute_match: float
    """Independent sigmoid probability of the best prompt -- an absolute score.

    SigLIP is trained with a sigmoid loss, so each image-text pair gets its own
    probability. A photograph of something irrelevant scores low on all four.
    """
    best_prompt: str
    signal: str


@dataclass(frozen=True)
class ReviewOutcome:
    """Whether a scored image needs a human, and which rule said so."""

    requires_human_review: bool
    reasons: tuple[str, ...]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def decide_review(
    scores: Sequence[CategoryScore], policy: ReviewPolicy
) -> ReviewOutcome:
    """Apply the review policy to ranked category scores.

    Pure function: no model, no I/O. ``evaluate.py`` reuses it to sweep
    thresholds over cached scores without re-running the model.
    """
    if not scores:
        return ReviewOutcome(True, ("no_category_scored",))

    top = scores[0]
    runner_up = scores[1] if len(scores) > 1 else None
    margin = top.confidence - runner_up.confidence if runner_up else top.confidence

    reasons: list[str] = []
    if top.absolute_match < policy.min_absolute_match:
        reasons.append("weak_absolute_match")
    if top.confidence < policy.min_confidence:
        reasons.append("low_confidence")
    if margin < policy.min_margin:
        reasons.append("close_runner_up")

    return ReviewOutcome(bool(reasons), tuple(reasons))


class ZeroShotCategoryScorer:
    """Loads SigLIP 2 once and scores images against the category prompts.

    The model is loaded lazily on first use and then reused, so ``evaluate.py``
    pays the load cost once for a whole folder.
    """

    def __init__(
        self,
        model_id: str = MODEL_ID,
        *,
        offline: bool = False,
        device: str | None = None,
    ) -> None:
        self.model_id = model_id
        self.offline = offline or os.environ.get("HF_HUB_OFFLINE") == "1"
        self._requested_device = device
        self._model = None
        self._processor = None
        self._device = None
        self._categories: tuple[Category, ...] | None = None

    # -- loading ------------------------------------------------------------

    def _load(self) -> None:
        if self._model is not None:
            return

        import torch
        from transformers import AutoModel, AutoProcessor

        self._processor = AutoProcessor.from_pretrained(
            self.model_id, local_files_only=self.offline
        )
        model = AutoModel.from_pretrained(
            self.model_id, local_files_only=self.offline
        )
        model.eval()

        if self._requested_device:
            device = self._requested_device
        else:
            device = "cuda" if torch.cuda.is_available() else "cpu"
        self._device = device
        self._model = model.to(device)

    @property
    def categories(self) -> tuple[Category, ...]:
        if self._categories is None:
            self._categories = build_categories()
        return self._categories

    @property
    def device(self) -> str:
        self._load()
        assert self._device is not None
        return self._device

    # -- scoring ------------------------------------------------------------

    def score_texts(self, image, texts: Sequence[str]) -> list[float]:
        """Return the raw SigLIP logit for the image against each text.

        Shared with :mod:`consistency`, which scores a citizen description
        rather than a category prompt.
        """
        self._load()
        import torch

        inputs = self._processor(
            text=list(texts),
            images=image,
            padding="max_length",
            max_length=TEXT_MAX_LENGTH,
            truncation=True,
            return_tensors="pt",
        ).to(self._device)

        with torch.no_grad():
            outputs = self._model(**inputs)

        # logits_per_image: (1, len(texts)) -- one logit per text.
        return outputs.logits_per_image[0].float().cpu().tolist()

    def score_image(self, image) -> list[CategoryScore]:
        """Score one open image against every category, ranked best first."""
        import torch

        categories = self.categories
        prompts, owners = flatten_prompts(categories)
        logits = self.score_texts(image, prompts)

        # Independent per-prompt probability (SigLIP sigmoid objective).
        sigmoids = torch.sigmoid(torch.tensor(logits)).tolist()

        # Prompt ensembling: a category is represented by its strongest prompt,
        # and that prompt is reported so a reviewer can see what matched.
        best_per_code: dict[str, tuple[float, float, str]] = {}
        for logit, sigmoid, owner, prompt in zip(logits, sigmoids, owners, prompts):
            current = best_per_code.get(owner)
            if current is None or logit > current[0]:
                best_per_code[owner] = (logit, sigmoid, prompt)

        ordered = [category.code for category in categories]
        category_logits = torch.tensor([best_per_code[code][0] for code in ordered])
        confidences = torch.softmax(category_logits, dim=0).tolist()

        by_code = {category.code: category for category in categories}
        scores = [
            CategoryScore(
                code=code,
                name=by_code[code].name,
                confidence=float(confidence),
                absolute_match=float(best_per_code[code][1]),
                best_prompt=best_per_code[code][2],
                signal=by_code[code].signal,
            )
            for code, confidence in zip(ordered, confidences)
        ]
        scores.sort(key=lambda score: score.confidence, reverse=True)
        return scores

    # -- adapter-shaped output ---------------------------------------------

    def suggest(
        self,
        image_path: str | Path,
        *,
        policy: ReviewPolicy | None = None,
        report_id: str | None = None,
    ) -> dict:
        """Score an image and return an adapter-contract-shaped record.

        Shape follows ``docs/specs/06-ai/ai-strategy-and-build-rules.md``
        section 4. A ``provenance`` block is added to satisfy section 5, which
        requires the provider/model version, the configuration version and the
        time to be recorded with every result.

        On failure the record carries ``result: None`` and a populated
        ``failure`` block rather than raising, mirroring the rule that an
        unavailable AI dependency must never break the human workflow.
        """
        policy = policy or ReviewPolicy()
        path = Path(image_path)

        try:
            from PIL import Image

            with Image.open(path) as handle:
                image = handle.convert("RGB")
                scores = self.score_image(image)
        except Exception as exc:  # noqa: BLE001 - spike must degrade, not crash
            return self._record(
                report_id=report_id,
                path=path,
                result=None,
                failure={
                    "error_type": type(exc).__name__,
                    "message": str(exc),
                },
                policy=policy,
            )

        top = scores[0]
        outcome = decide_review(scores, policy)

        result = {
            "category": top.code,
            "confidence": round(top.confidence, 4),
            "signals": [top.signal, *outcome.reasons],
            "requires_human_review": outcome.requires_human_review,
            # Everything below is evidence for the reviewer, not a verdict.
            "recommendation_only": True,
            "absolute_match": round(top.absolute_match, 4),
            "matched_prompt": top.best_prompt,
            "ranked_categories": [
                {
                    "category": score.code,
                    "confidence": round(score.confidence, 4),
                    "absolute_match": round(score.absolute_match, 4),
                    "matched_prompt": score.best_prompt,
                }
                for score in scores
            ],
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
        policy: ReviewPolicy,
    ) -> dict:
        return {
            "report_id": report_id,
            "task": TASK,
            "model_version": f"{self.model_id}+{PROMPT_VERSION}",
            "result": result,
            "failure": failure,
            "created_at": utc_now(),
            "provenance": {
                "model_id": self.model_id,
                "prompt_version": PROMPT_VERSION,
                "image": path.name,
                "review_policy": {
                    "min_confidence": policy.min_confidence,
                    "min_margin": policy.min_margin,
                    "min_absolute_match": policy.min_absolute_match,
                },
                "offline": self.offline,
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
    print("\nSuggested category (a recommendation for a moderator to accept,")
    print("correct or ignore -- not a determination about this report):")
    print(f"  {result['category']}  confidence {result['confidence']:.3f}")
    print(f"  matched prompt: {result['matched_prompt']}")
    print(f"  signals: {', '.join(result['signals'])}")
    flag = "YES" if result["requires_human_review"] else "no"
    print(f"  requires_human_review: {flag}")

    print("\nAll categories ranked:")
    for entry in result["ranked_categories"]:
        print(
            f"  {entry['category']:<20} confidence {entry['confidence']:.3f}"
            f"   absolute {entry['absolute_match']:.3f}"
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Suggest a SaloneFix category for one photograph (research spike; "
            "recommendation only, never a determination about a report or a "
            "person)."
        )
    )
    parser.add_argument("image", type=Path, help="path to a local image file")
    parser.add_argument("--report-id", default=None, help="optional report uuid")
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
    parser.add_argument("--json", action="store_true", help="print the raw record")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    policy = ReviewPolicy(
        min_confidence=args.min_confidence,
        min_margin=args.min_margin,
        min_absolute_match=args.min_absolute_match,
    )
    scorer = ZeroShotCategoryScorer(args.model_id, offline=args.offline)
    record = scorer.suggest(args.image, policy=policy, report_id=args.report_id)

    if args.json:
        print(json.dumps(record, indent=2))
    else:
        _print_human(record)

    return 1 if record["failure"] is not None else 0


if __name__ == "__main__":
    sys.exit(main())
