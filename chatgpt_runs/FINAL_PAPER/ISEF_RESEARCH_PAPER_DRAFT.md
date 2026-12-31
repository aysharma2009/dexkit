# Motor count and handshape separation in a tendon-driven foam hand

**DexKit · R01–R10 evidence for a student research report**  
**Paired bench comparison** · B12 and A07 · [Recording sheet](BENCH_COMPARISON_SHEET.csv)

> **Authorship.** This AI-assisted working document organizes the project records for the student author. ISEF requires independent initial writing of the paper and abstract. The tables and figure links below identify evidence to check against the research notebook. The student supplies the interpretation, original prose and citations. [Society for Science guidance on AI use](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2026/Rules/Generative-AI-Use-Table.pdf)

## Abstract

| Element for the student’s abstract | Evidence available |
|---|---|
| Engineering question | How many distinct fingerspelling handshapes remain when a compliant hand uses fewer independently controlled tendons? |
| Comparison | R09 equal-budget search across 96 designs. R10 separation checks on ten finalists and D/O retuning on five. |
| Simulated result at nominal stiffness | B12 and A07 respectively passed 24/24 and 21/24 raw static tests. The unique counts were 12/24 and 11/24. |
| Critical distinction | A07 passed the strict O contact and posture tests in 6/15 retuned conditions. All six poses also passed the N rule. |
| Paired physical observations and sample sizes | [FILL FROM BENCH] |
| Interpretation to address | Which predicted differences survived the bench comparison? What remains unknown about tactile recognition? |

## Problem and background

A tendon-driven polyurethane foam finger can bend along its length. The same tendon input can change finger curvature, lateral position and palm displacement. Reducing the drive count changes which motions can be controlled independently. Two distinct engineering questions follow. Can a command produce the required contacts and bends? Does that pose share its defining features with another target?

The study uses engineering approximations of American Sign Language fingerspelling for a proposed tactile interface. Its benchmark contains 24 static targets and two trajectory targets, J and Z. The available records contain no judgments from tactile readers. A rule overlap describes the scoring system. A recognition error would require a response from a person.

## Engineering goal and hypothesis

**Recorded goal.** Compare designs by hand motor count, pose coverage and sensitivity to uncertain stiffness. Count wrist roll separately.

| Testable comparison in the project record | Evidence that distinguishes the alternatives |
|---|---|
| Does the seven-drive design preserve the same distinct poses as the twelve-drive design? | Compare letter identities as well as counts. Pair each B12 observation with the corresponding A07 observation. |
| Does a single fixed command understate D/O reach? | Compare the frozen and separately optimized commands at the same stiffness and tolerance. Check exclusivity separately. |
| Do the simulated differences carry over to the hand? | Record target achievement, separation from a named neighbor and reopening independently. |

**Hypothesis record.** Use the original dated prediction if available. Identify any prediction formulated after R10 as a prospective bench hypothesis. The saved rankings were available when B12 and A07 were selected.

## Methods · R01–R10

### Evidence history

| Revision | Recorded scope | Evidence status |
|---|---|---|
| R01 | Approximate geometry and actuator subsets | Historical description only |
| R02 | Photo-scaled geometry and bending distributions | Historical description only |
| R03 | Reassignment of dorsal drives | Historical description only |
| R04 | Revisions to F and W criteria | Historical description only |
| R05 | STEP-based geometry | Historical description only |
| R06 | Continuous bending and unresolved D/O contact | Original code, trial records and matching CAD unavailable for reproduction |
| R07 | Surface-based pad estimates and D/O geometric searches | [Local records](../R07/refine.csv). An alternate two-solid STEP supplied approximate geometry. |
| R08 | Distributed bending, palm coupling and distal clearance | [Checked designs](../R07/R08/checked-leaders.csv). Unequal budgets limited comparisons across counts. |
| R09 | Equal search budget at every hand motor count | [Production results](../R09/r09_summary.csv) and [checks](../R09/validation.log) |
| R10 | Command separation and material-specific D/O tuning | [Finalists](../R10/r10_distinguishability.csv) and [checks](../R10/validation.log) |

