> **Studio update:** The user’s V4 Colab execution reproduced all 443 accepted image hashes and matching task/certificate/experiment records. The Streamlit app is implemented; deployment verification is pending. Reported approximate pilot results: Claude 84% / 99%, GPT 87% / 93%, Gemini 86% / 99% (without / with Python tools). These are team observations, not audited full-benchmark scores. Older statements below describe the earlier release stage.

# RNAForge V4 — Technical submission report
**Innodata AI Hackathon | Track 2: Visual Task Factory**  
**Status:** Local production and Colab reproduction verified; independent expert review and item-level VLM evaluation pending.  
**Basis:** Executed V4 source, configuration, saved PNGs, `tasks.jsonl`, certificates, tests and integrity audit. This report describes our interpretation of the task, not a verbatim official rubric; the complete original marking scheme was not available in the supplied HTML export.

## 1. Problem and motivation
Multimodal AI can read textual information, yet scientific visual understanding requires extracting relationships from graphics, applying rules and combining evidence. Standard visual QA generated from charts or simple shapes often tests a narrow set of perceptual operations. Scientific molecular figures are a useful complementary domain: the biological source has an explicit structure, while the scientific visualization represents that structure in varied ways. A model cannot reliably answer a pairing-composition question just by recalling what RNA is; it must identify the displayed stem and decode its endpoint identities.

The task is to build a reusable factory that generates visual inputs with known reference facts, produces answerable questions, calculates answers, verifies visual evidence and exports auditable examples. Our proposed research question is: **how much does the presentation of equivalent molecular evidence affect a model's ability to perform bounded scientific reasoning?** We treat biological context and answer-bearing evidence separately. A model should not be credited with understanding a molecular diagram merely because an accompanying table gives the answer.

## 2. Our approach and contribution
RNAForge uses scientific data and deterministic drawing programs, not unconstrained text-to-image generation. Scientific worlds, rendering protocols, question contracts and independent evidence solvers are separated. The native branch generates research-inspired standalone figures and scientific comparisons; the scoped branch offers a direct molecular drawing and explicitly structured pair representation for an equivalent evidence scope. A candidate may fail, and failures are retained in logs rather than silently treated as certified.

Three contributions are implemented: (i) a molecular-domain visual factory across distinct scientific representations, (ii) protocol-specific saved-PNG evidence recovery with source/visual answer agreement and selected adversarial checks, and (iii) matched representation/resolution groups for diagnostic model evaluation. These are our design contributions, not a claim of priority over all existing benchmarks. Scientific visualization tools and executable QA methods are established prior art; our contribution is their task-factory integration and the experiments it enables.

## 3. Scientific world construction
Let a sequence be S=(s_1,...,s_n), s_i in {A,C,G,U}. The molecular world contains ordered nucleotide identities, displayed base-pair set P, coordinates X where available, source identifiers, and optional annotation arrays. For canonical secondary-pair protocols, require 1 ≤ i < j ≤ n, no residue paired more than once in the displayed set, and ordered pair identity in the explicitly allowed set C={AU,UA,GC,CG,GU,UG}. FR3D contact protocols are different: their interaction classes need not meet this canonical pairing restriction and may share residues. A backbone connects adjacent residues in a single displayed chain; chain boundaries are explicit in multichain contact representations. No chemical thermodynamic or folding claims are implied by arbitrary graph edits.

Scientific sources:
- Rfam Stockholm alignments and consensus pairs, including a 1,532-nt SSU example, tRNA and other families. Project a pair onto an ungapped aligned member only if both columns exist and satisfy the permitted pair rule. Projected folds are reference hypotheses, not experimentally determined conformations. The additional SSU member generator inherits reference layout coordinates and interpolates short insertions, rejecting excessive insertions.
- Cached ViennaRNA RNAplot SVGs, dot-bracket predictions, probability arrays, predicted MFE/suboptimal alternatives. Validate the source sequence, SVG pairing edges, and stored pair set against one another. Some alternative-fold sequences are constructed and labeled as such.
- Published SHAPE-Seq measurements mapped by the ViennaRNA DrTutorial conversion convention; missing values remain missing. Compare measurements to a predicted structure, not an established in-vivo fold.
- PDB mmCIF atomic coordinates and FR3D annotated interactions. Validate cached source hash, chain/residue mapping and sequence identity before projection rendering. A subset of nested canonical pairs is used when a planar secondary layout requires one.

