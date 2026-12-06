> **Studio update:** The user’s V4 Colab execution reproduced all 443 accepted image hashes and matching task/certificate/experiment records. The Streamlit app is implemented; deployment verification is pending. Reported approximate pilot results: Claude 84% / 99%, GPT 87% / 93%, Gemini 86% / 99% (without / with Python tools). These are team observations, not audited full-benchmark scores. Older statements below describe the earlier release stage.

# RNAForge V4 — unified scientific visual task factory

This integration combines the previously tested native-style scientific protocols with direct molecular and structured matched conditions, expands biological inputs from the cached Rfam and PDB/FR3D source collection, and adds whole nested-pair topology questions on standalone arc diagrams. It uses programmatically rendered PNGs, not generative image synthesis. Candidate and accepted counts are distinct; underfilled budgets and failed decoders are reported. The factory is for bounded scientific visual tasks, not universal inference from arbitrary scientific images.

## Run
Open `RNAForge_V4_Unified_Colab.ipynb` and Run all. The notebook embeds code and a scientific source archive, so no earlier run ZIP is required. The default profile targets **up to 600 candidates**, with complete matched blocks; it may finish below the exact target. Select `PROFILE='smoke'` to test the environment first. The notebook checks the VTK offscreen backend before rendering. If unavailable, it stops unless you explicitly allow skipping 3D. No paid model calls.

Command line: extract the source ZIP, install dependencies from `requirements.txt`, then run:

```
python unified.py --input RNAForge_V4_Inputs_Adapted.zip --out run_v4
python audit.py run_v4 RNAForge_V4_Output.zip
```

Use `--smoke`, or `--config path/to/config.json` to override defaults. Set `representations=['direct']` and `lower_resolutions=[]` for full-resolution standalone only. `scopes_per_world`, `world_limit`, `large_members`, `clovers`, `dotplots`, `alignment_variants`, `pdb_limit`, `angles`, `topology_arcs`, `max_questions_per_image`, `include_native`, `include_scoped` control scientific and visual variation. The direct/structured matched scope branch is configurable; the scientific family-specific native branch is not downsampled by default. An `inset` mode is available only if deliberately selected, not the default.

## What the outputs mean
- `images/`: accepted benchmark PNGs only. `rejected_images/`: candidate figures without certification or with failed checks. Neither is padded with duplicates.
- `gallery.html`: actual accepted images, with revealable Q&A.
- `tasks.jsonl`, `prompts.jsonl`, `certificates.jsonl`: generated Q&A, answer-free prompts, task-level evidence and image hashes.
- `matched_experiments.jsonl`: matched questions for variants which independently passed at their delivered resolution. Unverified lower-resolution variants are not automatically called impossible for humans/models.
- `summary.json`, `assets.json`, `tests.json`, `rejections.json`, `integrity_audit.json`, `human_audit.csv`: generation statistics, rejection and mutation reports, integrity/shortcut diagnostics, and a blank human-review sample.
- `worlds.json`, `source_manifest.json`, raw branch reports: provenance and reference graphs. Raw PNG copies in branch folders are omitted from the exported ZIP.

## Scientific scope and limitations
See `PROTOCOLS.md` for scientific conventions. The direct 2D decoder independently recovers colored endpoints and selected pairing strokes, not every printed glyph or every backbone relationship. The matched structured condition explicitly presents the same selected evidence. Source biological variation includes real aligned RNA sequences, projected consensus/reference pair sets, cached ViennaRNA predictions, and deposited coordinate/FR3D data. Additional SSU members inherit layout coordinates via alignment columns, with small insertion curves; these are projected reference-pair subsets, not native R2DT layouts or experimentally solved structures. Their background can still contain dense overlaps; only question-relevant scopes are accepted. The exact polished R2DT templates, complex full planar alternative folds, full Leontis–Westhof glyphs, atomic interactions and hidden 3D distances are not implemented as comprehensively certified categories. 3D uses visible projected marker geometry. Source maps for 15 extra PDB entries are derived from archived FR3D and chain metadata via `prepare_cache.py`; SVG layout pairing checks are separate. The cached input collection is finite: changing counts does not create arbitrary new biological measurements or automatically fetch fresh databases.

A family-specific pixel decoder compares observed evidence against scientific source facts and computes an answer. The scoped branch additionally checks removal of each requested stem's evidence. Corruption tests are bounded by the drawing protocol and do not prove all possible shortcuts absent. Exact answers are checked under stated assumptions and numerical probability uncertainty is handled through visible square rounding intervals. No human expert audit, public redistribution clearance or comprehensive homology analysis is completed. Split grouping is provisional, not independent biological generalization. Scientific provenance and original source policies must be preserved. No language model evaluation is performed.
