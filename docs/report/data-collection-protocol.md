# SaloneFix — Data Collection and Model Evaluation Protocol

**Supporting document for Chapter Two, §2.3 Data Collection Methods**

| | |
|---|---|
| **Project** | SaloneFix: An AI-Powered Integrity and Accountability Platform for Public-Service Reporting in Sierra Leone |
| **Students** | Ina M. E. Conteh (905004473) · Sahid A. G. Conteh (905004265) · Mark Lamin Ellie (905004456) |
| **Department / Faculty** | FICT / BSEM |
| **Institution** | Limkokwing University of Creative Technology, Sierra Leone |
| **Supervisor** | Ing. Oluwatosin B. Ayorinde |
| **Version / date** | 1.0 — *(insert date of adoption)* |
| **Applies to** | Phase 2 baseline measurement and Phase 3 hybrid evaluation |

---

## 1. Purpose and scope

This protocol governs how image and case data is collected, labelled, stored and used for the SaloneFix evaluation. It covers three distinct bodies of data, which must never be confused with one another:

1. **Open datasets** obtained from public repositories, used for model development only.
2. **Locally collected Freetown imagery**, used for evaluation and, optionally, for fine-tuning.
3. **System case data** produced by the running prototype, used for the human-only baseline.

It exists because the project's own rules require a documented dataset and ground-truth procedure before any artificial-intelligence work begins, and because a dissertation claim about performance in Freetown cannot rest on data from anywhere else.

The protocol is binding on all three students and on any assistant engaged in collection or labelling.

## 2. The sequencing gate

Nothing in Sections 4 to 7 may begin until the gate below is passed. This is the single most consequential rule in this document.

**Table 2.1 Preconditions before model work begins**

| # | Precondition | Source | Status at version 1.0 |
|---|---|---|---|
| 1 | The human workflow passes acceptance testing | AI strategy §2 | **Met** — 47 backend and 14 frontend tests pass |
| 2 | The human-only baseline is measured and frozen | AI strategy §2; evaluation protocol Stage B | **Not met** |
| 3 | The dataset and ground-truth procedure are documented | AI strategy §2 | **Met on adoption of this document** |
| 4 | Privacy approval for the processing is in place | AI strategy §2 | **Not met** |
| 5 | A specific value hypothesis is defined for the capability | AI strategy §2 | **Not met** |

**Why precondition 2 cannot be deferred.** The project's research question asks whether hybrid human-and-AI verification improves on human-only verification. That comparison requires a measurement of human-only performance taken *before* moderators have ever seen a machine recommendation. Once a moderator has been shown a suggestion, their unassisted judgement can no longer be observed, and the baseline is unrecoverable. The measurement window closes permanently.

A model may therefore be *developed* and *evaluated offline* against the labelled test set at any time. It may not be placed in front of a moderator until the baseline is frozen and the product owner authorises the phase transition.

## 3. Governing rules

These apply throughout and override convenience in every case.

1. **No finding about a person.** No label, output or record may assert that a citizen or officer has been dishonest. Permissible language is *evidence inconsistent*, *requires review*, *insufficient evidence*. The words "fraud" and "fake" do not appear in any label vocabulary.
2. **Evaluation data must be local.** Performance claims about Freetown require a Freetown test set. Open datasets may inform training; they may not constitute the test set.
3. **No test-set contamination.** An image used to develop, tune, prompt or fine-tune a model never appears in the test set.
4. **Nothing identifiable leaves the collection device un-redacted.** Faces, number plates, house numbers, visible documents and identifiable interiors are redacted at the point of transfer, before any upload.
5. **No local imagery is published.** Locally collected images are never uploaded to a public dataset repository, a public model repository, or any third-party service, regardless of redaction.
6. **Provenance is recorded for every item.** An image whose source, date, licence or consent status is unknown is excluded.
7. **Real, controlled and synthetic data are reported separately.** The evaluation protocol requires this and the results tables must preserve it.

## 4. Open dataset register

Open data is used for model development only: prompt design, threshold tuning and, if undertaken, fine-tuning. It is never used to report performance.

**Table 4.1 Approved open datasets**

