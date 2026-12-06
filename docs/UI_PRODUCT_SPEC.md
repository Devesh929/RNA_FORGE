> **Studio update:** The user’s V4 Colab execution reproduced all 443 accepted image hashes and matching task/certificate/experiment records. The Streamlit app is implemented; deployment verification is pending. Reported approximate pilot results: Claude 84% / 99%, GPT 87% / 93%, Gemini 86% / 99% (without / with Python tools). These are team observations, not audited full-benchmark scores. Older statements below describe the earlier release stage.

# RNAForge Studio — proposed UI product specification

Status: design and implementation specification; UI not implemented or deployed in this update.

## Product design
A scientific atlas and interactive workbench, not a metrics-first admin dashboard. White/ivory figure canvas, editorial typography, deep ink and restrained teal accents. Scientific palette belongs to actual RNA images and legends. Use real generated artwork, large figure viewing area, numbered references and quiet controls; no ornamental gradients, fake DNA graphics or gratuitous cards. Responsive, accessible contrast, keyboard navigation and full-resolution pan/zoom. Preserve original PNG pixels; thumbnails never become scored inputs.

## Primary flows
- Atlas: grouped by biological/visual family, actual thumbnails, filter by representation, resolution, operation and source; rejected candidates accessible via an explicit audit filter.
- Studio: visual family picker, editable generation profile, supported presets, representation/resolution toggles, seed, candidate budget; advanced controls reveal cached source limits, not arbitrary promises. Run a small real preview first, then explicit batch generation. Queue status and failure reasons visible. Do not promise every target will be accepted.
- Task Inspector: a dominant original image, selectable question, hidden answer by default, reveal verified reference and pixel-derived answers, evidence, protocol and source. Optional evidence highlighting only when mapped coordinates exist; no invented overlays.
- Compare Lab: synchronized pan/zoom for matched direct/structured and resolution variants, same question with answers initially hidden; separate condition selection for evaluation. Display missing or rejected variants accurately.
- Evaluation Lab: answer-free prompt export, upload prediction CSV, grade with locked normalization, show observed accuracy, n, missing/errors, per-family/operator breakdown, paired outcomes and raw failures. Unverified and pending results visibly distinguished. No provider calls or credentials until an explicit optional integration is configured.
- Methods: readable scientific glossary, formulas, source attribution, verification boundaries, generation/rejection trace, downloadable certificates and run configuration.

## Stack
React + TypeScript + Vite custom frontend; CSS design tokens and accessible UI primitives. FastAPI serves the compiled frontend and JSON APIs from the same origin. Existing Python modules remain unchanged; generation via isolated subprocess `python unified.py --input <approved-cache> --out <new-job-directory> --config <validated-config>`. For a single-instance demo use a bounded job queue with one worker process, job log/progress/state, cancellation and unique output directories. For larger concurrent deployments use durable external worker queue and storage. Do not execute user-supplied Python or arbitrary paths. Resource limits, explicit job IDs, approved configuration schema, quotas, safe file serving, non-root container, no exposed secrets. No shell interpolation. Inspect rendering logs for offscreen VTK failures. Static HTML alone can browse an exported bundle but cannot execute this Python pipeline.

## Proposed API
GET /api/runs; GET /api/runs/{id}/assets; GET /api/runs/{id}/tasks?image=...; GET /api/runs/{id}/tasks/{task_id}/certificate (research/reveal mode only); GET /api/runs/{id}/matched; POST /api/jobs (validate and enqueue); GET /api/jobs/{id}; GET /api/jobs/{id}/events (SSE or polling); POST /api/jobs/{id}/cancel; GET /api/runs/{id}/export; POST /api/evaluations/import (score against stored reference keys). Server only serves manifest-approved asset paths, not arbitrary filesystem files. Evaluation-mode prompt endpoints exclude answers, evidence and private metadata; public demonstration answer reveal is not secure blind testing. Keep held-out keys outside public hosting if needed.

## Map to existing outputs
assets.json -> atlas metadata; images/ -> original PNGs; tasks.jsonl -> questions and operations; certificates.jsonl -> reference/pixel answers and evidence; matched_experiments.jsonl -> Compare Lab; tests.json/rejections.json -> audit view; summary.json/config.json -> run summary; integrity_audit.json -> reproduction and baseline diagnostics. Use an indexed SQLite catalog or in-memory indexed JSON for the current dataset. Serve thumbnails lazily, preserve full-size originals.

## Deployment recommendation
Local Docker first, then Hugging Face Docker Spaces (README metadata sdk: docker, app_port: 7860). One container serves static compiled React + FastAPI; cache and job outputs stored in approved paths. Space storage may be ephemeral: allow ZIP export, and use a permitted attached storage bucket for durable results. Preload a cleared sample set for instant browsing; use small real preview jobs for the demo and a separate opt-in larger run. Full 600-candidate runs are CPU/storage intensive and must not block the web server. Confirm dependency versions, offscreen VTK and host memory limits. No public release of cached sources or derived images until redistribution clearance. Use private access meanwhile.

References: https://huggingface.co/docs/hub/spaces-sdks-docker ; https://fastapi.tiangolo.com/tutorial/background-tasks/ .

## Acceptance tests before demo
- Browse all accepted assets and rejected candidates; counts exactly match uploaded run.
- Original image hash matches manifest after full-resolution export; no low-resolution thumbnail substitutions.
- Correct answer concealed until reveal; evaluation exports contain no answers.
- Real generation smoke job produces new images, tasks and certificates with configured seed, shows failures honestly, downloads valid ZIP.
- Matched viewer preserves question/answer and filters equal resolution.
- Import model predictions and display only calculated scores, with denominators and status. Missing predictions are not dropped silently.
- Mobile/readability/accessibility checks; no generic stock illustrations; reviewer can inspect evidence and limitations.