The [research log](../RESEARCH-LOG.md) preserves the earlier revision history. R01–R06 contribute no numerical evidence to the comparisons below. R07's geometric controls and R08's preliminary scores are kept separate from the R09 and R10 results.

### Mechanical representation and actuator assignments

The [R09 solver](../R09/r09.cpp) integrates curvature in two bending directions along an initially curved centerline. Midpoint rotations accumulate along each digit without fixed anatomical hinges. The modeled base responds to summed long-finger pulls, lateral inputs and an additional pinky contribution. Local half-depth $h$, relative stiffness $E$ and the modeled tendon moment vector $M$ determine the curvature vector $\kappa$.

$$
\kappa\left(1+1.8h^2\lVert\kappa\rVert^2\right)=\frac{38M}{Eh^4}.
$$

The coefficients are model assumptions. Flexor leverage varies as $5(1-0.16s)$ mm and return leverage as $1+6s$ mm along normalized length $s$. The return therefore acts with greater leverage toward the tip. Controller inputs are normalized optimization variables. Physical force, travel and motor settings cannot be inferred from them.

| Simulated design | Hand controller IDs | Flexion and return | Inward ring weight |
|---|---|---|---:|
| B12 | 0 through 11 | Independent curls and five powered returns | 0.14 |
| A07 | 0, 2, 3, 4, 6, 8, 10 | Independent curls and passive return assumption | 0.16 |
| C07 | 0, 3, 4, 5, 6, 8, 10 | Middle and ring share 6. Middle return uses 5. | 0.18 |

All three [configurations](../R09/configurations.csv) retain index spacing on 3 and thumb sweep on 10. Wrist roll is ID 12. **B12 and A07 also differ in modeled ring routing.** A comparison on one unchanged hand can test the drive subsets. It cannot isolate the modeled ring change. A powered-down return can still resist motion.

### Search and scoring

- **R09.** Eight configurations per count from 12 through 1, 26 targets each and 12 differential-evolution starts per target produced 29,952 searches. Seeds 101–112, population 24 and 160 generations were shared across designs. The search used 12 stations. R09 selected one nominal command per target, using grid performance to break ties among feasible commands, and replayed it across stiffnesses and contact bands. All final population members received a 96-station check with 49 × 49 distal point comparisons per digit pair.
- **Mechanical tests.** The minimum modeled pad-center and distal centerline separations were 16 and 13 mm. The strain proxy ceiling was 0.45. For a required contact, the signed gap equaled center distance minus 18 mm. Its absolute value had to be at most the selected tolerance. D required the middle, ring and pinky pads at the thumb with the index extended. O required all four long fingers at the thumb. Positive residuals indicate violations. A negative gap represents modeled overlap.
- **R10 separation.** At nominal stiffness and the 0.5 mm contact band, a raw pose passed its target rule. A unique static pose also passed no other static rule and had a nearest signature distance strictly greater than 5 mm. Distance was the root mean square of the five corresponding 3D pad displacements in the same wrist frame.

$$
d(a,b)=\sqrt{\frac{1}{5}\sum_{j=1}^{5}\lVert p_{a,j}-p_{b,j}\rVert^2}.
$$

Each pose was compared with the 25 other commands, including failed attempts and the J/Z starts. Uniqueness was evaluated on saved commands. No search optimized full-alphabet separation.

- **R10 calibration.** Relative digit stiffness values of 0.52, 0.8, 1, 1.25 and 1.92 were crossed with palm stiffness multipliers of 0.7, 1 and 1.4. Both nominal values were 1. For each design, letter, stiffness pair and contact tolerance, the frozen R09 command was compared with a separately optimized command. Five designs × two letters × 15 conditions × four bands gave 600 comparisons and 7,200 searches. The bands were 0.5, 1, 2 and 5 mm. Calibration assumed exact knowledge of the simulated condition.

## Simulation results

### R09 · Coverage and actuator accounting

**Table 1. Simulated nominal scores at 0.5 mm.** Static counts exclude J and Z. The fixed mount includes wrist roll. The ideal mount also supplies pitch, yaw and two translations with exact tracking.