The exact cached input archive and its per-file SHA-256 manifest accompany the reproduction package. Current generation uses these cached data, rather than downloading arbitrary new molecules. `prepare_cache.py` converts archived source mapping formats. `biology.py` projects additional members, not a new thermodynamic predictor.

## 4. Generation pipeline — from a molecule to a figure

```mermaid
flowchart LR
  A[Cached alignments / folds / coordinates / measurements] --> B[Scientific source checks]
  B --> C[World + valid pair sets]
  C --> D[Native scientific families]
  C --> E[Select distinguishable stem scopes]
  D --> F[Save PNG and decode]
  E --> G[Direct molecular drawing]
  E --> H[Structured equivalent]
  G --> I[High / 800 / 400 px]
  H --> I
  I --> F
  F --> J[Accepted tasks or rejection]
```

### 4.1 Native-family rendering
The native branch uses Pillow, NumPy, OpenCV, Matplotlib fonts, SciPy and Biopython; VTK renders actual coordinate-derived 3D cartoons. These are custom scientific renderings of cached data, not native R2DT/R4RNA exports. Pairing arcs, dot plots, alignment cells and explicit interaction classes have deterministic visual conventions. In molecular diagrams, saturated endpoint colors, highlighted pair strokes and legends encode the source facts. The molecule remains in the image; its background may be dense, so a scoped question does not assert that all 1,532 residues are visually reconstructible.

### 4.2 Scoped direct-versus-structured rendering
Choose complete uninterrupted stacks of at least two adjacent displayed pairs: (i,j),(i+1,j−1),... . Select two distinct stacks with sufficient nucleotide spacing, pairing-stroke clearance and meaningful composition/length differences. The candidate selection checks nearest-neighbor distances and projected line clearance. The direct version draws the full native geometry, highlighted purple/orange pair links and base colors. The structured version explicitly lays out the same two stems in paired rows. Both use the same base/region legend. High-resolution images are rendered first, and lower-resolution variants are resized to 800 and 400 pixels. Each delivered file must pass its own applicable checks. Optional insets exist but are not the default. Native-family outputs are not all resampled.

### 4.3 Variation engine and configurability
The default `configs/production.json` sets candidate target=600, world_limit=80, scopes_per_world=6, high_resolution=1800, large_resolution=4200, lower_resolutions=[800,400], representations=[direct,structured], clovers=20, dotplots=20, alignment_variants=6, pdb_limit=8, angles=[20,75], large_members=5, topology_arcs=24, seed=42. Both native and scoped branches are enabled; max_questions_per_image=0 means no imposed cap. The native branch runs first, the scoped branch fills the remaining budget with complete matched blocks when possible.

Variation is separated into biological (sequence/member, fold, chain, coordinates), scientific (annotation classes, probabilities, contact classes), task scope (different complete stems), representation (direct vs structured), and visual (resolution, camera orientation). Some variations reuse the same underlying molecule and are not independent samples. The candidate budget can be underfilled if eligible scientific inputs or distinct scopes run out. `world_limit` is a scoped-branch limit, not a guarantee of that many independent worlds. The dataset counts 102 world labels overall, not 102 independently established RNA structures.

## 5. Scientific QA compiler — how questions are generated
Questions are generated deterministically by typed families of operations with parameterized entities and fixed natural-language contracts. Each operation has defined scientific preconditions, reference computation, evidence decoder and visual answer calculation. For scoped tasks, `scoped.Q` maps wording to required stems; `reference` computes directly over source pairs and `visual` computes from the pixel-recovered pair multiset. For native families, separate family-specific task functions create eligible questions after recovery. Tied maximum comparisons are omitted. Fixed pair-compatibility rules are written directly into mutation questions. The pipeline does not rely on an LLM to invent questions or grade them.

