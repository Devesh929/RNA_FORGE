# RNAForge V4
### A scientific visual task factory for evaluating molecular reasoning in multimodal AI

**Innodata AI Hackathon · Track 2 — Visual Task Factory · Release candidate**

RNAForge generates scientific RNA figures from structured biological data, constructs executable question–answer tasks, and accepts only tasks whose reference answer agrees with a separate calculation from visible evidence recovered from the delivered PNG. The benchmark deliberately contrasts direct scientific visualizations with explicitly structured presentations of the same evidence.

![Representative actual V4 output gallery](assets/actual_gallery.jpg)

> **Measured local production run:** 600 candidate images · 443 accepted · 4,509 verified QA records · 961/961 selected corruption checks · 825 matched representation-question groups. Colab reproduction and multimodal model evaluation are pending. These are engineering verification results, not model accuracy or human scientific review.

## Why RNA?

RNA diagrams contain sequence, molecular pairing, branching topology, predicted probabilities, evolutionary evidence, chemical-probing measurements and projected molecular geometry. Their answers are often mathematically derivable, yet a model must first identify the relevant visual relationships. The goal is to distinguish failures of visual extraction from failures of downstream scientific reasoning.

## How it works

```mermaid
flowchart TD
    D[Cached biological inputs] --> W[Source checks and molecular world]
    W --> R[Scientific renderer]
    W --> Q[Question contract and reference solver]
    R --> P[Saved PNG]
    P --> X[Protocol-specific pixel decoder]
    X --> B[Visual evidence solver]
    Q --> G{Evidence agreement and applicable checks}
    B --> G
    G -->|Pass| A[QA and verification certificate]
    G -->|Fail| J[Rejection log]
    A --> E[Integrity audit and matched experiments]
```

The native scientific branch includes cloverleaf structures, annotated RNA, arc diagrams, probability dot plots, comparative alignments, predicted alternative folds, visible 3D projection geometry and contact diagrams. The scoped branch highlights two scientifically valid stems on a complete molecular drawing or its structured counterpart; it checks the selected pair evidence independently of the rest of the molecule. Insets are optional and disabled by default.

## Reproduce the factory

**Colab:** Open `notebooks/RNAForge_V4_Unified_Colab.ipynb` and Run all. The notebook embeds code and scientific inputs. Use the smoke profile for a small environmental check or the default production profile. A compatible VTK offscreen backend is required for 3D. This notebook has not yet been confirmed in the user's current Colab run.

**Local:** Python environment with the dependencies below; use a fresh output directory.

```bash
python -m pip install -r requirements.txt
python unified.py --input local_artifacts/RNAForge_V4_Inputs_Adapted.zip --out run_smoke --smoke
python audit.py run_smoke smoke_output.zip
python unified.py --input local_artifacts/RNAForge_V4_Inputs_Adapted.zip --out run_production --config configs/production.json
python audit.py run_production production_output.zip
```

The inputs are a finite cached source collection. The factory varies and validates configurations within that collection; the current default run does not fetch fresh external data or recompute every fold. The candidate target is a ceiling, not a promise of accepted images. Font/library/backend differences may change acceptance rates.

## Inspect or evaluate

- Extract `local_artifacts/RNAForge_V4_Validated_Full_Run.zip`; open its `gallery.html` for the actual accepted figures and revealable answers.
- Use `demo/questions.csv` and `demo/images/` for a curated manual 20-image demonstration. Keep `demo/private/` away from evaluated models.
- Use the full export's `prompts.jsonl` with `images/` for model inference; keep `tasks.jsonl` and certificates for scoring. Development: 3,371 QA records; provisional holdout: 1,138.
- Consult [evaluation protocol](docs/EVALUATION.md) before drawing conclusions from matched variants or the small demo.

## Documentation

| Document | Purpose |
|---|---|
| [Technical report](docs/TECHNICAL_REPORT.md) | Problem, design, generation, question mathematics, verification, variation, measured outcomes |
| [Class catalog](docs/CLASS_CATALOG.md) | All 15 implementation labels and actual example QAs |
| [Scientific protocols](PROTOCOLS.md) | Original precise implementation scope |
| [Data and limitations](docs/DATA_AND_LIMITATIONS.md) | Provenance, scientific assumptions, risks and redistribution status |
| [Evaluation design](docs/EVALUATION.md) | Model experiments, scoring, controls and reporting |
| [Judges' guide](docs/JUDGES_GUIDE.md) | Concise pitch and demonstration sequence |
| [Submission checklist](docs/SUBMISSION_CHECKLIST.md) | Remaining delivery requirements |

## Repository map

`unified.py` orchestrates the branches; `scoped.py` implements scoped rendering/decoding and QA; `native_pilot.py` implements standalone annotations, cloverleaf, dot plots and arcs; `extra.py` implements alignment, projection, contact and alternative-fold protocols; `biology.py` expands reference projections and nested topology; `prepare_cache.py` adapts archived PDB/FR3D mappings; `audit.py` validates exported integrity and produces a ZIP. `configs/`, `evidence/`, `notebooks/`, `demo/`, `tools/` and `local_artifacts/` hold configuration, evidence and reproducibility resources.

## Results and limits

Of 443 accepted images, 102 are native-family figures, 107 are direct scoped molecular drawings and 234 are structured scoped drawings. 4,509 records contain 132 distinct question texts and 45 operation labels; they are not 4,509 independent biological problems. Of 901 matched groups, 825 contain more than one representation. The dataset has 15 technical labels; 14 presentation categories if both cloverleaf protocols are grouped. The simple development-trained exact-wording lookup obtains 315/1,138 = 27.68% on the provisional holdout; this is **not** an AI model result. See `evidence/submission_metrics.json` and `evidence/integrity_audit.json`.

The pipeline certifies **question-relevant visible evidence under declared drawing conventions**, not complete image reconstruction, arbitrary biological claims or absence of all shortcuts. Some background structures overlap; selected scope checks prevent affected pairs from entering supported tasks. Noncanonical and multichain contacts are arc diagrams, alternatives are arc comparisons, and 3D tasks concern projected markers, not hidden spatial distances. Human scientific review, source clearance, homology-aware splitting and model results remain pending.

**Distribution status:** This is a local/private submission staging bundle. Review the source and derived-asset rights before publishing the embedded cache, notebook or image data. `.gitignore` excludes major staged data/answer artifacts by default. No code license has been selected; see [license status](LICENSE_STATUS.md).

## Colab reproduction and next product layer
The team Colab archive was compared with the local release: all 443 accepted PNGs are byte-identical, and task/config/experiment records match. See [reproduction audit](evidence/colab_reproduction.json). The [Studio UI specification](docs/UI_PRODUCT_SPEC.md) is a design proposal, not a deployed app. The [model results register](docs/MODEL_RESULTS.md) records unverified team-reported observations separately from hypotheses and pending provider runs.
