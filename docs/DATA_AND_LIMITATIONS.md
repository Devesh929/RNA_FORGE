# Data card, scientific provenance and limitations

## Source catalog
| Source | Role | Attribution / entry point |
|---|---|---|
| Rfam | Cached sequence alignments and consensus structure projections | https://rfam.org/ |
| ViennaRNA | Cached predicted folds, RNAplot coordinates, pairing probabilities, predicted alternatives | https://www.tbi.univie.ac.at/RNA/ |
| Protein Data Bank / RCSB | Deposited mmCIF coordinate models | https://www.rcsb.org/ |
| RNA 3D Hub / FR3D | Annotated base-pair/contact classes | https://rna.bgsu.edu/rna3dhub/ |
| ViennaRNA DrTutorial | Published SHAPE-Seq mapping convention and cached experimental resources | https://github.com/ViennaRNA/DrTutorial/blob/main/scripts/convert_rdat.py |
| R2DT, R-chie | Scientific design inspiration, not the native rendering engine of the V4 export | https://github.com/rnacentral/R2DT ; https://academic.oup.com/nar/article/40/12/e95/2414962 |

These are source pointers identified in the existing implementation and protocol documentation. This is not a fresh legal audit. The exact input archive is staged locally, with per-file hashes in `evidence/source_manifest.json`. Source-specific author/citation/accession and permission review must be completed before public redistribution. Preserve original attributions and distinguish software licenses from data/figure rights. No license is asserted for this entire bundle; the team must choose a code license separately.

## Types of biological evidence
- Projected consensus structures: aligned reference pairing hypotheses, not experimental confirmation.
- Predicted structures and probabilities: calculated model outputs under the cached conditions, not observed cellular folding.
- Experimental measurements: mapped published reactivities with missing values; not proof that a molecule is unpaired.
- Deposited coordinates: actual structural model coordinates; the displayed view may omit residues and obscure depth.
- Constructed sequences and derived drawings: explicitly synthetic/model-based, not new experimental measurements.

## Intended use
Controlled evaluation of bounded visual reasoning about RNA representations; comparison of direct and explicit representations; analysis of selected visual corruptions and resolution effects. Not for clinical interpretation, drug discovery conclusions, automated biological validation of new structures, or claiming arbitrary research-figure QA correctness.

## Known risks
Incomplete background reconstruction; some overlap at dense layouts; selected marker geometry rather than genuine hidden 3D inference; incomplete atomic/tertiary glyph coverage; fixed palette and layout assumptions; font/backend sensitivity; cached finite input collection; nonindependent repeated prompts; class/answer imbalance; possible homology leakage; possible text-only or color shortcuts. Full visual sufficiency is conditional on the protocol and question. The original expert review worksheet has no completed independent labels. This is an evaluation resource, not a peer-reviewed scientific dataset.