| Dataset | Content | Size | Licence (primary source) | Permitted use |
|---|---|---|---|---|
| RDD2022 (Figshare) | Multi-national road damage | 47,420 images | CC BY 4.0 on the Figshare record | Development |
| Unisa Roadroid subset | Road damage, YOLO format | 489 images | CC BY 4.0 | Development |
| HRP4K | Pothole detection | 6,003 images | CC BY 4.0 | Development |
| Programmer-RD-AI road-issues | Potholes, damage, littering | 9,660 images | Verify on the dataset card | Development |
| TACO | Litter in context | ~1,500 images | CC BY 4.0 | Development |
| UniDataPro outdoor-garbage | Outdoor waste | 5,000+ images | **Non-commercial** — confirm academic use is permitted | Development, if licence permits |
| *(Public facilities)* | — | — | — | **No suitable dataset identified** |

**Licence discipline.** Mirrors of these datasets on secondary platforms frequently carry different licence terms than the originals: copies of RDD2022 have been observed listed as MIT, and copies of TACO as CC0, where the primary records state CC BY 4.0. **Download from the primary source named above, record the licence as stated on that record, and record the date of download.** A licence taken from a mirror is not evidence of the licence.

**The public facilities gap.** No open dataset covers markets, public toilets, street lighting or municipal structures at useful scale. One of two decisions must be recorded before model work begins:

- **(a)** `PUBLIC_FACILITIES` is excluded from the automated scope and handled by human moderation only; or
- **(b)** `PUBLIC_FACILITIES` is included using locally collected imagery only, with the resulting small sample size reported as a limitation.

Option (a) is recommended. Whichever is chosen, it is stated in the methodology and in the results.

## 5. Local collection — Freetown imagery

### 5.1 Why local data is mandatory

The open datasets above depict paved highways in Japan, the Czech Republic and the United States. Freetown presents unpaved and partially paved surfaces, different drainage construction, harmattan dust, rainy-season standing water and different waste composition. A model trained and evaluated on non-local imagery reports nothing about performance in Freetown. Local imagery is the evaluation set.

### 5.2 Sampling targets

**Table 5.1 Minimum collection targets**

| Category | Images | Distinct locations | Note |
|---|---|---|---|
| `ROAD_POTHOLE` | 60 | 20 | Include both isolated potholes and extended surface failure |
| `DRAINAGE_FLOODING` | 60 | 20 | Include dry blocked drains and standing water |
| `WASTE_MANAGEMENT` | 60 | 20 | Include bin overflow and informal dumping |
| `PUBLIC_FACILITIES` | 60 | 20 | Only if option (b) in §4 is chosen |
| **Negative / ambiguous** | 40 | — | Street scenes with no reportable problem, plus genuinely ambiguous cases |
| **Total** | **220–280** | **60–80** | |

These are minima. Collection stops at the target only if the variation requirements in §5.3 are met.

### 5.3 Variation requirements

Each category's set must span:

- **Time of day** — at least a third collected outside the 10:00–15:00 window
- **Weather** — both dry and wet conditions, since the rainy season materially changes drainage and road appearance
- **Distance** — close detail and wider context for the same subject where practical
- **Device** — at least two different phone cameras, to avoid a single sensor's characteristics being learned
- **Area** — spread across wards, deliberately including areas that report infrequently

The last point is a fairness requirement, not a convenience. Complaint volume reflects reporting propensity as much as underlying need, so a dataset drawn only from well-connected areas encodes that bias into the evaluation.

### 5.4 Collection method

**Collect outside the application.** The SaloneFix media pipeline strips image metadata on ingestion to protect reporter location privacy. Images routed through the app therefore lose their capture time and coordinates. Capture with the phone camera directly and transfer the originals to the controlled store described in §7.

For each image, record the fields in Table 5.2 at the time of capture. An image without a complete log row is excluded.

**Table 5.2 Collection log fields**

| Field | Description |
|---|---|
| `image_id` | Sequential identifier, e.g. `FT-ROAD-0001` |
| `category_intended` | The collector's view of the category. **Not** a label — labels come from §6 |
| `ward` / `area` | Broad area name. Not a precise address |
| `captured_at` | Date and time |
| `weather` | Dry, light rain, heavy rain, after rain |
| `device` | Phone make and model |
| `collector` | Initials |
| `people_present` | Yes/no — drives the redaction check |
| `consent_obtained` | Yes / not applicable, with reference to the consent record |
| `redaction_applied` | None, faces, plates, other — with what |
| `notes` | Anything affecting interpretation |

### 5.5 What not to collect

- Images in which a person is the subject rather than incidental
- Images of private property interiors, or taken from within private premises
- Images where collection would require entering a restricted or hazardous area
- Images of an active emergency, accident or crime scene
- Any image a person present asks not to be taken

Collection is not reporting. An observed hazard should be reported through the ordinary channel if it warrants it; collecting an image does not discharge that.