| Design | Hand motors | Raw static /24 | Fixed /26 | Ideal mount /26 | Total with ideal mount |
|---|---:|---:|---:|---:|---:|
| B12 | 12 | 24 | 20 | 26 | 17 |
| C08 | 8 | 24 | 20 | 26 | 13 |
| C07 | 7 | 22 | 18 | 24 | 12 |
| A07 | 7 | 21 | 18 | 23 | 12 |
| H02 | 2 | 7 | 7 | 7 | 7 |

A08, B08, C08 and D08 were the lowest-count sampled designs to reach 24/24 raw static passes. The fixed upright model lacked the required orientations for G, H, P and Q and the paths for J and Z. The ideal mount result assumes those motions can be supplied. [R09 score table](../R09/r09_summary.csv) · [Mount assumptions](../R09/r09_mount.csv)

![Figure 1. Simulated R09 coverage and efficiency versus hand motors](../R09/r09_ratio_curves.png)

*Figure 1. Simulated R09 motor-count leaders. The left panel compares four contact bands. The right panel changes the actuator denominator. AI-assisted figure generated by [chart.py](../R09/chart.py) from the saved R09 results.*

### R10 · Which poses survived the separation test?

**Table 2. Simulated scores of the same nominal commands.** Exclusive and distance columns are separate filters on raw passes. Unique counts their intersection.

| Design | Raw /24 | Exclusive /24 | Distance /24 | Unique /24 | Unique fixed /26 |
|---|---:|---:|---:|---:|---:|
| B12 | 24 | 13 | 17 | 12 | 12 |
| B09 | 24 | 11 | 15 | 10 | 10 |
| C08 | 24 | 13 | 15 | 11 | 11 |
| D08 | 24 | 12 | 17 | 11 | 11 |
| A07 | 21 | 12 | 16 | 11 | 11 |
| C07 | 22 | 12 | 15 | 11 | 11 |
| F06 | 19 | 9 | 13 | 9 | 9 |
| C05 | 16 | 8 | 13 | 7 | 7 |
| F04 | 13 | 5 | 6 | 5 | 5 |
| H02 | 7 | 4 | 3 | 2 | 2 |

**B12 and A07 shared ten unique letters** — A, B, C, D, F, M, V, W, X and Y. B12 alone retained O and R in this comparison. A07 alone retained L. C07 tied A07 in count but retained R in place of D.

B12 had 16 additional directed rule matches across 11 passing poses. The letter I also coincided with the J start. G/Q, H/U and K/P shared identical pad signatures within each pair. Orientation distinguishes those targets in the benchmark. H02 achieved 3.5 raw poses per hand motor. Its N, S and T commands each passed X. C and X fell within 5 mm of failed L and O attempts, respectively. Only B and M remained unique. Excluding failed neighbors raised H02 to 4/24.

![Figure 2. Simulated R10 nominal raw and unique handshape counts](../R10/r10_raw_vs_unique.png)

*Figure 2. Simulated R10 separation across ten finalists. The 5 mm distance threshold is exploratory. At 3 mm, B12 and C08 both scored 12/24. AI-assisted plot from [figures.py](../R10/figures.py). [Threshold sensitivity](../R10/r10_separation_sensitivity.csv) · [Neighbor sensitivity](../R10/r10_neighbor_scope.csv)*

### R10 · D and O at different stiffnesses

**Table 3. Simulated conditions passing out of 15 at 0.5 mm.** The unique columns apply the additional separation criteria to the selected mechanical winners while keeping the other 24 commands frozen.

| Design | D frozen | D retuned | D retuned unique | O frozen | O retuned | O retuned unique |
|---|---:|---:|---:|---:|---:|---:|
| B12 | 1 | 12 | 12 | 1 | 12 | 10 |
| C08 | 1 | 9 | 9 | 1 | 6 | 0 |
| D08 | 1 | 9 | 9 | 1 | 6 | 0 |
| A07 | 1 | 10 | 10 | 1 | 6 | 0 |
| C07 | 0 | 0 | 0 | 0 | 0 | 0 |

C07 scored one more raw shape than A07. Its original D and O commands exceeded the strict pinky gap limit by +0.964 and +1.013 mm, respectively, rounded. Neither passed after strict retuning at any stiffness. The two designs also differ in return assignment and ring leverage, so the results cannot isolate the effect of coupling. [R09 signed margins](../R09/r09_letter_matrix.csv)

