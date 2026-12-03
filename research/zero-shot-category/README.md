# Zero-shot category suggestion — research spike

A standalone, offline evaluation of whether zero-shot image–text
classification can suggest SaloneFix incident categories well enough to be
worth pursuing in a later phase.

**This is a research spike, not a feature.** It lives entirely outside the
running application: it imports nothing from `backend/app`, adds nothing to
`backend/requirements.txt`, has its own virtualenv, and has no code path that
reaches an HTTP endpoint, a database row, or a moderator screen.

---

## Why this exists, and what may not be done with it

SaloneFix ships with `AI_ENABLED=False` and `WHATSAPP_ENABLED=False` by
deliberate design. The project's methodology requires a frozen **human-only
baseline** to be measured *before* any automated assistance reaches a
moderator, because the research question — whether hybrid human + AI
verification beats human-only — cannot be answered once the baseline is
contaminated. That baseline has not yet been measured.

So the rule for this directory is narrow and it is not negotiable:

> A promising result here is **a finding to report**, not a reason to wire the
> model in. Nothing this spike produces may reach a moderator screen or
> influence a lifecycle transition until the human-only baseline is frozen and
> the product owner authorises the phase transition.

See `CLAUDE.md` and `docs/specs/06-ai/ai-strategy-and-build-rules.md`
sections 1–2.

The reason a *zero-shot* model is the right probe is practical: open datasets
for potholes and waste exist, but none depict Freetown — unpaved and partly
paved roads, open roadside gutters, informal dump sites, municipal standpipes
and market stalls. A zero-shot model needs no training set at all. It needs
only a small, locally collected, locally labelled set for **evaluation**, which
is what the team can realistically produce by hand.

### Language rules, enforced throughout

Per the AI output rules (`06-ai/ai-strategy-and-build-rules.md` section 6), and
the project's exclusion of findings of dishonesty against any person:

- Output is a **recommendation** for a moderator to accept, correct or ignore.
  It is never a determination about truth, about whether a report is genuine,
  or about any person.
- The permitted vocabulary is `requires_human_review` and
  `evidence_inconsistency_detected`.
- There is **no "fraud" language anywhere in this directory**, and none may be
  added. `consistency.py` scores the agreement between two artefacts — a block
  of text and an image — and deliberately has no vocabulary for characterising
  the person who submitted them.

---

## Model and prompt version

| | |
|---|---|
| **Model id** | `google/siglip2-base-patch16-224` |
| **Prompt version** | `zsc-prompts-v1` (`categories.py`, `PROMPT_VERSION`) |
| **Recorded as** | `model_version: "google/siglip2-base-patch16-224+zsc-prompts-v1"` |

Every record emitted by any of the three scripts carries both the model id and
the prompt version, in `model_version` and again in a `provenance` block. A
result without both is not reproducible and should not be quoted.

**Bump `PROMPT_VERSION` whenever any prompt string changes.** Results recorded
under different prompt versions are not comparable, and the version string is
the only thing that will tell you so six weeks later.

SigLIP 2 is trained with a *sigmoid* objective, not a softmax one, so each
image–text pair gets its own independent probability. The scripts use both
framings, because they answer different questions:

- **`absolute_match`** — the independent sigmoid probability of the best
  prompt. Answers *does this photograph look like any SaloneFix category at
  all?* A photograph of something irrelevant scores low on all four.
- **`confidence`** — the category's share of a four-way softmax. Answers *given
  that this is one of the four, which?* This is the value in the `confidence`
  field of the adapter contract.

A suggestion can have high `confidence` and low `absolute_match`: the model is
confident in a ranking of four options none of which fit. The review policy
checks both.

---

## Setup

Python 3.12+ (developed and run on 3.14). A dedicated virtualenv — **not**
`backend/.venv`:

```powershell
py -m venv research/zero-shot-category/.venv
```

```powershell
research/zero-shot-category/.venv/Scripts/python.exe -m pip install -r research/zero-shot-category/requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu
```

The CPU wheel index keeps the torch download to roughly 130 MB instead of
several gigabytes. This spike needs no GPU; it runs fine on a laptop.

### Caching the model, then running with no network

The first run downloads the model to the Hugging Face cache
(`%USERPROFILE%\.cache\huggingface` unless `HF_HOME` says otherwise). This is a
**one-time setup step and it needs network access**. Budget for it:

