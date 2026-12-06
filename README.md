# RNAForge Studio

**A scientifically grounded visual task factory for evaluating multimodal AI.**  
Scientific Visual Task Factory

[![Open RNAForge Studio](https://img.shields.io/badge/Launch%20RNAForge%20Studio-Streamlit-176B60?style=for-the-badge&logo=streamlit&logoColor=white)](https://rnaforge-macm9nd7xemkf5gt3i5m7a.streamlit.app/)

**[Try the interactive application →](https://rnaforge-macm9nd7xemkf5gt3i5m7a.streamlit.app/)** · [Scientific examples](#scientific-class-catalog-and-actual-worked-examples) · [How it works](#problem-and-approach) · [Model experiments](#experimental-framework)

## What problem are we solving?

A multimodal AI model can describe a scientific figure convincingly without necessarily understanding the relationships encoded in it. For example, recognizing a drawing as RNA is not the same as tracing its base pairs, interpreting chemical-probing annotations, comparing alternative folds or calculating a molecular property from the visible evidence.

Building a reliable benchmark for these abilities is difficult: scientific images must be meaningful, questions must have unambiguous answers, and the answer must actually be recoverable from the delivered image. Generating a plausible image and asking a language model to invent a question does not establish those guarantees.

**RNAForge addresses this with a reusable factory, rather than just a fixed dataset.** It constructs molecular worlds from cached scientific sources, renders multiple scientific representations, generates mathematical question contracts, computes reference answers, checks question-relevant evidence directly in the saved image and exports accepted tasks with verification records. It also creates matched experiments to study how representation, resolution and computational tools affect model performance.

## What is RNA, and why did we choose it?

**RNA (ribonucleic acid)** is a biological molecule composed of nucleotides represented by four bases: A (adenine), C (cytosine), G (guanine) and U (uracil). RNA is often single-stranded, but regions of a strand can pair with one another and fold into intricate structures. Its sequence and folding are important to many cellular functions.

| Biological role | Why it matters |
|---|---|
| Messenger RNA (mRNA) | Carries genetic instructions used to make proteins. |
| Transfer RNA (tRNA) | Delivers amino acids during protein synthesis; its characteristic secondary structure resembles a cloverleaf. |
| Ribosomal RNA (rRNA) | Forms the structural and catalytic core of the ribosome, the machinery that builds proteins. |
| Regulatory and catalytic RNA | Helps regulate genes, respond to molecular signals and, in some cases, catalyze reactions. |

RNA is important in molecular biology, genomics and RNA-based therapeutics. For our benchmark, it also offers an unusually useful combination of **biological relevance, mathematical structure and visual diversity**:

- **Explicit ground truth for bounded tasks:** a sequence, displayed pair set, measured annotation or deposited coordinate can be represented numerically and queried reproducibly.
- **Meaningful variation:** different sequences, molecular families, folds, interactions and experimental measurements change the underlying problem, not just the image colors.
- **Rich scientific representations:** a small cloverleaf, a 1,532-nucleotide ribosomal RNA drawing, a probability dot plot, a comparative alignment and a projected molecular cartoon exercise different forms of visual reasoning.
- **Multiple reasoning levels:** counting and locating features, interpreting legends, graph topology, set operations, mutation compatibility, probabilities and spatial comparisons.
- **Controlled experiments:** equivalent molecular evidence can be rendered as a direct structure or an explicit structured figure, making it possible to investigate whether a model struggles with extracting evidence or applying a rule.

The objective is **not to predict new RNA structures or diagnose disease**. It is to evaluate bounded scientific visual reasoning using reproducible molecular evidence. The source data include predicted folds, projected consensus structures, experimental measurements and deposited structural coordinates; these are distinct types of evidence and are not interchangeable.

*Biology background: [NHGRI RNA fact sheet](https://www.genome.gov/about-genomics/educational-resources/fact-sheets/ribonucleic-acid-fact-sheet) · [RNA structure and function](https://www.ncbi.nlm.nih.gov/books/NBK558999/).*

## Benchmark at a glance

| Candidates | Accepted figures | Verified QA records | Selected corruption checks | Technical classes |
|---:|---:|---:|---:|---:|
| 600 | 443 | 4,509 | 961/961 | 15 |

The release contains **102 source-world labels, 132 distinct question texts and 45 operation labels**. It includes 102 native scientific figures, 107 scoped direct figures and 234 structured figures. These counts include related representation/resolution variants; they are not 443 independent biological samples or 4,509 unique question formulations. The factory rejected 157 candidate images.

**Reproduction:** 443/443 accepted PNGs in the Colab output were byte-identical to the local V4 reference; task, certificate, configuration, matched-experiment and verification records also matched. See the [reproduction audit](evidence/colab_reproduction.json), [run summary](evidence/summary.json) and [submission metrics](evidence/submission_metrics.json). This reproduces the implemented protocols, not independent expert validation.

![Actual RNAForge scientific atlas](studio/readme_assets/atlas.jpg)

*Generated RNAForge examples spanning the supported scientific representations; inspect the original high-resolution images in the application.*

## Try a scientific reasoning task

<table>
<tr>
<td width="52%"><img src="studio/readme_assets/scoped_large_rRNA.jpg" alt="Full ribosomal RNA diagram with highlighted pairing links"></td>
<td>

**Question:** What fraction of displayed pairs in the orange stem are G–C or C–G? Give a reduced fraction.

<details><summary>Reveal the verified answer and reasoning</summary>

The orange stem has seven displayed pairs: six GC/CG pairs and one AU pair. Count the highlighted pairing links, classify their endpoint bases using the legend, then divide six by seven.

**Answer: 6/7.**

The scientific reference solver and protocol-specific saved-image decoder agree. Only the selected stem's evidence is certified, not the entire large molecule.

</details>

Task ID: `be82fb14ae0f92e3255a2e7e`.

</td>
</tr>
</table>

[Open the application to explore more tasks](https://rnaforge-macm9nd7xemkf5gt3i5m7a.streamlit.app/).

## Run the workspace

**Hosted demo:** [Launch RNAForge Studio](https://rnaforge-macm9nd7xemkf5gt3i5m7a.streamlit.app/). No local setup is needed to try the hosted workspace when the app is available. Start with Atlas → Inspect → Compare; then try a small Generate job.

**Deploy your own copy on Streamlit Community Cloud:** point your repository deployment at `app.py` and choose Python 3.12. `requirements.txt`, `packages.txt` and `.streamlit/config.toml` are included. Read [deployment instructions](STUDIO_SETUP.md) before publishing.

**Local:**
```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

The two included data archives are read directly: `studio_data/reference.zip` contains the actual Colab output; `studio_data/scientific_inputs.zip` contains the original cached biological inputs. No API key or model account is required. The public release must respect source data/figure redistribution rights; see [data card](docs/DATA_AND_LIMITATIONS.md).

## Six workspaces

| View | Function |
|---|---|
| Atlas | Browse real scientific figures by biological class. |
| Generate | Configure bounded live generation, run the V4 worker, inspect rejection logs and export a benchmark ZIP. |
| Inspect | View original PNGs, reveal answers, read certificates, and replay supported pixel protocols. |
| Compare | Same-world, same-question, equal-resolution direct/structured comparisons, with certified resolution variants. |
| Evaluate | Export answer-free prompts and score uploaded predictions by class and operation. |
| Methods | Scientific rules, evidence pipeline, source provenance and corruption/rejection records. |

## Problem and approach

Scientific figures encode structured relationships in dense visual representations. A question may require reading pair connectivity, distinguishing chemical-probing classes, tracing evolutionary substitutions, or calculating combinatorial differences. It is not enough to produce a plausible caption: the answer must follow from the delivered visual evidence.

```mermaid
flowchart TD
    S[Cached scientific sources] --> W[Validated molecular world]
    W --> R[Scientific renderer]
    W --> Q[Question contract + reference solver]
    R --> P[Delivered PNG]
    P --> D[Pixel evidence decoder]
    D --> V[Visual solver]
    Q --> G{Agreement and applicable checks}
    V --> G
    G -->|Pass| A[Accepted QA + certificate]
    G -->|Fail| J[Rejection records]
    A --> M[Matched representation and resolution experiments]
```

The reference answer and recovered visual answer follow separate calculation paths. Pixel decoders operate under public figure-specific conventions; certification is bounded to the question's evidence. They do not reconstruct arbitrary biological structures or prove the absence of every possible shortcut.

## How the scientific factory generates and verifies tasks

RNAForge uses deterministic scientific programs and cached biological inputs, not text-to-image generation or LLM-authored answer keys.

| Source or library | Actual role in V4 |
|---|---|
| [Rfam](https://rfam.org/) | Aligned RNA sequences and consensus pair projections, including tRNA and large rRNA. |
| [ViennaRNA](https://www.tbi.univie.ac.at/RNA/) | Cached predicted folds, RNAplot layouts, pairing probabilities and alternative folds. |
| [RCSB PDB](https://www.rcsb.org/) / [RNA 3D Hub](https://rna.bgsu.edu/rna3dhub/) | Deposited molecular coordinates and FR3D interaction annotations. |
| [SHAPE-Seq mapping resources](https://github.com/ViennaRNA/DrTutorial/blob/main/scripts/convert_rdat.py) | Mapped published chemical-probing measurements, with missing values preserved. |
| Biopython, NumPy, SciPy, Pillow, Matplotlib, OpenCV and VTK | Parsing, graph/numerical calculations, deterministic scientific rendering, pixel decoding and coordinate-derived molecular views. |

### Generation and acceptance, step by step

1. **Construct a molecular world.** Preserve nucleotide identities, pair indices, source IDs, chain mappings, coordinates and annotation values as applicable. Check the scientific input constraints; canonical pairing constraints do not apply to all FR3D contact classes.
2. **Render a candidate image.** Choose a native scientific figure or a matched direct/structured representation. Vary underlying molecules, selected stems, folds, annotations or viewing angles. The scoped high-resolution profiles are 1,800 and 4,200 pixels, with additional 800- and 400-pixel variants. Native protocols retain their calibrated layouts.
3. **Construct question contracts.** Select a supported operation and explicit evidence scope. For example, the GC fraction uses the displayed stem's GC/CG count divided by its total pair count. Compute the reference answer from scientific facts, not from a model guess.
4. **Recover visible evidence.** Read the delivered PNG using the relevant protocol's legend and geometry conventions: endpoint colors, pairing strokes, arc endpoints, probability-square dimensions, alignment classes or projected marker centers. Check the applicable visible evidence and reject ambiguous or missing evidence.
5. **Calculate and compare.** Compute a second answer from the recovered evidence. Accept only when the applicable validation checks and reference/visual answers agree. Record the evidence, answer and image hash in a certificate, and log rejected candidates.
6. **Challenge and export.** Selected corruption tests remove connections, change annotations or damage other expected evidence. Export accepted tasks, answer-free prompts, certificates, tests, rejections and matched experiments.

See [technical report](docs/TECHNICAL_REPORT.md), [verification protocols](PROTOCOLS.md) and [data card](docs/DATA_AND_LIMITATIONS.md) for equations and the exact scope of each protocol. The two answer paths are separate, but use shared public drawing conventions; the decoder is not a general-purpose OCR or molecular structure recognizer.

## Our USP: independently verifying generated images, questions and answers

The challenge is not simply generating a scientific figure and calculating an answer from its source data. A rendering error, overlapping molecular connections, or an unreadable annotation could make an otherwise correct question impossible to answer from the final image. RNAForge therefore computes answers through two separate paths: one from the original scientific data and another from evidence recovered directly from the delivered PNG.

### Worked example — reasoning about a hypothetical RNA mutation

<img src="studio/readme_assets/scoped_cloverleaf.jpg" alt="Actual RNAForge cloverleaf RNA figure with purple and orange highlighted stems" width="600">

*Actual accepted RNAForge figure, displayed as a preview. The verification was performed on the original 1,800 × 1,800 PNG.*

**Generated question:** If every C is replaced by A in the purple stem, keeping endpoints fixed, how many displayed pairs become incompatible? Allow AU, UA, GC, CG, GU and UG only.

This question requires identifying the correct molecular region, tracing its connections, determining the nucleotide types at both ends of each connection, applying a hypothetical substitution and checking the resulting pairs against the allowed pairing rules.

#### How the factory generates and verifies this task

1. **Generate the scientific image.** Load the RNA sequence and projected consensus pairing graph from the Rfam-derived inputs. Select valid stems and render the cloverleaf structure programmatically, highlighting the relevant connections and encoding nucleotide types through colors and a visible legend.
2. **Generate the question.** Select the supported mutation-compatibility operation (`purple_mutation`), bind it to the purple stem and specify the substitution C → A, fixed endpoints, allowed pair types and integer answer format. The same operation can be applied to different molecular structures and stems.
3. **Calculate the reference answer from biological data.** Read the seven original pairs using the source sequence and pair indices. Apply the substitution to each pair and count those that are no longer allowed.
4. **Validate the delivered image independently.** Reopen the saved PNG. OpenCV detects colored nucleotide components and purple pairing strokes. The decoder checks that each recovered connection has exactly two distinct endpoints, has sufficient visible line continuity and does not reuse endpoints. It also checks the legend against the protocol's visible template. No original sequence, source pair coordinates or expected answer is provided to the pixel decoder.
5. **Recalculate the answer from the recovered image evidence.** Recover the pair-type histogram from the PNG, compare it with the scientific source histogram and independently apply the substitution rule to the recovered pair types. The task is accepted only if the required evidence is recoverable, applicable checks pass and the two answers agree.

#### Actual calculation from the accepted image

| Original pair type (either orientation) | Recovered count | After C → A | Compatible? |
|---|---:|---|---|
| G–C | 5 | G–A | No |
| G–U | 1 | G–U | Yes |
| A–U | 1 | A–U | Yes |
| **Total** | **7** | | **5 incompatible pairs** |

**Scientific reference answer = 5. Image-derived answer = 5.**

The question and answer are therefore supported by the same seven visible connections. This is a fixed-endpoint compatibility calculation, not a prediction of how the mutated RNA would refold.

#### Testing whether the verifier catches missing evidence

The factory also creates deliberately corrupted copies for selected verification tests. For this exact example, it removes the purple pairing strokes and checks whether the original pair evidence can still be recovered. The recorded purple-stem removal test passed: the corruption was detected. The orange-stem removal test also passed.

| Actual V4 verification record | Result |
|---|---|
| Task ID | `7513a754b1eb2687ae0a23f8` |
| Original PNG | `scoped_AB003409.1_96-167_scope00_direct_1800.png` |
| Source-derived answer | 5 |
| Independently image-derived answer | 5 |
| Recovered purple pair histogram | CG: 5, GU: 1, AU: 1 |
| Selected purple-stroke removal test | Passed |
| Certification scope | Purple stem only |

The original image hash, answer agreement and recovered evidence are stored in `certificates.jsonl`; question and source-pair records are stored in `tasks.jsonl`, and corruption results in `tests.json`. These files are included in [the actual reference export](studio_data/reference.zip).

**Why this is our USP:** instead of relying on an answer key that is correct only in the underlying data, RNAForge checks that the actual rendered image supports the requested reasoning. This reduces manual annotation and enables reproducible, auditable task generation. The verifier is specific to the scientific representation and the question's evidence scope; it does not claim to reconstruct every molecular detail or independently OCR every printed letter. The same two-path principle is applied through different decoding protocols across the supported scientific classes.

## Scientific class catalog and actual worked examples

These are preview thumbnails of original accepted PNGs, not generated mockups. Full-resolution images are available in the app and reference ZIP. The two cloverleaf protocols are distinct technical labels within a shared visual family.

### Large ribosomal RNA

<img src="studio/readme_assets/scoped_large_rRNA.jpg" alt="Large ribosomal RNA" width="520">

**23 accepted figures · 253 QA records.** Read selected helix relationships in a dense RNA fold.

<details><summary>Example question — What fraction of displayed pairs in the orange stem are G–C or C–G? Give a reduced fraction.</summary>

**Verified answer:** `6/7`  
**Scientific rule:** GC fraction = (GC + CG) / displayed pairs; mutation compatibility uses AU, UA, GC, CG, GU, UG.  
**Scope:** Only named stems are certified.  
**Task ID:** `be82fb14ae0f92e3255a2e7e`  
**Original image:** `scoped_RF00177_large_RNAplot_scope00_direct_4200.png`

</details>

### Conservation maps

<img src="studio/readme_assets/conservation.jpg" alt="Conservation maps" width="520">

**1 accepted figure · 11 QA records.** Interpret sequence identity at paired nucleotide endpoints.

<details><summary>Example question — How many high-identity nucleotides are endpoints of the purple stem pairing links?</summary>

**Verified answer:** `2`  
**Scientific rule:** Count endpoints or pairs that satisfy the displayed identity bin.  
**Scope:** Identity bins describe the cached alignment, not experimental folding.  
**Task ID:** `81cc9cb9936f049294b887df`  
**Original image:** `native_RF00177_large_RNAplot_conservation.png`

</details>

### Variable sites

<img src="studio/readme_assets/variable.jpg" alt="Variable sites" width="520">

**1 accepted figure · 11 QA records.** Read variable-site classes on a full RNA structure.

<details><summary>Example question — How many variable nucleotides are endpoints of the purple stem pairing links?</summary>

**Verified answer:** `12`  
**Scientific rule:** Count endpoints or pairs that satisfy the displayed variability bin.  
**Scope:** Selected endpoints and legend bins only.  
**Task ID:** `a1d54b6c107365b2204ba77a`  
**Original image:** `native_RF00177_large_RNAplot_variable.png`

</details>

### tRNA cloverleaf

<img src="studio/readme_assets/cloverleaf.jpg" alt="tRNA cloverleaf" width="520">

**20 accepted figures · 177 QA records.** Inspect projected consensus stems in a conventional four-arm layout.

<details><summary>Example question — How many G–C or C–G pairs form the purple stem?</summary>

**Verified answer:** `5`  
**Scientific rule:** Count the relevant endpoint or pair class from the displayed links.  
**Scope:** Projected consensus, not experimental confirmation.  
**Task ID:** `615125d75f64c546d923d734`  
**Original image:** `native_clover_6.png`

</details>

### Cloverleaf · matched views

<img src="studio/readme_assets/scoped_cloverleaf.jpg" alt="Cloverleaf · matched views" width="520">

**97 accepted figures · 1,004 QA records.** Compare stem composition across direct and structured figures.

<details><summary>Example question — If every C is replaced by A in the purple stem, keeping endpoints fixed, how many displayed pairs become incompatible? Allow AU, UA, GC, CG, GU and UG only.</summary>

**Verified answer:** `5`  
**Scientific rule:** Count pair classes; compare counts or apply the specified substitution to fixed endpoints.  
**Scope:** The named colored pairing links are certified.  
**Task ID:** `7513a754b1eb2687ae0a23f8`  
**Original image:** `scoped_AB003409.1_96-167_scope00_direct_1800.png`

</details>

### Branched secondary RNA

<img src="studio/readme_assets/scoped_secondary_structure.jpg" alt="Branched secondary RNA" width="520">

**221 accepted figures · 2,522 QA records.** Trace named stems, compare pair types and reason about mutations.

<details><summary>Example question — What is the number of G–C or C–G pairs in the purple stem minus that in the orange stem?</summary>

**Verified answer:** `1`  
**Scientific rule:** Count pair classes; compare counts or apply the specified substitution to fixed endpoints.  
**Scope:** Fixed-endpoint mutation compatibility is not refolding.  
**Task ID:** `bc5c1cd46af0e068c6557be1`  
**Original image:** `scoped_RF00001_fresh01_RNAplot_scope00_direct_1800.png`

</details>

### SHAPE reactivity

<img src="studio/readme_assets/shape.jpg" alt="SHAPE reactivity" width="520">

**4 accepted figures · 43 QA records.** Relate displayed chemical-probing bins to selected pairing links.

<details><summary>Example question — How many pairs in the purple stem join one nucleotide in the first legend category and one in the third legend category?</summary>

**Verified answer:** `0`  
**Scientific rule:** Count the displayed reactivity classes at selected endpoints.  
**Scope:** Mapped measurements on predicted folds, not measured structures.  
**Task ID:** `195954523e56d55c9273701f`  
**Original image:** `native_SRP_65_V33_shape.png`

</details>

### Pairing probabilities

<img src="studio/readme_assets/dotplot.jpg" alt="Pairing probabilities" width="520">

**11 accepted figures · 34 QA records.** Infer pairing probabilities from visible square areas and MFE marks.

<details><summary>Example question — Which pair has greater predicted pairing probability: (34,43) or (25,80)?</summary>

**Verified answer:** `34,43`  
**Scientific rule:** p ≈ (visible square side / full-probability side)²; compare rounding intervals.  
**Scope:** Thresholds use rounding intervals; ambiguous comparisons rejected.  
**Task ID:** `8203989877399274d416ab82`  
**Original image:** `native_RF00167_fresh03_dotplot.png`

</details>

### Molecular topology

<img src="studio/readme_assets/topology_arcs.jpg" alt="Molecular topology" width="520">

**24 accepted figures · 192 QA records.** Reason about hairpins, bulges, internal loops and junctions.

<details><summary>Example question — How many multibranch loops have at least two directly enclosed child helices, excluding the exterior loop?</summary>

**Verified answer:** `0`  
**Scientific rule:** Build a nesting tree of displayed pairs; classify loop nodes by children and gaps.  
**Scope:** Topology refers to the displayed nested graph.  
**Task ID:** `5e1e0960556429f6adf50142`  
**Original image:** `native_SRP_125_V33_topology_arcs.png`

</details>

### Crossing pairs

<img src="studio/readme_assets/crossing_arcs.jpg" alt="Crossing pairs" width="520">

**2 accepted figures · 6 QA records.** Count interleaved pair endpoints in sequence order.

<details><summary>Example question — How many unordered pairs of displayed arcs have interleaved sequence endpoints?</summary>

**Verified answer:** `28`  
**Scientific rule:** Two pairs cross in sequence order if a < c < b < d or c < a < d < b.  
**Scope:** Sequence crossings are not physical 3D intersections.  
**Task ID:** `fa66b4890393e6661d17a1ab`  
**Original image:** `native_6P2H_crossing_arcs.png`

</details>

### Comparative alignments

<img src="studio/readme_assets/comparative_arcs.jpg" alt="Comparative alignments" width="520">

**12 accepted figures · 125 QA records.** Read aligned substitution classes and consensus arcs.

<details><summary>Example question — Among the displayed alignment rows, how many have two-sided compatible substitutions at the consensus pair linking columns 1 and 237?</summary>

**Verified answer:** `4`  
**Scientific rule:** Count alignment rows in the requested class at both paired columns.  
**Scope:** Compatible substitutions are not statistical covariation significance.  
**Task ID:** `e32aad804594e41e4dfe7608`  
**Original image:** `native_RF00162_rows0_alignment_arcs.png`

</details>

### 3D molecular projection

<img src="studio/readme_assets/3d_projection.jpg" alt="3D molecular projection" width="520">

**16 accepted figures · 93 QA records.** Compare labeled projected positions on deposited-coordinate cartoons.

<details><summary>Example question — Which of the other three marked positions is closest to A in the image plane?</summary>

**Verified answer:** `D`  
**Scientific rule:** Projected distance = sqrt((x₁ − x₂)² + (y₁ − y₂)²).  
**Scope:** Image-plane geometry only, not hidden 3D distances.  
**Task ID:** `f7d6c082f7a154c5ea075b3f`  
**Original image:** `native_3SKI_az20_projection.png`

</details>

### Multichain contacts

<img src="studio/readme_assets/multichain_contacts.jpg" alt="Multichain contacts" width="520">

**2 accepted figures · 6 QA records.** Distinguish interchain and intrachain displayed contacts.

<details><summary>Example question — How many displayed contact arcs connect two different RNA chains?</summary>

**Verified answer:** `2`  
**Scientific rule:** Count displayed edges where chain(i) differs from chain(j), or matches the specified chain.  
**Scope:** Only displayed contact subsets are scored.  
**Task ID:** `e1cf08ec2b83dc9c1a4a8088`  
**Original image:** `native_2GDI_multichain_contacts.png`

</details>

### Noncanonical interactions

<img src="studio/readme_assets/interaction_arcs.jpg" alt="Noncanonical interactions" width="520">

**4 accepted figures · 12 QA records.** Interpret displayed FR3D contact classes.

<details><summary>Example question — How many displayed contacts belong to interaction class cSS?</summary>

**Verified answer:** `4`  
**Scientific rule:** Count displayed edges by interaction class or distinct endpoint residues.  
**Scope:** Not atomic or Leontis-Westhof glyph verification.  
**Task ID:** `28a5348fd986d276e0a99233`  
**Original image:** `native_2GDI_interaction_arcs.png`

</details>

### Alternative folds

<img src="studio/readme_assets/alternative_folds.jpg" alt="Alternative folds" width="520">

**5 accepted figures · 20 QA records.** Compare shared and changed pair sets across predicted folds.

<details><summary>Example question — How many displayed pairing relationships differ between the two predicted folds, counting pairs present in exactly one fold?</summary>

**Verified answer:** `2`  
**Scientific rule:** Shared pairs = |A ∩ B|; changed pairs = |A △ B|.  
**Scope:** Cached predictions, sometimes constructed sequence inputs.  
**Task ID:** `2877176381a270c8bf7d6c72`  
**Original image:** `native_alt_29896a4f9e21939a_alternative_folds.png`

</details>

## Experimental framework

The reference export includes 825 matched direct/structured question groups, 901 matched experimental groups overall, and 1,076 equal-resolution direct/structured pair instances across those groups. The same group may contribute multiple resolutions. The provisional development/holdout split contains 3,371/1,138 QA records; structural homology review is pending. A measured exact-question-wording baseline achieved 27.68% on the provisional holdout, not a VLM accuracy estimate.

### Preliminary model study

We conducted a preliminary evaluation covering **521 image inputs**, using Claude, GPT and Gemini models accessed through their respective APIs in batches of 20. The study compared native image-based reasoning with Python-tool-assisted reasoning.

| Model family | Without Python tools | With Python tools | Change |
|---|---:|---:|---:|
| Claude | ~84% | ~99% | +15 pp |
| GPT | ~87% | ~93% | +6 pp |
| Gemini | ~86% | ~99% | +13 pp |
| Unweighted model average | ~85.67% | ~97% | +11.33 pp |

**Key observation — visual evidence extraction is a major bottleneck.** In the team's qualitative review, many incorrect answers arose from difficulties in inspecting the scientific figures: locating the relevant molecular region, tracing pairing links, distinguishing annotations and accurately counting visual features. When Python tools were available, models could inspect image pixels, measure visual elements and perform explicit calculations, helping them recover evidence that they had missed during native visual reasoning.

We observed that tool-assisted reasoning often corrected answers that were wrong without tools. The accuracy improvement appears to be driven primarily by improved visual inspection and evidence extraction, with computational assistance also contributing. This is a preliminary interpretation of the observed behavior, not a controlled attribution of the gain to perception alone.



### Reasoning failure hypotheses

| Category | Candidate failure mechanism to investigate |
|---|---|
| Dense annotated RNA | Missing small pairing links or misclassifying legend colors |
| Cloverleaf/secondary structure | Double-counting, incorrect scope selection or compatibility rules |
| Arc/topology diagrams | Endpoint tracing, crossings, loop nesting and junction classification |
| Dot plots | Confusing side length, area and probability thresholds |
| Evolutionary alignment | Row/column correspondence and substitution class |
| Alternative folds | Missing set differences or confusing panels |
| 3D projection | Image-plane distance or marker localization |
| Multichain/noncanonical | Misreading chain membership or interaction classes |

These are hypotheses, not measured error attribution. The evaluated model receives image and question only, never the answer key, decoder outputs or source graph.

## Reproduce the scientific factory

```bash
python unified.py --input studio_data/scientific_inputs.zip --out run_smoke --smoke
python audit.py run_smoke smoke_output.zip
python unified.py --input studio_data/scientific_inputs.zip --out run_production --config configs/production.json
python audit.py run_production production_output.zip
```

The app invokes a separate worker using the original V4 routines. Its interactive budget is capped at 120 exported candidates, with a ten-minute timeout and one concurrent generation job per server. Native source availability and matched block sizes can underfill budgets. Native generators retain calibrated resolutions, while the scoped protocols accept representation/resolution controls. For the original 600-candidate profile use the CLI commands above. The original Colab notebook was used for the reproduction audit but is not included in the current GitHub tree.

## Documentation and verification

- [Deployment and operational instructions](STUDIO_SETUP.md)
- [Technical report](docs/TECHNICAL_REPORT.md) · [Class catalog](docs/CLASS_CATALOG.md)
- [Original verification protocols](PROTOCOLS.md) · [Data and limitations](docs/DATA_AND_LIMITATIONS.md)
- [Model evaluation register](docs/MODEL_RESULTS.md)
- [Studio test report](docs/STUDIO_TEST_REPORT.md)

The scientific backend was executed locally through the Streamlit worker adapter. The application entry point was syntax-checked, and the dataset, export/scoring and supported replay logic were tested. A hosted Streamlit URL has been provided by the team (linked above); independent browser/runtime verification has not been completed. See the test report for exact tested scope.

## Limitations and release status

V4's automatic certificates are question-specific. Matched representations and resolution variants are not independent biological samples. The class distribution is imbalanced, and the provisional holdout excludes some technical classes. Fixed legends and drawing conventions, dense RNA overlap, finite cached source diversity, provisional split and incomplete noncanonical/atomic reasoning remain limitations. The team should complete expert review, rights clearance and model-run documentation before asserting a public research benchmark release. No unrestricted data redistribution or code license is implied.
