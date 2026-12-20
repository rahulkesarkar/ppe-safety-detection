# Dataset provenance, qualification and reuse limitations

## Internal development data

The historical M70 training record describes a four-class internal construction-PPE corpus of **998 images and 4,772 selected boxes**, split into **799 training and 199 validation images**. The validation partition was used during model selection. It is not an independent test set.

A later canonical manifest describes 1,000 images (801 train / 199 validation). All 199 historical validation image hashes match the canonical validation cohort and the 799 historical training hashes are included in canonical train; the canonical manifest also contains two additional training-only records with zero selected four-class boxes. These are distinct manifest versions and must not be conflated.

The historical runtime-manifest review found unresolved `source_group_id` provenance for **995 of 998 images**; only three images were assigned to `recording_group_001`. Worksite, camera, collection-session and source-video mappings are not established for the remaining images.

## 20 December 2026 qualification decision

The R18 qualification decision is **NOT GRANTED** for independent test-set status.

The available evidence completed an AI-assisted screen of 410 nearest-candidate pairs across 82 external images and a crop/panel-based expanded retrieval pass over 27,552 external-to-internal crops and 18,224 recovered train-to-validation crops. This was not a full scan of 82 × 998 original images or 799 × 199 original train/validation images. The original-image scan was not run because the original image files and runtime manifest were absent from the qualification package.

The 82-image external visual scope review categorized 35 images as construction/worksite scenes. Other images included non-target, medical/mask, sports, industrial, indoor and mixed contexts. Several likely same-source video sequence groups were flagged; image-level similarity alone does not establish worksite or session independence.

See [the complete qualification status summary](QUALIFICATION-STATUS-2026-12-20.md) and the [source-level licence and attribution register](DATASET-SOURCE-LICENSE-REGISTER.csv).

## Upstream attribution and permissions

The source register records the following unresolved or partial rights conditions:

- The aggregate Construction Site Safety dataset declares CC BY 4.0, but the available materials do not map each derived image to a specific upstream source or prove that the uploader could sublicense every upstream component.
- Several Roboflow projects display CC BY 4.0, but nested lineage and per-image attribution are incomplete.
- The People and Ladders derivative lists Atype and Ladder as upstream sources; all attribution layers need to be preserved.
- The MIT Indoor Scene Recognition derivative displays MIT metadata, while its source description says images are for research purposes only. This conflict is unresolved.
- Two YouTube videos are named as source material, but the available register does not record a specific licence or rights-holder permission for frame extraction and reuse.

Accordingly, external redistribution and commercial-use clearance are **NOT CLEARED**. A licence label on an aggregate or derivative listing is not, by itself, proof of rights over each underlying image or video frame.

## Public-release treatment

- No training images, labels, raw dataset, validation images, external test images, source video frames or dataset archives are included.
- The checkpoint binary is not committed; the repository records its expected size/hash and the acquisition script verifies the downloaded file before use.
- No claim is made that the 199-image validation split is independent.
- No claim is made that the 82-image external set is a qualified final test set.
- No claim is made that all upstream image/video rights or per-image attribution are cleared.

Before redistribution of any source images, labels, derived dataset, checkpoint or model weights—or commercial/operational use—the applicable source-owner permissions, attribution chain and model-license obligations must be reviewed. This note is a factual project disclosure, not legal advice.