### 5.1 Pair composition and mutation
For displayed stem T subset of P, calculate:

- Pair count N(T)=|T|.
- GC(T)=Σ_(i,j)∈T 1[(s_i,s_j) ∈ {GC,CG}].
- GC fraction F(T)=GC(T)/N(T), represented as a reduced rational number.
- Mutation compatibility M(T)=Σ_(i,j)∈T 1[(m(s_i),m(s_j)) not in C], where m(C)=A and m(x)=x for other bases. Endpoints stay fixed. This is a compatibility audit, not a prediction of refolding or energetics.
- Compare GC counts, pair counts or fractions of two stems; require strict inequality for a named winner. Difference Δ=GC(purple)−GC(orange) may be negative.

For the independent answer path, the decoder recovers an unordered pair-type multiset H (e.g., H(CG)=6 and H(AU)=1). It computes N=ΣH, GC=H(CG), and mutation incompatibility from the decoded classes. Equality of H to the source histogram is required before admission. The decoder does not receive the source nucleotide sequence, pair endpoints or expected count. It shares published palette and drawing geometry conventions. It does not independently OCR all letters.

### 5.2 Annotation categories and evolutionary evidence
For Rfam alignment column c, identity to chosen reference base b is I_c = #{rows with base b}/#{rows with A,C,G,U}. A minimum coverage of 20 valid rows is used for large RNA overlays. Display identity bands <65%, 65%–<90%, ≥90%, and missing/low coverage. Variable sites correspond to I_c<65% under sufficient coverage; categories are reference-dependent, not an estimate of evolutionary rate. In SHAPE overlays, display rho<0.3, 0.3≤rho<1, rho≥1 and not measured. For a category h, count endpoints E_h(T)=Σ_(i,j)∈T (1[c_i=h]+1[c_j=h]) and pairs B_h(T)=Σ 1[c_i=h and c_j=h]. Mixed categories use unordered endpoint classes. The color/legend decoder recovers the class-pair histogram and computes these values separately. High reactivity does not prove that a nucleotide is unpaired; questions concern displayed measurements and pairing hypotheses only.

Comparative alignment arcs use consensus column pair (c,d). For each displayed row, classify its ordered pair relative to the reference as conserved, compatible substitution (including two-sided changes), one-sided change, incompatible or gap as defined by the protocol. Count the visible cells in the specified category. This is observed sequence compatibility, not statistically significant covariation (no R-scape p-value computation here).

### 5.3 Folding probability and uncertainty
ViennaRNA provides cached predicted probabilities p_ij and MFE pair sets. Draw an upper-triangle black square with side k≈round(L√p_ij), L=round(0.92×grid step); omit p<0.02. The lower triangle has full-size squares for displayed MFE pairs. The area ratio approximates p. The independent decoder calibrates grid ticks, verifies index-label masks and square geometry, and recovers an interval [max(0,k/L−0.51/L)^2,min(1,(k/L+0.51/L)^2)] for nonzero square marks; absent marks represent the bounded [0,0.02] interval. Ask threshold counts only if no interval straddles the threshold, and compare probabilities only with nonoverlapping intervals. Ground truth probabilities must lie within decoded intervals; lower triangle pairs must match the source. Exact probabilities not recoverable from the image are not asked.

### 5.4 Structural topology and crossing arcs
For a complete displayed nested pair set, a maximal stack begins when (i−1,j+1) is absent. Follow successive (i+1,j−1) until the stack ends. For the innermost closing pair of each stack, find directly enclosed child helices (not any nested descendant). No child yields a hairpin, with size j−i−1. One child yields an internal loop if both unpaired flanks are nonzero, or a bulge if exactly one is nonzero. Two or more direct child helices yield a multibranch loop (excluding the exterior). The independent topology solver instead traverses a recovered mate map and counts unpaired gaps; both solvers must agree. These topology tasks apply to complete displayed nested arcs, not all planar drawings or arbitrary pseudoknots.