## 6. Labelling and ground truth

### 6.1 Label schema

Each image, and each evaluation case, carries the labels below. This follows the project's evaluation protocol §3.

**Table 6.1 Label schema**

| Label | Values |
|---|---|
| `category` | `ROAD_POTHOLE`, `DRAINAGE_FLOODING`, `WASTE_MANAGEMENT`, `PUBLIC_FACILITIES`, `NONE`, `INDETERMINATE` |
| `location_usability` | Sufficient to locate / insufficient / not applicable |
| `duplicate_status` | Distinct / duplicate of `<image_id>` / uncertain |
| `evidence_sufficiency` | Sufficient / insufficient / indeterminate |
| `routing_suitability` | Named institution / shared or unclear / not applicable |
| `resolution_evidence_validity` | Demonstrates completion / does not demonstrate completion / indeterminate — *resolution images only* |

`INDETERMINATE` and `uncertain` are first-class values, not failures. An image that genuinely cannot be classified from what it shows is evidence about the task's difficulty and must be recorded rather than forced into a class.

### 6.2 Procedure

1. **Two independent reviewers** label every item without conferring and without seeing each other's labels.
2. **Disagreements are recorded**, not quietly resolved. The disagreement rate per label field is itself a reported result.
3. **Adjudication** is performed by a third reviewer, or in a documented adjudication meeting. The adjudicated label becomes ground truth; the original two labels are retained.
4. **Inter-rater agreement** is computed per label field and reported, with Cohen's kappa where the field is categorical.
5. **Labelling precedes any model run.** Labels are frozen before a model sees the test set, and are never revised in response to a model's output.

Point 5 is the integrity condition of the whole evaluation. Revising a label because the model disagreed converts measurement into fitting.

### 6.3 Reviewer independence

The two reviewers should not both be the person who collected the image, where the team's size allows. Where it does not, the collector labels first and the second reviewer labels without access to the collection log's `category_intended` field.

## 7. Storage, privacy and retention

### 7.1 Storage layout

Local imagery is held in a controlled folder outside the application's media directory and outside version control:

| Location | Contents |
|---|---|
| `research/data/raw/` | Originals as captured, with metadata intact. **Never leaves the machine** |
| `research/data/redacted/` | Working copies with faces, plates and identifying detail obscured |
| `research/data/labels/` | Label sheets, adjudication records, collection log |

All three are excluded from Git. No image is committed to the repository at any point.

### 7.2 Redaction

Redaction is applied to the working copy before the image is used for anything, including viewing on a shared screen. Faces, number plates, house numbers, visible identity documents and shopfront names identifying an individual trader are obscured with an opaque fill.

A redaction that can be reversed is not a redaction: obscure the pixels, do not blur lightly or crop-and-restore.

### 7.3 Consent

Imagery of public infrastructure in a public place does not require individual consent. Where a person is identifiable and incidental, redaction suffices. Where a person is identifiable and not incidental, the image is excluded unless written consent is held, and the consent record is stored separately from the imagery.

This project's own development database has previously accumulated a photograph of an identifiable person, which required redaction before the written report could include a screenshot. That is the failure mode this section exists to prevent.

### 7.4 Retention

Raw originals are retained only until the evaluation is complete and the dissertation is accepted, then deleted. The deletion date is recorded. Redacted working copies and label sheets are retained with the project record. No retention period is open-ended.

### 7.5 Platform rules

**Table 7.1 What may and may not go to each platform**

| Platform | Permitted | Prohibited |
|---|---|---|
| **Hugging Face** | Downloading open datasets and pre-trained models; running models locally | Uploading any locally collected image; uploading any system case data; creating a public dataset from local imagery |
| **Kaggle** | Free GPU compute on open datasets; downloading datasets **after** verifying the licence on the primary source | Uploading any locally collected image; treating a Kaggle mirror's licence as authoritative |
| **Any hosted inference API** | Nothing, while the processing has no privacy approval | Sending any citizen-submitted image or description to a third-party endpoint |

The last row follows from precondition 4 in §2. Until privacy approval exists, models run locally against local files only.

## 8. Dataset splitting

**Table 8.1 Split allocation**

| Split | Source | Purpose |
|---|---|---|
| Development | Open datasets only | Prompt design, threshold selection, fine-tuning if undertaken |
| Validation | Open datasets only | Model selection |
| **Test** | **Locally collected Freetown imagery only** | **All reported performance** |

Two leakage rules apply:

