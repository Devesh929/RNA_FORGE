# Studio implementation — tested scope

## Reference integrity

The app ships the user's reproduced Colab ZIP, not a fabricated or reduced benchmark. All 443 accepted PNGs match the corresponding local V4 release byte-for-byte. The task, certificate, matched-experiment, configuration and test records are also identical. All 4,509 accepted QA records and their certificate fields were checked in the Studio data-layer test.

## Executed Studio tests

`python -m unittest discover -s tests -p test_studio.py -v`: **5 tests passed**. These cover reference hashes and record agreement, all 1,076 equal-resolution matched-pair contracts, 20 distinct sample figures spanning all 15 technical labels, answer-free prompt ZIP exports, prediction scoring and missing-answer handling, invalid prediction IDs, normalization, and 80 live pixel-replay family/operation combinations across 13 supported technical labels. Multichain and noncanonical interaction certificates can be inspected but interactive decoder replay is not exposed for those two protocols. They remain supported by the original generation worker.

## Actual worker generation

The new `studio/worker.py` adapter invoked the original V4 routines with the included input archive. Each run had a cap of four exported candidate figures; source limits and matched blocks intentionally underfilled that cap.

| Protocol | Actual candidates | Accepted | QA records | Corruption checks | Audit |
|---|---:|---:|---:|---:|---|
| tRNA cloverleaf | 2 | 2 | 18 | 10/10 | Passed |
| Scoped branched secondary RNA (direct + structured) | 2 | 2 | 22 | 4/4 | Passed; 11 matched groups |
| 3D projection | 1 | 1 | 6 | 2/2 | Passed |
| Total | 5 | 5 | 46 | 16/16 | Three ZIP exports |

The three worker modes were run locally. Other selectable modes call the original tested V4 family functions; the new UI adapters have not all been independently re-executed. The complete V4 reference itself includes all 15 technical labels.

## Deployment boundaries

- `app.py` and all new modules compiled successfully.
- This environment has no Streamlit installation and its package index was unreachable; the pip installation attempt failed due to network/DNS restrictions. The actual Streamlit browser runtime and Cloud dependency resolution were **not tested**. The package includes requirements, system libraries and a Python 3.12 deployment recommendation.
- Exact font/VTK compatibility may differ on Community Cloud; the app reports failed jobs and replay mismatches rather than fabricating success. The preloaded reference atlas is not dependent on fresh 3D rendering.
- The UI is a research demo: a per-server generation lock, temporary per-session outputs, a bounded budget and 10-minute timeout. It does not implement persistent multi-user job storage or an external worker queue.
- Model accuracy values are team-reported pilot estimates. Per-class and per-operation scores are calculated only on uploaded predictions.
- Source redistribution clearance and expert scientific review remain pending.
