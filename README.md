# RNAForge Studio

**Scientific visual reasoning, grounded in molecular structure.**  
Innodata AI Hackathon · Track 2: Visual Task Factory

RNAForge is a configurable research instrument: generate scientific RNA figures, construct executable reasoning questions, recover question-relevant visual evidence and certify answers against the scientific source. The Streamlit workspace makes the original V4 engine and reproduced benchmark accessible without a separate frontend or API service.

| Candidates | Accepted figures | Verified QA | Corruption checks | Technical classes |
|---:|---:|---:|---:|---:|
| 600 | 443 | 4,509 | 961/961 | 15 |

**Reproduction:** 443/443 accepted PNGs in the user's Colab output are byte-identical to the local V4 reference; task, certificate, configuration, matched-experiment and verification records also match. This is a reproduction of the implemented protocols, not independent expert validation.

![Actual RNAForge scientific atlas](studio/readme_assets/atlas.jpg)

## Run the workspace

**Streamlit Community Cloud:** point your repository deployment at `app.py` and choose Python 3.12. `requirements.txt`, `packages.txt` and `.streamlit/config.toml` are included. Read [deployment instructions](STUDIO_SETUP.md) before publishing.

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

**1 accepted figures · 11 QA records.** Interpret sequence identity at paired nucleotide endpoints.

<details><summary>Example question — How many high-identity nucleotides are endpoints of the purple stem pairing links?</summary>

**Verified answer:** `2`  
**Scientific rule:** Count endpoints or pairs that satisfy the displayed identity bin.  
**Scope:** Identity bins describe the cached alignment, not experimental folding.  
**Task ID:** `81cc9cb9936f049294b887df`  
**Original image:** `native_RF00177_large_RNAplot_conservation.png`

</details>

### Variable sites

<img src="studio/readme_assets/variable.jpg" alt="Variable sites" width="520">

**1 accepted figures · 11 QA records.** Read variable-site classes on a full RNA structure.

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

**97 accepted figures · 1004 QA records.** Compare stem composition across direct and structured figures.

<details><summary>Example question — If every C is replaced by A in the purple stem, keeping endpoints fixed, how many displayed pairs become incompatible? Allow AU, UA, GC, CG, GU and UG only.</summary>

**Verified answer:** `5`  
**Scientific rule:** Count pair classes; compare counts or apply the specified substitution to fixed endpoints.  
**Scope:** The named colored pairing links are certified.  
**Task ID:** `7513a754b1eb2687ae0a23f8`  
**Original image:** `scoped_AB003409.1_96-167_scope00_direct_1800.png`

</details>

### Branched secondary RNA

<img src="studio/readme_assets/scoped_secondary_structure.jpg" alt="Branched secondary RNA" width="520">

**221 accepted figures · 2522 QA records.** Trace named stems, compare pair types and reason about mutations.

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

| Model family | Without Python tools | With Python tools | Change |
|---|---:|---:|---:|
| Claude | ~84% | ~99% | +15 pp |
| GPT | ~87% | ~93% | +6 pp |
| Gemini | ~86% | ~99% | +13 pp |
| Unweighted model average | ~85.67% | ~97% | +11.33 pp |

*Approximate team-reported pilot observations. Exact model versions, sample size, individual predictions, scoring and matched conditions remain undocumented. These are not audited full-benchmark scores. No model-specific class failure rates are inferred.* The evaluation workspace computes measured per-class and per-operation performance when raw prediction CSVs are uploaded.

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

The app invokes a separate worker using the original V4 routines. Its interactive budget is capped at 120 exported candidates, with a ten-minute timeout and one concurrent generation job per server. Native source availability and matched block sizes can underfill budgets. Native generators retain calibrated resolutions, while the scoped protocols accept representation/resolution controls. For the original 600-candidate profile use the CLI or the existing Colab notebook.

## Documentation and verification

- [Deployment and operational instructions](STUDIO_SETUP.md)
- [Technical report](docs/TECHNICAL_REPORT.md) · [Class catalog](docs/CLASS_CATALOG.md)
- [Original verification protocols](PROTOCOLS.md) · [Data and limitations](docs/DATA_AND_LIMITATIONS.md)
- [Model evaluation register](docs/MODEL_RESULTS.md)
- [Studio test report](docs/STUDIO_TEST_REPORT.md)

The scientific backend was executed locally through the Streamlit worker adapter. The application entry point was syntax-checked and the dataset, export/scoring and supported replay logic tested. Streamlit itself could not be installed in the authoring environment (network blocked), so browser layout and Community Cloud runtime are not yet independently verified. See the test report for exact scope.

## Limitations and release status

V4's automatic certificates are question-specific. Native and structured representations are not independent biological samples. Fixed legends and drawing conventions, dense RNA overlap, finite cached source diversity, provisional split and incomplete noncanonical/atomic reasoning remain limitations. The team should complete expert review, rights clearance and model-run documentation before asserting a public research benchmark release. No unrestricted data redistribution or code license is implied.