For two different arcs (a,b),(c,d) with ordered endpoints, they cross in sequence order if a<c<b<d or c<a<d<b. Crossing count sums this indicator over unordered pairs of displayed arcs. Count arcs participating in at least one crossing separately. This is a combinatorial statement, not a geometric 3D crossing or full pseudoknot classification. FR3D-derived crossings are based on the displayed pair subset. Decoding fits curve geometry to visible endpoint ticks and checks residual ink.

### 5.5 Alternative folds and interactions
For two cached predictions A and B with the same sequence, calculate common pairs |P_A∩P_B|, lost |P_A\P_B|, gained |P_B\P_A| and symmetric difference |P_A△P_B|. The reference uses set algebra; the visual solver uses binary incidence vectors u,v over the union of decoded pairs: u·v, u·(1−v), v·(1−u), Σ|u−v|. Both panel titles and arc legends are validated. The visualization is comparative arcs, not a fully verified planar alternative-fold drawing.

For annotated contact edges (i,j,k) with class k and displayed chain function c(i), count contacts with c(i)≠c(j) or a specified within-chain/class predicate; residue degree counts edges incident to an endpoint. FR3D classifications describe the displayed contact subset, not all interactions. The decoder uses chain strips, class colors, curve coverage and residual-ink checks; some class/chain metadata is protocol-provided, with a visible legend check. This is not full Leontis–Westhof glyph or atomic-chemistry verification.

### 5.6 3D scientific projection
From PDB C4′ coordinates X_i, camera focal point f, orthonormal right/up vectors r,u and orthographic scale k, project to screen x_i=x_0+k(X_i−f)·r and y_i=y_0−k(X_i−f)·u. The reference projection is checked against the renderer's display transform. Select four separated markers in a view with molecular ink, assign labels deterministically and decode their colored centers from the saved PNG. Rightmost/lowest uses coordinate order; closest in the image plane uses Euclidean distance sqrt((Δx)^2+(Δy)^2). A five-pixel reference margin is used for order and closest comparisons, and marker positions must agree within one pixel. No hidden 3D distances, occluded atoms, ligand affinity, groove classification or contact geometry are inferred from a single view.

## 6. Verification pipeline — what is actually guaranteed

```mermaid
flowchart TD
 S[Scientific source facts] --> R[Reference solver]
 S --> I[Render PNG and reopen saved file]
 I --> D[Decode pixels using declared protocol]
 D --> V[Visual solver]
 R --> C{Reference and visual agree?}
 V --> C
 D --> L[Legend / geometry checks]
 L --> C
 C -->|Pass| M[Applicable corruption and scope checks]
 C -->|Fail| F[Reject task or image]
 M -->|Pass| K[Certificate + SHA-256]
 M -->|Fail| F
 K --> A[Export integrity audit]
```

**Scientific validity.** Check sequence, source mappings, pair-set agreement and appropriate assumptions for each protocol. Rendering a predicted structure accurately does not establish that it is the actual biological fold.

**Question validity.** Operation templates restrict the question to the available scope; reject ties and ambiguous numerical comparisons where implemented. A source-defined question is not necessarily independently expert-reviewed. Our human audit is still blank.

**Visual evidence sufficiency.** Reopen delivered PNG and recover required visual information using color masks, connected components, stroke coverage, visible ticks, arc geometry, legend template comparisons and/or marker centers. The scoped decoder checks two nodes per pair stroke, no node reuse, and sufficient visible connection; compares the recovered pair histogram to the reference. It uses no source coordinates or expected counts to recover that histogram. Not every decoder is source-blind to protocol metadata (e.g., contact labels); do not claim universal independent OCR or full image interpretation.

**Answer correctness.** Calculate from original source, then compute again from independently decoded evidence; require agreement. Save the question, reference answer, pixel answer, operation, decoded evidence and SHA-256 hash. The integrator also rejects images with failed recorded tests, no certified QA, duplicate image hashes or integrity failures.

