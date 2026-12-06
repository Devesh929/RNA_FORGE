# RNAForge Studio — deploy on Streamlit Community Cloud

## 1. Add this package to your GitHub repository

Extract the ZIP directly into the **root** of your existing `RNA_FORGE` repository. Merge folders, and accept replacements for `README.md` and `requirements.txt`. Do not put the files inside an extra `RNAForge_Studio/` folder. The package includes the original V4 engine modules, application layer, actual Colab output and scientific input archive, so no older zip is required at runtime.

Expected layout:

```
RNA_FORGE/
├── app.py
├── requirements.txt
├── packages.txt
├── .streamlit/config.toml
├── studio/                  # UI style, dataset access, worker and replay
├── studio_data/
│   ├── reference.zip        # actual reproduced V4 output (~59 MB)
│   └── scientific_inputs.zip
├── unified.py
├── native_pilot.py
├── scoped.py
├── extra.py
├── biology.py
├── audit.py
├── README.md
└── docs/
```

GitHub's browser upload has a lower per-file limit than Git. The reference archive is below GitHub's 100 MiB regular Git file limit but above the browser uploader limit. Use Git from a terminal. From your existing clone:

```bash
git add app.py requirements.txt packages.txt .streamlit studio studio_data \
  unified.py native_pilot.py scoped.py extra.py biology.py audit.py prepare_cache.py \
  README.md STUDIO_SETUP.md PROTOCOLS.md LICENSE_STATUS.md docs configs tests/test_studio.py
git status
git commit -m "Add RNAForge Studio scientific research workspace"
git push origin main
```

Review `git status` first. If you also have the earlier repository package, its `.gitignore` excluded `local_artifacts/`, some notebook/asset files, and demo images; the new `studio_data/` directory is **not** ignored. Do not force-add secrets. If you had an old package checksum manifest, it describes the pre-Studio release and is no longer an integrity manifest for the merged working tree.

**Rights:** keep the repository/Cloud app private or restrict distribution until the team clears source data/figure redistribution and chooses a code license. This package preserves the existing scientific attribution and limitations. No new license is asserted.

## 2. Deploy

1. Visit https://share.streamlit.io/ and connect your GitHub account.
2. Create an app from the `RNA_FORGE` repository, branch `main`, main file path `app.py`.
3. In Advanced settings choose **Python 3.12** (or another supported Python 3.11–3.12 runtime). No secrets or API keys are required.
4. Deploy. Streamlit reads `requirements.txt` and Debian `packages.txt`; the latter includes Mesa/GL libraries for offscreen VTK and DejaVu fonts. The atlas works by reading the stored zip and does not need VTK to render its thumbnails.
5. Check Atlas, Inspect and Compare first; then run a small **tRNA cloverleaf** generation (default settings). Download its benchmark and inspect the new dataset. For a matched generation test, select **Branched secondary RNA**, Both representations and no extra resolutions.

Streamlit Cloud is a shared resource. The app intentionally uses a one-job lock, a max exported budget of 120 candidates, a ten-minute timeout, one-thread numerical settings, and bounded source sample counts. 3D generation needs a functional VTK offscreen backend; if it fails, read the generation log and use the saved reference 3D images for the demonstration. CPU, memory, fonts and graphics backends can affect results. The original full 600-candidate run is best executed in Colab or a local workstation. Native stages may generate more candidate figures internally than the final exported cap and may underfill fixed-source requests.

## Local execution

Use Python 3.12 in a virtual environment with the OS libraries in `packages.txt` available:

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

## Troubleshooting

- **Reference archive missing:** check `git ls-files studio_data/reference.zip`; add and push that archive, plus `studio_data/scientific_inputs.zip`.
- **Missing Python module:** check Cloud build logs and the root `requirements.txt`; verify Python version and dependencies.
- **VTK graphics error:** reference browsing works without live VTK generation. Check Mesa/GL package installation and graphics backend, or use a 2D protocol/Colab.
- **No accepted candidates:** review the rejection report. The factory does not substitute fake images or fake certificates.
- **Live replay mismatch:** fixed legends can depend on the font/runtime. The inspector clearly distinguishes stored record integrity from a fresh replay result.
- **Model results:** upload short-answer `task_id,prediction` CSVs. Select the matching sample and split, or deliberately score submitted IDs only. The tool/no-tool aggregate percentages displayed by default are approximate team-reported observations.

Reference data and generated ZIPs include answers and source/verification data. Only send the separate answer-free prompt pack to evaluated models. New jobs are stored in session-local temporary folders; download results before cloud restart. This is a research demo, not a multi-tenant production service. Clear/restart the app periodically during extended use.
