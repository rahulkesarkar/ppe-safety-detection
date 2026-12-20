# Dataset qualification status — 20 December 2026

<badge>Decision: NOT GRANTED</badge>

## Final decision

**Independent test-set status: NOT GRANTED.** The completed evidence supports an AI-assisted nearest-candidate screen and a limited crop/panel-based retrieval extension. It does not establish complete original-image screening, split independence, full worksite/session provenance, or redistribution clearance.

## What was completed

- The R5 audit screened **410 candidate pairs across 82 external images**. These were the five nearest pHash candidates per external image, not the exhaustive 82 × 998 cross-dataset comparison.
- The panels contained **336 unique internal counterparts**: 268 from train and 68 from validation. The 410 candidate-pair rows comprised 330 train and 80 validation records.
- The model classified 286 candidate pairs as visually distinct and 124 as uncertain. A multimodal assistant review individually dispositioned the 124 uncertain panels. The remaining 286 received contact-sheet screening and selected detailed checks, not 286 individual native-resolution expert adjudications.
- A broader retrieval pass compared **27,552 external-to-internal recovered crops** and **18,224 recovered train-to-validation crops**. It found zero exact duplicate groups among those recovered crops. These crop-derived results are retrieval diagnostics, not proof that the original datasets are independent.
- The external 82-image visual scope review classified 35 as construction/worksite scenes; the remainder included out-of-domain, medical/mask, sports, industrial, indoor and other contexts.

## Why the test set was not qualified

The original-image scan was **not run**. The qualification package did not contain the 998 original internal images, 82 original external test images as separate files, or the 998-row runtime manifest. The prepared CPU notebook was statically checked and synthetically exercised, but it was not executed against the real Kaggle-mounted datasets.

The intended exhaustive comparisons—81,836 external-by-internal image comparisons and 159,001 internal train-by-validation comparisons—therefore remain unperformed. The crop/panel-derived comparisons cannot replace those original-image checks.

The evidence also identified likely same-source video-sequence groups among external samples, including EXT026/EXT027, EXT031/EXT032 and EXT018/EXT019. These are correlation leads requiring source IDs and frame timestamps, not proof of exact duplicates.

## Provenance and reuse rights

- The internal 998-image historical manifest has unresolved `source_group_id` values for **995 images**. Only three images are tied to `recording_group_001`.
- The aggregate Construction Site Safety dataset declares CC BY 4.0, and several Roboflow derivatives display CC BY 4.0. The available source materials do not map each image to its upstream source or prove that every upstream contributor could sublicense every image.
- The MIT Indoor Scene Recognition derivative is marked MIT in a listing, while its source description says the images are for research purposes only. That ambiguity is unresolved.
- Two YouTube videos are named as dataset sources, but the supplied records do not include a specific content licence or rights-holder permission for frame extraction and reuse.
- External redistribution and commercial-use clearance are **NOT CLEARED**.

The public source release therefore excludes dataset images, labels, external evaluation images, original video frames and dataset archives. This is a project disclosure, not legal advice.

## What can be claimed

The project can claim completion of the 410-pair AI-assisted shortlist screen and the limited crop-based retrieval extension, with the limitations above. It cannot claim an exhaustive original-image duplicate scan, independent test-set qualification, independent field accuracy, complete source-level attribution, or full dataset redistribution clearance.

See [the historical CUDA training record](HISTORICAL-TRAINING-RECORD.md), [the evaluation summary](EVALUATION-SUMMARY.md), and [the dataset provenance record](DATASET-PROVENANCE.md).