**Evidence challenge/necessity.** For the scoped branch, remove each selected stem's colored links from the rendered pixels and check that the required recovered evidence fails or changes. Native-family tests remove legends, break arcs, delete MFE squares or markers, change annotation or alignment cells, etc. A passing corruption test shows that the selected decoder catches that corruption, not that every human/model shortcut is impossible. The gate is bounded by the implemented protocols; not every individual task has a counterfactual or full panel-ablation test. The 961 checks include scoped evidence-removal checks, not 961 independent types of faults.

**Release integrity.** `audit.py` rechecks image hashes and dimensions, certificate/task/prompt consistency, unique task IDs, same-answer matched groups, and provisional split grouping. It is not another full independent execution of every pixel decoder. The generation stage performed that decoding; the release audit verifies the saved evidence and integrity.

## 7. Measured production results

| Metric | Local production run |
|---|---:|
| Candidate images | 600 |
| Accepted images | 443 (73.83%) |
| Rejected images | 157 |
| Accepted QA records | 4,509 |
| Distinct question texts | 132 |
| Distinct operation labels | 45 |
| Technical task labels | 15 |
| World labels / provisional split groups | 102 / 25 |
| Native / direct scoped / structured scoped accepted images | 102 / 107 / 234 |
| Native / scoped QA records | 730 / 3,779 |
| Selected corruption checks | 961/961 |
| Image integrity / certificate integrity | 443/443; 4,509/4,509 |
| Matched groups / multi-representation groups | 901 / 825 |
| Development / provisional holdout QA | 3,371 / 1,138 |
| Development-trained wording lookup on holdout | 315/1,138 (27.68%) |

Technical family counts are in `CLASS_CATALOG.md`. The strongest coverage is scoped pair reasoning and the structured branch has a higher acceptance rate than direct drawings. 234 of 234 structured candidates, 107 of 234 direct candidates, and 102 of 132 native candidates were accepted. Do not conflate decoder rejection with human or VLM inability to answer. The local run is not the user's forthcoming Colab reproduction; compare exported configuration, hashes and statistics after it arrives.

## 8. Evaluation design and research novelty
Use the same molecular evidence, question, answer and resolution across matched direct/structured conditions wherever both variants passed. Measure paired accuracy difference and both-correct/direct-only/structured-only/neither outcomes; report sample counts. Compare high vs lower resolution only on complete matched groups. A conditional comparison excludes failed lower-resolution decoders and therefore is selected for machine-readable evidence; report acceptance by representation/resolution separately. Use a structured-information-only control to probe reasoning given explicit evidence, a question-only control for shortcuts, and original-image tasks to measure the joint visual/scientific capability. This is a diagnostic association, not definitive proof of a model's internal causal mechanism. Refer to `EVALUATION.md` for model settings, grading and uncertainty.

## 9. Limits and release position
The pipeline is operational at candidate scale, but the current benchmark is a release candidate. 4,509 QA records are repeated across scopes, representations and resolutions; the 132 distinct question wordings and severe source/class imbalances matter. The simple source-group split is not a structural or sequence homology guarantee; related families may be split. Some protocol classes are small and answer distributions are skewed; no claim of complete shortcut elimination. In particular, all 40 native cloverleaf `both_endpoint_count` records have answer zero, and some dot-plot comparisons put the higher-probability pair first by construction. Use diagnostics, balance or exclude such strata before headline scoring, and report screening transparently. The direct branch certifies selected evidence, not all structural background, and structured branch can intentionally simplify perception. The six original publication-style references are visual inspiration; exact polished R2DT layouts, full planar alternative folds, complete noncanonical symbols and atomic interactions are not comprehensively implemented. The current standalone extension supports bounded scientific tasks, not arbitrary scientific inference.

Human expert review, source-level redistribution clearance, actual multimodal model runs, and Colab reproducibility remain open. No official hackathon judging score or competitive ranking is claimed. A valid submission should describe the measured factory, its validation methods and its remaining limitations without treating engineering verification as a scientific publication guarantee.