| | |
|---|---|
| `model.safetensors` | 1,500.8 MB |
| `tokenizer.json` | 34.4 MB |
| `tokenizer.model` | 4.2 MB |
| **Total** | **~1.54 GB** |

The text tower carries a 256k-entry Gemma vocabulary, which is why a "base"
model is this large. On a slow connection this is the long pole — at roughly
200 kB/s it takes about two hours, so start it before you need it. It happens
once per machine; every later run reads the cache.

After that, every script takes `--offline` and runs with no network access at
all:

```powershell
research/zero-shot-category/.venv/Scripts/python.exe research/zero-shot-category/classify.py photo.jpg --offline
```

`--offline` sets `local_files_only`, so a missing cache fails loudly rather
than silently reaching for the network. Setting `HF_HUB_OFFLINE=1` has the same
effect without the flag.

**Let the first download finish before using `--offline`.** On an *incomplete*
cache, `--offline` fails with a misleading error:

```
ValueError: `tiktoken` is required to read a `tiktoken` file.
```

That is not about `tiktoken`. It means `tokenizer.json` — the fast tokenizer —
is not in the cache, so transformers fell back to converting the slow
`tokenizer.model` and needed a library it does not have. The fix is to complete
the download online once, not to install `tiktoken`. A complete cache loads the
fast tokenizer directly and never takes that path.

---

## The three scripts

Run them from inside the directory (they import each other as local modules):

```powershell
cd research/zero-shot-category
```

### 1. `classify.py` — category suggestion

Scores one photograph against the four category prompt ensembles.

```powershell
.venv/Scripts/python.exe classify.py samples/ROAD_POTHOLE/photo.jpg --offline
```

Output follows the AI adapter contract
(`06-ai/ai-strategy-and-build-rules.md` section 4) — `report_id`, `task`,
`model_version`, `result`, `failure`, `created_at` — with `result` carrying
`category`, `confidence`, `signals` and `requires_human_review`. A `provenance`
block is added to satisfy section 5, which requires the model version,
configuration version and time to be recorded with every result.

`requires_human_review` is set when **any** of three rules fires:

| Rule | Default | Meaning |
|---|---|---|
| `low_confidence` | `confidence < 0.65` | not discriminating between categories |
| `close_runner_up` | top − second `< 0.15` | two categories fit about equally well |
| `weak_absolute_match` | `absolute_match < 0.10` | nothing in the image matched any category |

All three are configurable (`--min-confidence`, `--min-margin`,
`--min-absolute-match`) and all are swept by `evaluate.py` rather than being
presented as settled values.

On any failure — unreadable image, missing model — the record carries
`result: null` and a populated `failure` block instead of raising. An
unavailable AI dependency must never break a human workflow.

### 2. `consistency.py` — text–image agreement

Scores a supplied description against the photograph, so a report whose two
pieces of evidence point in different directions can reach a human sooner. This
is the check described in Chapter One of
`docs/report/salonefix-project-report.md`: the *single-source verification gap*
and the *automation-error problem* ("the text may contradict the image").

```powershell
.venv/Scripts/python.exe consistency.py photo.jpg --text "Blocked gutter flooding the road at Congo Cross" --offline
```

Returns a `similarity` score and a `conflict` flag, built from two
measurements taken in one forward pass so they are directly comparable:

- `similarity` — the description's own independent agreement with the image.
- `shortfall` — how far the description falls below the best-matching *category
  prompt* on the same image. A large shortfall means the photograph matches a
  known scene type well while the description matches it poorly.

**The thresholds are uncalibrated placeholders and the code says so in its
output.** SigLIP probabilities are low in absolute terms even for captions that
fit well, and citizen prose is not caption-shaped. Calibrate on locally
collected description/photograph pairs before quoting any conflict rate, and
report the false-positive rate next to it.

A low score has innocent causes far more common than contradiction: an abstract
description ("this has been a problem for months"), one that names a location
rather than a scene, a photograph taken at night or in rain, or Krio and Sierra
Leonean English phrasing that a model trained on English web captions handles
poorly. That last case is a **fairness concern**, not a curiosity: it would
cause the check to fire more often for residents writing in their own register.
It needs measuring before this capability is considered further.

### 3. `evaluate.py` — per-category metrics