All six strict A07 O passes also matched N. In a separate [check of saved D/O pairs](../R10/r10_joint_choices.csv), B12 had at least one jointly unique pair in 12/15 conditions. That check allowed a different choice among saved restart winners. Table 3 retains the original selection.

At the highest relative stiffness, E = 1.92, every retuned case failed across the three palm settings and four bands. Even at 5 mm the smallest worst spatial violation was +5.072 mm, rounded. The ring contact constraint was limiting in 21 of 30 strict searches at that stiffness, counting each design–letter–palm combination once. [Per-condition residuals](../R10/r10_DO_calibrated.csv)

![Figure 3. Simulated R10 frozen and retuned D and O passes per 15 conditions](../R10/r10_DO_comparison.png)

*Figure 3. Simulated R10 calibration. Bars use 0.5 mm and the rows report all four tolerances. The denominator counts stiffness settings. AI-assisted plot from [figures.py](../R10/figures.py) and [survival data](../R10/r10_DO_survival.csv).*

## Limitations and AI disclosure

- **Model fidelity.** The hand surface informed approximate endpoints. Roots, taper, tendon offsets, dorsal paths and palm coupling remain assumptions. The solver omits pressure equilibrium, axial stretch, torsion, slack, hysteresis and time-dependent recovery. Zero input restores the modeled rest curve by construction. Clean reopening requires a separate bench observation.
- **Inference.** Search budget, selected routings and assumed input bounds limit the claims about minimum actuation. The 15 parameter combinations carry no population probabilities. Selection and calibration used the evaluation grid. Counts describe in-sample performance. They cannot estimate the success rate of other castings.
- **Distinguishability.** Pad centers omit contact pressure and surface shape. The exploratory distance threshold has no measured perceptual basis. A command can lose credit through rule overlap even when the corresponding optimized poses are far apart. These comparisons supply no human confusion rates.
- **AI assistance.** The project records identify AI assistance with recovery, mathematical modeling, C++ and Python implementation, search and verification code, analysis, visualization and documentation. OpenAI ChatGPT/Codex organized this evidence file and the bench sheet from saved outputs. The figure links identify the plotting scripts. The student’s individual contributions, prompt log and exact code attribution should be documented from the original notebook. No human experimental observations have been supplied here.

## Physical validation protocol · [FILL FROM BENCH]

**Scope.** Compare the same 16 target letters under both configurations. Use the [paired recording sheet](BENCH_COMPARISON_SHEET.csv). Each B12 row precedes the corresponding A07 row. Record the actual trial order in the notes. Separate a manually posed hand from a tendon-driven result and distinguish passive release from powered reopening.

**Simulated predictions for this subset only.** B12 has 16/16 raw and 11/16 unique passes. A07 has 14/16 raw and 9/16 unique passes. The set excludes L and Y. The uniqueness flags still use the full A–Z neighbor pool. The differences in raw credit are K and R. The differences in unique credit are O and R.

### Paired recording procedure

1. **Document the setup.** Record hand identity, active drives, routing, status of the return lines, initial posture, trial order and any assistance. If the same hand retains its routing, identify the comparison as an approximation of the two designs. Preserve the original safety limits and emergency stop. Do not translate solver inputs into hardware commands.
2. **Preserve a reference.** Use matched views of the open hand, target and release. The [R08 bench notes](../R07/R08/README.md) specify a palm-normal view, a 90° side view and an end-on view along the forearm with a millimeter scale in the measurement plane. Link the original photo filenames. A single uncalibrated image cannot verify a 3D gap.
3. **Score each outcome separately.** Hide the simulation columns while scoring photos when possible. For achievement, mark Y only when the intended features are visible, and N for a documented miss. For distinction, name the comparison letter and describe the visible difference. For reopening, compare against that trial’s open reference after release and document help, residual curl or sticking. Leave unobserved or obscured outcomes as **[FILL FROM BENCH]** and record why in notes.
4. **Retain repeated attempts.** Duplicate a row for each additional attempt and label trial identity in notes. Preserve failures. Report Y counts over evaluated attempts separately for each outcome, plus missing counts. Compare the same letters across both designs. Do not treat multiple views of a single pose as independent attempts.

