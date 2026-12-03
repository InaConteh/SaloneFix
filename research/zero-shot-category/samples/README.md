# Evaluation images

`evaluate.py` reads this folder. It is empty in the repository by design: **no
images are committed here, ever.** Field photographs are personal data about
real places and sometimes real people, and this repository is not an approved
store for them. Collect them locally, keep them locally, commit only the
derived metrics.

## Layout

One subfolder per live category code. The folder name *is* the human label, so
it must match the category code exactly:

```
samples/
├── ROAD_POTHOLE/
│   ├── pothole-wilkinson-01.jpg
│   └── pothole-congo-cross-02.jpg
├── DRAINAGE_FLOODING/
│   └── gutter-blocked-kissy-01.jpg
├── WASTE_MANAGEMENT/
│   └── dump-site-lumley-01.jpg
└── PUBLIC_FACILITIES/
    └── street-light-broken-aberdeen-01.jpg
```

Accepted file types: `.jpg`, `.jpeg`, `.png`, `.webp`, `.bmp`.

The four codes are read from the application seed
(`backend/app/db/init_db.py`) at run time. If a category is ever added there,
`evaluate.py` refuses to run until prompts exist for it, rather than quietly
scoring against a stale set.

A folder whose name is not one of the four codes is skipped with a warning. A
category with no images is reported as unmeasurable rather than scored as zero.

## Labelling the images

The folder a photograph sits in is the ground truth it is scored against, so
the labelling is the experiment. Three things matter:

1. **Label what the photograph shows, not what the reporter wrote.** This
   folder measures image classification. If a photograph shows a flooded street
   and the description mentions a pothole, the photograph belongs in
   `DRAINAGE_FLOODING` — and that pair is a good test case for
   `consistency.py`, kept separately.
2. **Label independently of the model.** Do not look at a `classify.py` result
   and then decide a folder. That turns the evaluation into a tautology. Label
   first, score second.
3. **Record who labelled and when.** Keep a short local note alongside the
   images: who assigned each label, the date, and any case two labellers
   disagreed on. Disagreement between two human labellers is the ceiling on any
   score the model can meaningfully be held to, and the evaluation protocol in
   `docs/specs/09-research/evaluation-protocol.md` expects the ground-truth
   procedure to be documented.

## How many images

Enough for the scripts to run end to end: a handful per category. Enough to
report a number anyone should act on: considerably more.

`evaluate.py` prints a caution for any category with fewer than ten images, and
that caution is accurate — at five images per category, one image moves
precision by 0.2. Treat a small run as a check that the pipeline works and as a
rough indication of direction, never as measured performance.

Genuinely hard cases are worth more than easy ones. A pothole filled with
standing water is both `ROAD_POTHOLE` and `DRAINAGE_FLOODING` to a camera; a
dump site in a gutter is both `WASTE_MANAGEMENT` and `DRAINAGE_FLOODING`. Those
are the images that reveal whether the suggestion is usable, and the confusion
matrix is there to show them.

## Keeping them out of git

`.gitignore` in the parent folder ignores everything under `samples/` except
this file. Before committing, confirm:

```powershell
git status --short research/zero-shot-category/
```

No image path should appear.
