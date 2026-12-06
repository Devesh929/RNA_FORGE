> **Studio update:** The user’s V4 Colab execution reproduced all 443 accepted image hashes and matching task/certificate/experiment records. The Streamlit app is implemented; deployment verification is pending. Reported approximate pilot results: Claude 84% / 99%, GPT 87% / 93%, Gemini 86% / 99% (without / with Python tools). These are team observations, not audited full-benchmark scores. Older statements below describe the earlier release stage.

# Judges' guide — RNAForge V4

## 30-second pitch
Multimodal models must do more than read charts: they need to interpret scientific diagrams, identify molecular relationships and apply biological constraints. RNAForge is a reusable visual task factory that draws RNA structures from scientific data, generates executable questions, and verifies answers against evidence independently decoded from the final PNG. Its matched direct and structured figures help investigate whether a failure relates to visual extraction or downstream reasoning.

## What makes our approach different
1. Scientific data-driven rendering: molecular pair graphs, alignments, predicted probabilities, actual measurement bands and deposited coordinates, not uncontrolled AI images.
2. Two computational answer paths: reference source calculation versus visible-pixel evidence calculation. Reject unsupported scopes and ambiguous answers instead of padding the dataset.
3. Representation experiments: equivalent evidence on the molecule itself versus explicitly structured scientific information, with resolution controls. The same question can be evaluated across matched conditions.

## 90-second technical demonstration
- Open the actual output `gallery.html`. Show a cloverleaf, a large RNA annotation, a probability dot plot, a crossing-arc diagram and a molecular projection. Explain what their legends mean.
- Select one direct figure and its structured twin (RF16/RF17 in the curated demo); ask the same question in both. Do not show the answer to the model. Explain why the structured condition is a deliberate diagnostic comparison, not the main visual task.
- Show a task certificate: reference answer, pixel answer, decoded evidence and hash. Explain scope-specific verification and why dense background is not automatically certified.
- Show `tests.json` and the selected-stroke removal checks. Explain that rejection is an expected outcome when a decoder cannot certify an image.
- Change `target_images` or `representations` in the config and demonstrate the smoke profile. Show how results export as PNGs, answer-free prompts and audit records.

## Numbers we can defend (local V4)
600 candidates; 443 accepted; 157 rejected; 4,509 QA records; 132 distinct question texts; 45 operation labels; 15 implementation classes (14 if cloverleaf protocols grouped); 961/961 selected corruption checks; 825 multi-representation groups; 901 total matched groups. 102 native and 107 direct scoped accepted images plus 234 structured scoped images. Full dataset validation is question/protocol-specific. The current model experiment results are pending.

## Closing
The novelty is not claiming to invent RNA diagrams. It is turning scientifically structured data into repeatable, auditable multimodal reasoning experiments. State the boundaries: finite cache, scoped visual evidence, small some-family coverage, provisional splits, expert and licensing reviews outstanding. Do not assert that the factory outperforms other entrants without comparative evidence or that every accepted answer has been independently human-reviewed.
