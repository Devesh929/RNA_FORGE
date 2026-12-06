# Scientific class catalog

15 technical labels, 14 presentation categories if the two cloverleaf protocols are grouped. Counts include matched resolution and representation variants. These are visual task classes, not 15 distinct biological RNA families.

| Technical label | Images | QA | Scientific content and limit |
|---|---:|---:|---|
| `conservation` | 1 | 11 | Rfam reference identity bands painted on selected stem endpoints; pixel color and pairing recovery. |
| `variable` | 1 | 11 | Rfam reference identity below 65%, with coverage rule; variable sites, not experimentally measured mutation rates. |
| `shape` | 4 | 43 | Measured SHAPE-Seq bands mapped to predicted SRP folds; exact visible category counts, not proof of actual folding. |
| `cloverleaf` | 20 | 177 | Four-arm Rfam consensus projection; visible selected pair composition. Not experimentally solved or native R2DT. |
| `dotplot` | 11 | 34 | Cached ViennaRNA probabilities and MFE marks; visible square-size intervals, reject ambiguous thresholds. |
| `crossing_arcs` | 2 | 6 | FR3D cWW pair subset; sequence-order interleaving, not 3D crossing geometry. |
| `comparative_arcs` | 12 | 125 | Rfam aligned rows and consensus arcs; observed compatible substitutions, not significance of covariation. |
| `3d_projection` | 16 | 93 | Deposited PDB coordinates rendered by VTK; visible projected marker order/distance only. |
| `multichain_contacts` | 2 | 6 | FR3D contact subset and chain strips; cross-chain counts, not complete interaction network. |
| `interaction_arcs` | 4 | 12 | Displayed FR3D class-coded contact arcs; class/count questions, not full atomic reasoning. |
| `alternative_folds` | 5 | 20 | Cached predicted MFE versus suboptimal folds, including labeled constructed sequences; arc set comparison. |
| `topology_arcs` | 24 | 192 | Complete displayed nested pair set; independent loop, junction, bulge and stack calculations. |
| `scoped_large_rRNA` | 23 | 253 | Full large RNA layout or structured comparison; selected stem pair evidence only. |
| `scoped_secondary_structure` | 221 | 2522 | Full small/medium molecular drawings or explicit pair comparison; base-pair and mutation rules. |
| `scoped_cloverleaf` | 97 | 1004 | Cloverleaf direct or structured matched scope; selected stem counts, composition and mutation. |

## Actual demonstration questions

| Demo | Category | Question | Answer |
|---|---|---|---|
| RF01 | variable | How many variable nucleotides are endpoints of the purple stem pairing links? | 12 |
| RF02 | conservation | How many high-identity nucleotides are endpoints of the purple stem pairing links? | 2 |
| RF03 | cloverleaf | How many G–C or C–G pairs form the purple stem? | 5 |
| RF04 | shape | How many pairs in the orange stem join one nucleotide in the first legend category and one in the third legend category? | 2 |
| RF05 | comparative_arcs | Among the displayed alignment rows, how many have two-sided compatible substitutions at the consensus pair linking columns 1 and 237? | 4 |
| RF06 | dotplot | Which pair has greater predicted pairing probability: (5,112) or (54,105)? | 5,112 |
| RF07 | crossing_arcs | How many unordered pairs of displayed arcs have interleaved sequence endpoints? | 29 |
| RF08 | 3d_projection | Which of the other three marked positions is closest to A in the image plane? | D |
| RF09 | multichain_contacts | How many displayed contact arcs connect two different RNA chains? | 2 |
| RF10 | interaction_arcs | How many displayed contacts belong to interaction class tWH? | 2 |
| RF11 | alternative_folds | How many base-pair arcs are shared by predicted folds A and B? | 20 |
| RF12 | topology_arcs | How many multibranch loops have at least two directly enclosed child helices, excluding the exterior loop? | 2 |
| RF13 | scoped_large_rRNA | What fraction of displayed pairs in the orange stem are G–C or C–G? Give a reduced fraction. | 6/7 |
| RF14 | scoped_secondary_structure | Which highlighted stem contains more G–C or C–G pairs? Answer purple or orange. | orange |
| RF15 | scoped_cloverleaf | If every C is replaced by A in the purple stem, keeping endpoints fixed, how many displayed pairs become incompatible? Allow AU, UA, GC, CG, GU and UG only. | 5 |
| RF16 | scoped_secondary_structure | Which highlighted stem contains more G–C or C–G pairs? Answer purple or orange. | purple |
| RF17 | scoped_secondary_structure | Which highlighted stem contains more G–C or C–G pairs? Answer purple or orange. | purple |
| RF18 | 3d_projection | Which of the other three marked positions is closest to A in the image plane? | B |
| RF19 | alternative_folds | How many base-pair arcs are shared by predicted folds A and B? | 13 |
| RF20 | dotplot | Which pair has greater predicted pairing probability: (5,66) or (7,64)? | 5,66 |
