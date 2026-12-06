# RNAForge V4 — scientific verification protocols

These are the bounded scientific protocols inherited and extended in RNAForge V4. It uses cached authentic Rfam alignments, projected consensus RNA structures, published SHAPE-Seq data, ViennaRNA predictions, deposited PDB coordinates and FR3D classifications, plus labeled constructed-sequence predicted alternative-fold comparisons. The input archive is embedded in the notebook and separate from the benchmark output. No external downloads or paid model evaluation were performed.

## Reproduce
Install Python dependencies (`numpy scipy pillow matplotlib opencv-python-headless biopython vtk`), extract the source bundle into a directory, and run:

```
python unified.py --input RNAForge_V4_Inputs_Adapted.zip --out output
```

VTK needs a compatible offscreen graphics backend; it ran locally with a display warning. Full Colab execution must be confirmed by running the notebook. Fonts are discovered through Matplotlib. Exact pixels can vary across versions/backends; verify by rerunning, not by assuming byte identity.

## Verification scope
- Standalone SHAPE and conservation/variable overlays: selected pair links and endpoint colors, not all printed letters, residues, or the entire backbone. Color bins are decoded and compared to the original scientific source. Large RNA layouts retain potential overlaps outside certified scopes. Conservation and variable overlays share one underlying molecule and are not independent structures. SHAPE measurements are mapped by the documented DrTutorial left-alignment convention to predicted folds, not measured folds.
- Cloverleaf: projected Rfam consensus with four clean uninterrupted arms in a custom conventional layout; not experimental confirmation or native R2DT templates. Only selected stem evidence is certified.
- Dot plots: calibrated visible tick positions, square areas and MFE marks; rounding intervals; ambiguous threshold queries rejected. Convention follows ViennaRNA.
- Crossing arcs: source FR3D cWW annotated pair subsets, independent curve recovery; crossing means sequence-order interleaving, not spatial intersections or full pseudoknot taxonomy.
- Comparative arcs: Rfam consensus alignment pairs and observed compatible substitutions, not statistically significant covariation. Recover cell classes and arc geometry. Row sampling is deterministic.
- 3D: VTK coordinate-derived cartoons from deposited PDB data. Labeled projected C4' marker positions are decoded; no hidden three-dimensional distances, atom contacts, or depth claims.
- Multichain and noncanonical: displayed FR3D contact subsets only; contact arc classes/chain strips, not full 3D topology or Leontis-Westhof symbol verification. Residues not involved in shown contacts are omitted.
- Alternative folds: full arc diagrams for cached ViennaRNA predicted MFE and suboptimal alternatives, not experimentally verified conformations. Arc differences are directly decoded. Some inputs are synthetic sequences, labeled in source manifest.

All accepted answers were calculated from sources and then from decoded saved PNG evidence. Fixed protocol legends are checked against known visible text templates. Some decoders share public rendering geometry conventions; they receive no scientific source graph/values. Source-vs-decoded comparison is a bounded automatic certificate, not universal scientific correctness. No external expert audit, broad resolution test, or model experiments. Adversarial tests challenge selected errors, not all possible errors. Dataset diversity and answer balance require further screening.

## Sources
Rfam: https://rfam.org/ ; ViennaRNA: https://www.tbi.univie.ac.at/RNA/ ; PDB: https://www.rcsb.org/ ; FR3D/RNA 3D Hub: https://rna.bgsu.edu/rna3dhub/ ; experimental mapping: https://github.com/ViennaRNA/DrTutorial/blob/main/scripts/convert_rdat.py . R2DT and R-chie papers inform layout/annotation design, but these figures are custom programmatic outputs from cached data, not native R2DT/R4RNA exports. Preserve source attribution and review redistribution rights before public release.

`gallery.html` opens the actual full images and all question/answer records. `report.json` holds the accepted evidence, checks and rejection reasons. `prompts.jsonl` excludes answers. The source archive includes compact scientific inputs and the three Python modules.
