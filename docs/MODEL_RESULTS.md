> **Studio update:** The user’s V4 Colab execution reproduced all 443 accepted image hashes and matching task/certificate/experiment records. The Streamlit app is implemented; deployment verification is pending. Reported approximate pilot results: Claude 84% / 99%, GPT 87% / 93%, Gemini 86% / 99% (without / with Python tools). These are team observations, not audited full-benchmark scores. Older statements below describe the earlier release stage.

# Model evaluation register and diagnostic hypotheses

Status: the team reported approximate results for Claude, GPT and Gemini in tool-disabled and Python-enabled conditions. No individual model predictions were supplied with the Colab archive. Exact model IDs, task subsets, denominators and settings remain undocumented. Do not present these as independently verified full-benchmark results.

| Model | Without Python | With Python | Difference | Evidence status |
|---|---:|---:|---:|---|
| Claude | ~84% | ~99% | +15 pp | Team-reported pilot |
| GPT | ~87% | ~93% | +6 pp | Team-reported pilot |
| Gemini | ~86% | ~99% | +13 pp | Team-reported pilot |
| Unweighted model average | ~85.67% | ~97% | +11.33 pp | Arithmetic on reported values |

These differences can be interpreted as matched tool effects only after confirming identical task cohorts and scoring. If the sample was one 20-task demo, accuracy can change only in 5-point increments; record raw counts. The Streamlit evaluation workspace calculates real class/operation results from uploaded `task_id,prediction` CSVs. No numerical class-wise scores are imputed.

## Class-wise diagnostic hypotheses (not observed model errors)

| Technical class | All QA | Holdout QA | Possible failure | Diagnostic |
|---|---:|---:|---|---|
| conservation | 11 | 11 | Confuse low identity, high identity and missing coverage; count endpoints instead of pairs. | Require legend interpretation and relevant endpoint colors. |
| variable | 11 | 11 | Confuse variable sites with base identities; double-count endpoints. | Check legend meaning and scoped endpoint evidence. |
| shape | 43 | 43 | Confuse reactivity bins and missing data; infer unshown physical stability. | Check measurement category, distinguish observed reactivity from predicted structure. |
| cloverleaf | 177 | 0 | Miscount endpoint annotations or confuse pair count with nucleotide count. Some answer strata are constant. | Separate annotation count and pair count; screen constant-answer strata. |
| dotplot | 34 | 0 | Read wrong triangle, confuse square side with area, row/column indexing. | Check decoded pair locations and probability order; log threshold uncertainty. |
| crossing_arcs | 6 | 3 | Count geometric intersections instead of interleaved endpoint pairs; duplicate counting. | Transcribe arc endpoints and evaluate crossing predicate independently. |
| comparative_arcs | 125 | 0 | Alignment row/column mismatch; confuse compatible substitution and conservation. | Check specified columns and class counts against visible legend. |
| 3d_projection | 93 | 24 | Confuse projected vs physical 3D distance, marker identities or image axes. | Recover marker centers and compare image-plane distances; no hidden depth claims. |
| multichain_contacts | 6 | 6 | Confuse chain boundary or intra/interchain contacts. | Recover chain membership and arc endpoints. |
| interaction_arcs | 12 | 3 | Confuse displayed FR3D classes or unique residues with contact count. | Check legend, endpoints and unique-residue set. |
| alternative_folds | 20 | 0 | Mismatch sequence indices between panels; confuse shared pairs with symmetric difference. | Transcribe pair sets separately and check intersection/difference. |
| topology_arcs | 192 | 40 | Misclassify nested loops, bulges or junctions; confuse uninterrupted and interrupted stems. | Transcribe graph and compare topology properties against reference. |
| scoped_large_rRNA | 253 | 253 | Small marks lost in resize; wrong stem, missed links or background clutter. | Compare full-resolution matched direct and structured images; log delivered image size. |
| scoped_secondary_structure | 2522 | 744 | Track the correct colored stem, pairing strokes and base identities; fraction denominator and mutation rules. | Compare direct vs structured at equal resolution; require evidence transcription on diagnostic reruns. |
| scoped_cloverleaf | 1004 | 0 | Confuse adjacent arms or highlight scope; count or compare base-pair classes. | Check arm identity and extracted pair classes; matched representation comparison. |

## Matched comparisons available

| Split | Equal-resolution direct/structured question pairs |
|---|---:|
| Development | 835 |
| Holdout | 241 |

Counts are group-resolution comparisons, not independent biological samples. Some groups contribute multiple resolutions. The holdout omits entire families (e.g. cloverleaf, dotplots, alternatives, comparative arcs), so use a labeled stratified demo across all 15 labels for coverage; do not present that as held-out accuracy.

## Protocol

1. Freeze identical answer-free PNG/question inputs, exact model IDs, date, thinking level, token limits, image preprocessing and scoring rules. Run fresh context for each task.
2. No-tool: no code execution or retrieval. Tool-enabled: Python may inspect only the provided image and compute from extracted pixels; no source graph, answer key, decoder imports, internet or previous answers. Record actual tool calls and whether the image was available to Python.
3. Optionally run structured and direct matched conditions; never send both in the same context. Report equal-resolution paired differences; do not infer a specific internal mechanism solely from accuracy.
4. Record raw responses, normalized final answers, correctness, missing/error counts, family, operation and source group. Score all attempted tasks, and report coverage separately. For failure attribution, use evidence-transcription diagnostic reruns and independent human review.
5. Classify errors as localization/legend, perception/count, topology, biological-rule application, computation, formatting or unresolved; assign only with supporting evidence. Tool failures are a separate tag.
6. Report exact denominators, macro family accuracy and group-clustered uncertainty for sufficiently large sets. Keep tiny family counts visible. Avoid ranking providers from the unverified team percentages.

The measured non-model baseline remains 315/1138 (27.68%) on the provisional holdout. It is not a GPT/Claude/Gemini score.
