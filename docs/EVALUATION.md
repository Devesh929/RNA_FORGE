> **Studio update:** The user’s V4 Colab execution reproduced all 443 accepted image hashes and matching task/certificate/experiment records. The Streamlit app is implemented; deployment verification is pending. Reported approximate pilot results: Claude 84% / 99%, GPT 87% / 93%, Gemini 86% / 99% (without / with Python tools). These are team observations, not audited full-benchmark scores. Older statements below describe the earlier release stage.

# Model evaluation protocol (not yet executed)

## Manual 20-image demonstration
Use the prompt-only ZIP and separate answer key. Submit the original PNG and exact question to each model in a fresh context. Use a shared instruction: “Answer the question using the supplied image and its legend. Return only the requested answer. If the image does not contain enough readable evidence, reply INSUFFICIENT.” Do not reveal answers or feedback until the entire run is complete. The curated demo mixes splits, has correlated examples and is not the held-out research score. Preserve original image bytes; note any provider-side resizing or inability to accept large images. A simple scorer is supplied in `tools/score_demo.py`.

## Full evaluation
1. Record provider/model exact identifier, date, API or UI, image preprocessing, prompt, sampling settings, token limits, retries, costs where available, and response/error. Select prompts on development only. Keep holdout untouched until configuration is frozen.
2. Use the full dataset's `prompts.jsonl` for answer-free inference; score with `tasks.jsonl`. The current holdout has 1,138 QA records across provisional source groups. Do not tune from the demo or published answer key and then call it held-out generalization.
3. Grade strict normalized categorical/count/fraction/pair answers against reference. Preserve raw outputs and a separate parsing-error category. Treat refusals, unsupported files and missing responses as reported coverage/errors rather than silently dropping them. If using a secondary relaxed grader, predefine its rules and report separately.
4. Report overall micro-accuracy and macro family accuracy, per-operation counts, per-source results, and error rates. Audit strong shortcut strata before final evaluation: use a balanced subset or label them and report separately. Report denominators and screening rules.

## Experiments
| Study | Input contrast | Metric | Scope |
|---|---|---|---|
| Scientific visual reasoning | Direct image + question | Accuracy per family | Joint perception and reasoning |
| Representation | Direct vs structured, same question/evidence/resolution | Paired accuracy difference and consistency | 825 groups with multiple representations before filtering for equal resolution |
| Resolution | Same representation and question at high/800/400 px | Accuracy change on complete pairs | Both variants must pass; report selection/acceptance separately |
| Shortcut | Question only vs question + image | Paired difference; accuracy | Simple lookup baseline measured; actual VLM baseline pending |
| Scientific complexity | Individual operation vs composition/compare | Per-operation accuracy | No validated difficulty ladder claim |
| Evidence challenge | Intact vs selected corruption | Decoder rejection; model response only with separately established target | Corrupted inputs are not automatically a scored abstention benchmark |

For matched cases, score per-question correctness indicators d_i and s_i. Report mean(s_i−d_i), counts both correct, direct only, structured only, neither, and consistency. Match on group, operation, answer and resolution; filter using `matched_experiments.jsonl` task IDs. Avoid treating variants as independent samples; cluster uncertainty by underlying source group/world (e.g., group bootstrap), and report small sample caveats. A larger paired difference suggests representation sensitivity; does not prove a specific hidden reasoning mechanism.

## Current non-model baseline
The release integrity audit trains an exact-question-wording majority lookup on development tasks, falling back to the overall majority development answer for unseen wording. It scores 315/1,138=27.68% on the provisional holdout. This is a simple statistical baseline, not language-model performance, and does not eliminate all shortcuts. The holdout is group-separated by the current grouping function but not comprehensively sequence/structure-homology audited.

## Results table — to fill only after running
| Model/version | Test subset | N | Correct | Accuracy | Failed requests | Notes |
|---|---|---:|---:|---:|---:|---|
| Pending | Curated demo | 20 | — | — | — | No results yet |
| Pending | Provisional holdout | 1138 | — | — | — | No results yet |

No provider API calls or fabricated performance values are included.

See [model results register](MODEL_RESULTS.md) for team-reported approximate observations (not independently scored), missing provider runs, and family-specific diagnostic hypotheses.