1. **No image crosses splits**, in any form, including crops and resized copies.
2. **Images of the same physical incident stay in one split.** Two photographs of one pothole are not independent observations; separating them inflates apparent performance.

If local imagery is also used for fine-tuning, it is split by *location* rather than by image, and the test locations are held out entirely and never inspected during development.

## 9. The human-only baseline

The baseline is measured from the running prototype with every automated component disabled, using the metrics export already implemented and tested.

**Table 9.1 Baseline measures**

| Measure | Source |
|---|---|
| Report completion rate | System |
| Median review time | System |
| Reviewer agreement | System, where reports are independently double-reviewed |
| Duplicate identification rate | System |
| Clarification rate | System |
| Resolution-evidence agreement | System |
| Dispute rate | System |
| Audit completeness | System |
| Moderator workload per case | System |
| **Correct category rate** | **Human labelling required — declared unavailable until collected** |
| **Correct routing rate** | **Human labelling required — declared unavailable until collected** |
| **Usability score** | **Survey instrument required — System Usability Scale** |

The three measures in bold cannot be derived from system data. The export declares them unavailable rather than estimating them, and this protocol forbids filling them in from any system-derived proxy.

**Freezing.** When the baseline sessions are complete, the metrics export is run over the measurement window, the output is committed to the project record with its label and date, and the window is closed. The frozen file is never regenerated for a different window and presented as the same baseline.

## 10. Reporting rules

1. **Disaggregate.** Performance is reported per category and by data-quality condition. A single headline accuracy figure conceals exactly the variation that matters, and is not an acceptable summary.
2. **Report coverage alongside accuracy.** A model that abstains on hard cases and scores well on the rest has not solved the task. Report the abstention and review-referral rate with every accuracy figure.
3. **Report denominators.** Every rate is accompanied by its numerator and denominator. Small samples are described without inferential claims.
4. **Separate real, controlled and synthetic cases** in every results table.
5. **Report the disagreement rate** between the two reviewers, not only the adjudicated ground truth.
6. **Record the configuration.** Every reported run names the model identifier, the prompt or weights version, the threshold settings and the date. A result that cannot be reproduced from its recorded configuration is not reported.
7. **Claim only what was measured.** The interpretation rule in the project's evaluation protocol applies: the system is not claimed to determine truth. Findings are stated as improvements in precision, traceability, consistency or operational usefulness within the tested conditions.
8. **Report an absolute match score, never only a relative ranking.** A confidence computed across the four categories is constrained to sum to one, so it always nominates a winner and cannot express *none of these*. In an offline trial a zero-shot model returned 0.913 for `ROAD_POTHOLE` on an image depicting nothing recognisable, while its independent absolute match score for the same pair was 0.001. Every confidence reported as a result, and every confidence surfaced to a moderator, carries an absolute match score alongside the ranking. `requires_human_review` is set whenever the absolute score is low, however decisive the ranking appears. A model whose output cannot express *no category applies* is not fit for this task.

## 11. Execution checklist

| | Step | Done |
|---|---|---|
| 1 | Record the `PUBLIC_FACILITIES` decision from §4 | ☐ |
| 2 | Obtain privacy approval for the intended processing | ☐ |
| 3 | Define the value hypothesis for the first capability | ☐ |
| 4 | Recruit participants and run the baseline sessions | ☐ |
| 5 | Run the metrics export, commit it, freeze the window | ☐ |
| 6 | Collect local imagery to the §5.2 targets with full log rows | ☐ |
| 7 | Redact working copies and verify no raw original leaves the machine | ☐ |
| 8 | Label with two independent reviewers; adjudicate; compute agreement | ☐ |
| 9 | Freeze labels before any model run | ☐ |
| 10 | Download open datasets from primary sources; record licences and dates | ☐ |
| 11 | Develop against open data only; evaluate against local test set only | ☐ |
| 12 | Report per §10 | ☐ |

Steps 1 to 5 complete the sequencing gate. Steps 6 to 9 produce the ground truth. Steps 10 to 12 are the model work.

---

## Appendix: label sheet template

One row per item, one sheet per reviewer. Reviewers do not share sheets before adjudication.

| `image_id` | `category` | `location_usability` | `duplicate_status` | `evidence_sufficiency` | `routing_suitability` | `resolution_evidence_validity` | Reviewer | Date | Notes |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

## Appendix: adjudication record template

| `image_id` | Reviewer 1 | Reviewer 2 | Field in dispute | Adjudicated value | Adjudicator | Rationale | Date |
|---|---|---|---|---|---|---|---|
| | | | | | | | |