Runs a labelled folder through the classifier and reports per-category
precision, recall, F1 and support; a confusion matrix; and the
accuracy-versus-coverage curve as the review threshold varies.

```powershell
.venv/Scripts/python.exe evaluate.py --samples samples --offline --json-out run.json
```

See `samples/README.md` for the expected layout (one subfolder per category
code) and for how to label without turning the evaluation into a tautology.

**There is deliberately no single headline accuracy figure.** A pooled accuracy
over four categories with a handful of images each is not a finding, and
quoting one would misrepresent this spike. The report leads with the
per-category table, because a category recommendation is only as useful as its
worst category — that is where a moderator is misled.

The accuracy-versus-coverage curve is the number that decides whether a
human-in-the-loop design is worth building:

- **coverage** — the share of images the policy would let through *without*
  human review, i.e. the moderator work that could be skipped;
- **accuracy on covered** — correctness among exactly those images, i.e. what
  skipping that work would cost.

Per-category coverage is printed alongside, because a threshold whose pooled
coverage looks acceptable can still route nearly every image of one category to
review.

`--json-out` writes a run record carrying the model id, prompt version,
timestamp, thresholds, every per-image ranking, and any warnings or failures.

### Testing the decision logic

The threshold rules decide when a human gets involved, so they are tested
directly. The tests need no model and no ML dependencies — any interpreter will
run them, because `classify.py` and `consistency.py` import torch only inside
methods:

```powershell
.venv/Scripts/python.exe test_policies.py
```

They are not collected by the application gates: both `scripts/check.ps1` and
CI run pytest from `backend/`.

---

## Reproducing a run

1. Note the `model_id` and `prompt_version` from the run record you want to
   reproduce.
2. Check out the commit whose `categories.py` carries that `PROMPT_VERSION`.
   The version string is the contract; the prompt text is what actually
   produced the numbers.
3. Recreate the venv from `requirements.txt`.
4. Point `--samples` at the same labelled folder — the images are not in the
   repository, so reproduction needs the collecting machine or an agreed copy.
5. Re-run with the same `--min-confidence`, `--min-margin` and
   `--min-absolute-match` as the record's `review_policy` block.

Scoring is deterministic: the model runs under `torch.no_grad()` in eval mode
with no sampling, so the same image, prompts and thresholds give the same
numbers on the same hardware. Small floating-point differences across CPU
architectures are possible and will not change a category ranking that was not
already borderline.

---

## Honest limitations

- **Sample size.** At a handful of images per category, per-category metrics
  move by large steps on a single image. `evaluate.py` prints a caution below
  ten images per category and that caution should be believed.
- **Prompt sensitivity.** Zero-shot results depend heavily on wording. These
  prompts are a first draft, written for a Freetown street scene but not tuned
  against held-out data. Tuning them against the evaluation set would make the
  reported metrics optimistic; if prompts are tuned, that needs a separate
  held-out split and a new `PROMPT_VERSION`.
- **Overlapping categories.** A pothole full of standing water, or a dump site
  in a gutter, genuinely belongs to two categories. A single-label metric
  penalises the model for a reasonable answer. The confusion matrix is the
  honest view here, not the F1 column.
- **Labeller agreement is the real ceiling.** Two human labellers disagreeing
  on an image bounds any score the model can meaningfully be held to. Record
  disagreements; `samples/README.md` explains why.
- **This measures image classification only.** It says nothing about whether a
  recommendation would actually help a moderator decide faster or better. That
  is the hybrid-phase question, and it needs the frozen baseline plus a
  human-subjects comparison — not a stronger F1.

## Files

| File | Purpose |
|---|---|
| `categories.py` | Reads the four live category codes from the backend seed; holds the versioned prompt ensembles and scene-evidence signal tokens |
| `classify.py` | Loads SigLIP 2, scores an image, applies the review policy, emits an adapter-shaped record |
| `consistency.py` | Scores a description against an image; returns similarity and a conflict flag |
| `evaluate.py` | Per-category precision/recall/F1, confusion matrix, accuracy-versus-coverage curve |
| `test_policies.py` | Tests for the review and conflict thresholds and the coverage curve; needs no model and no ML dependencies |
| `requirements.txt` | Spike dependencies, deliberately separate from the backend |
| `samples/README.md` | Expected folder layout and labelling guidance; no images are committed |