| Comparison | Feature to document in the paired images |
|---|---|
| D vs. O | Index extended for D. For O the index joins the middle, ring and pinky at the thumb. Record which contacts can be verified simultaneously. |
| O vs. N | Trace the outline of the opening and thumb position relative to the middle and ring fingers. An O that also fits N is the principal A07 overlap. |
| K vs. V | Record where the thumb lies between the spread fingers and its proximity to the side of the middle finger. |
| R vs. U vs. V | Record index–middle crossing, close alignment or spread. Use the second view to check apparent crossings. |
| M, N, S, T vs. X | Document the thumb slot or cover and whether the index forms a hook. |
| A, B, C, F, W | Record thumb side, finger extension, opening, thumb–index contact or thumb–pinky contact as appropriate. |

**Reading the sheet.** The first two simulation flags use the original command at E = palm = 1 and the strict 0.5 mm band. The calibration column contains the mechanical pass count out of 15 for D and O only. “N/A” means calibration was outside the experiment for that letter. The physical neighbor field records a named visual comparison. It cannot reproduce the all-command RMS test.

**Choosing the neighbor.** Use the same named comparison for both designs where possible. A geometric neighbor and a competing rule can differ. For example, the nearest A07 command to O was E, while O also passed the N rule. Only N appears on this sheet. Record O versus N as a targeted overlap check. If a required comparison photo is absent, leave that field unscored. [R10 nominal neighbor and rule records](../R10/r10_nearest.csv)

### Physical observations

| Item | B12 | A07 |
|---|---|---|
| Hand, active IDs, routing and return-line state | [FILL FROM BENCH] | [FILL FROM BENCH] |
| Trial order, starting posture and assistance | [FILL FROM BENCH] | [FILL FROM BENCH] |
| Photo references, scale and measurement uncertainty | [FILL FROM BENCH] | [FILL FROM BENCH] |
| Target achieved, Y / evaluated | [FILL FROM BENCH] | [FILL FROM BENCH] |
| Distinct from named neighbor, Y / evaluated | [FILL FROM BENCH] | [FILL FROM BENCH] |
| Reopened cleanly, Y / evaluated | [FILL FROM BENCH] | [FILL FROM BENCH] |
| D and O contacts, O/N distinction and R crossing | [FILL FROM BENCH] | [FILL FROM BENCH] |
| Missing, obscured or assisted observations | [FILL FROM BENCH] | [FILL FROM BENCH] |
| Differences from simulated predictions | [FILL FROM BENCH] | [FILL FROM BENCH] |

**Human participants.** This sheet records the device only. A study asking other people to identify letters by touch requires institutional review board approval before recruitment, the prototype risk assessment and informed consent. Minors require assent and written permission from a parent or legal guardian. Follow the approved privacy and consent procedures. [Society for Science human participant rules](https://www.societyforscience.org/isef/international-rules/human-participants/)

## References

**Project record index for verification.** The links preserve the chain from the saved outputs to the original methods. Keep the R07, R09 and R10 folders alongside FINAL_PAPER for the figures and source links to resolve.

| Evidence | Local record |
|---|---|
| Historical status and geometry provenance | [Research log](../RESEARCH-LOG.md) · [R07 geometric refinements](../R07/refine.csv) · [R08 methods and benchmark origin](../R07/R08/README.md) |
| R09 design definitions and raw outcomes | [Configurations](../R09/configurations.csv) · [Methods](../R09/README.md) · [Letter matrix](../R09/r09_letter_matrix.csv) · [Overlap tests](../R09/r09_overlap.csv) |
| R10 separation and calibration | [Methods](../R10/README.md) · [Per-letter results](../R10/r10_nearest.csv) · [Pad distances](../R10/r10_rms_nominal.csv) · [Calibration summary](../R10/r10_DO_survival.csv) |
| Reproducibility | [R09 file hashes and parameters](../R09/manifest.json) · [R10 file hashes and parameters](../R10/manifest.json) |

**Student authorship check.** Prepare the formal references directly from the sources personally consulted. Follow the [ISEF rules for all projects](https://www.societyforscience.org/isef/international-rules/rules-for-all-projects/) and retain the record of AI assistance.
