# R10 | Reproduction and scoring

This AI-assisted simulation reuses the R09 distributed foam solver and the ten requested R09 command sets. All inputs are local. The calculations use the controller ID convention supplied for the hand. The recorded loads are normalized solver variables. No hardware or human recognition data enter these results.

## Reproducing the run

Work in the R10 directory. The archive includes the R09 simulation source snapshot, routing table and filtered inputs required for a standalone run. Python 3.11 or later, C++17 with threads and Matplotlib are sufficient. The original run used Apple clang 17 and Matplotlib 3.11.2. Commands below are in run order.

```sh
python3 parameterize.py
clang++ -std=c++17 -O3 -pthread -Wall -Wextra r10.cpp -o r10
./r10 2> sweep.log
python3 separation.py
python3 calibration.py
python3 joint_check.py
PYTHONPATH=../R09/plot_lib python3 -B figures.py
python3 verify.py > validation.log
```

On another computer install Matplotlib 3.11.2 in the active environment and use `python3 figures.py`. The plot script stores its cache in R10. Optional `python3 prepare.py` before the first command refreshes the snapshots from the original local ../R09 folder. Run it only to rebuild the input extract. The verification script checks the original file hashes when the sibling R09 directory is available. The packaged inputs are sufficient for numerical checks.

## Two experiments

**R10-1, distinguishability.** For B12, B09, C08, D08, A07, C07, F06, C05, F04 and H02, replay each original R09 A–Z command with 96 stations and full distal clearance checks. Score the original strict contact band at 0.5 mm. Nominal results use E = palm = 1. The other 14 combinations are sensitivity runs with those same commands. The original command vectors are held fixed for this experiment. The calibration experiment below has its own results.

Each signature contains the 3D centers of the thumb, index, middle, ring and pinky pads, in that order, in a common wrist frame. For targets a and b the distance in mm is

    d(a,b) = sqrt( sum over five pads j of ||p(a,j) − p(b,j)||² / 5 ).

This is RMS Euclidean distance per corresponding pad. There is no extra division by three, rigid registration, permutation or scale fitting. Compare all 25 other target commands in that configuration at the same stiffness, including failed targets and the J/Z start poses. This is deliberately conservative. A target can be rejected by proximity to a failed neighbor. E_scale in the matrix identifies the material multiplier, while the E column denotes the letter.

* raw_shape24 counts R09 static rule passes. J and Z are trajectory starts, excluded from the static denominator. raw_fixed26 also excludes G, H, P and Q under the R09 upright mount and axial roll model.
* exclusive_rule24 counts raw poses that satisfy only their intended rule among all 24 static tests. The comparison is directed. If A also matches B, A loses exclusivity. B is checked using B's own command. overlap_count counts directed extra static matches from raw passing static poses. overlapping_poses counts affected poses once each. overlap_pairs_undirected collapses reciprocal cases.
* rms_separated24 counts raw targets whose nearest other A–Z signature is farther than 5 mm. This separately reports the distance-only criterion.
* unique_shape24 requires both an exclusive rule pass and d_min > 5 mm. unique_fixed26 additionally requires fixed-axis eligibility. These columns measure simulated uniqueness among the selected commands. They cannot establish how many distinguishable poses a different controller might find. Alternate comparison scopes in unique_vs_static_only24 and unique_vs_fixed_only26 restrict the RMS neighbor pool while retaining static exclusivity.
* The user specified no perceptual threshold. The 5 mm RMS cutoff is an exploratory design assumption, separate from the 0.5 mm pad-contact band. Sensitivity includes 0, 1, 2, 3, 5, 7.5, 10 and 15 mm. Equality fails the strict separation rule. The separation deficit is cutoff minus nearest distance.
* G/Q, H/U and K/P rely on orientation in the R09 rubric. I/J rely on motion. All four pairs share the same underlying hand criterion within each pair. The missing-cue-only flag additionally requires both base shapes to pass and exact coordinate identity. It describes that pair alone. Other rule overlaps can remain. Z also requires a trajectory, with no forced identical static partner. Axial roll cannot supply all of the R09 axis changes or prescribed longitudinal paths. Fixed failure margins inherit the 10° axis and 5 mm trajectory tolerances from R09.

**R10-2, per-condition calibration.** B12, C08, D08, A07 and C07 × D and O × E in {0.52, 0.8, 1, 1.25, 1.92} × palm in {0.7, 1, 1.4} × contact tolerances in {0.5, 1, 2, 5} mm give 600 cells. E and palm are relative stiffness factors, with compliance varying inversely. The grid is a stress test, not a distribution of actual foam. Frozen inputs are the saved R09 commands for all 15 cells and all four bands. Calibrated inputs are reoptimized independently for every cell, including each tolerance. The solver assumes exact knowledge of that cell and evaluates the result there. This estimates achievable in-model tuning under known parameters. It is an in-sample comparison.

Each cell has 12 independent restart runs with shared seed labels 101–112. There are 24 individuals, a zero vector and 23 uniformly initialized vectors, 160 generations, crossover 0.72, weight 0.75 and linearly decaying noise. The R09 search uses 12-station trial evaluations, a seven-sample per digit clearance surrogate of 13.65 mm, and 3,864 objective evaluations per restart. Every terminal population member gets a 96-station dense evaluation with the full 49 × 49 distal sample pairs across each of ten digit pairs. Every saved result uses the 13 mm dense threshold. The minimum worst signed residual wins within each restart and then across the 12 starts, with seed order breaking ties. Only the matching tolerance contributes to each headline result. A separate field checks for any passing command from a stricter band. The same commands and inputs as R09 reproduce all 120 strict nominal seed winners. Search is finite and a miss leaves open other feasible commands.

D requires middle, ring and pinky contact with an extended index. O requires all four long pads near the thumb. Signed gap = center distance − 18 mm. Negative gap means idealized pad overlap. Absolute gap minus tolerance is the contact residual. Pad spacing, bends and strain retain the R09 limits. A positive worst residual fails. Zero passes. Negative values give slack. Policy fields ending in signed_worst_mm report the largest true spatial residual including contact. worst_mm_eq uses max(spatial mm, 15 × angle residual in radians, 50 × strain residual). A failed angle or strain can coexist with spatial slack. Native degree and strain margins are separate. Solver and matrix outputs retain floating point precision.

For the supplemental calibrated uniqueness count, replace D and O with their own best retuned commands at that cell and keep the other 24 frozen. Check the entire A–Z signature set again and apply the same band to all absolute contact tests in the cross-rule check. The RMS cutoff stays at 5 mm. In r10_joint_choices.csv, all 144 combinations of the 12 saved D and 12 saved O restart winners are checked per cell. This diagnostic asks whether a different pair already in the search could make both unique. It changes neither the primary calibrated counts nor the original R09 ranking.

## Output guide

| File | Contents |
|---|---|
| RESULTS.md | Nominal rankings, stiffness sensitivity and interpretation |
| r10_distinguishability.csv | Ten nominal summaries, exact nearest ties, overlap counts and surviving letters |
| r10_rms_nominal.csv, r10_rms_matrix.csv | Full 26 × 26 matrices for ten designs at nominal and across all 15 conditions |
| r10_nearest.csv | Tied neighbors, spatial, angle, strain and separation margins, exclusive and fixed pass flags for each pose |
| r10_missing_cues.csv | Which zero-distance pairs additionally pass both handshape tests |
| r10_separation_sensitivity.csv, r10_scores_by_stiffness.csv | Cutoff dependence and all 150 configuration/material comparisons |
| r10_DO_calibrated.csv | All 600 policy comparisons, binding constraints, seed counts, pad gaps, normalized controls and calibrated uniqueness |
| r10_DO_survival.csv, r10_DO_failures.csv | Forty summaries and every failed frozen or calibrated policy case |
| r10_joint_choices.csv | Same-budget D/O alternative pair check, including seed witnesses |
| r10_attempts.csv, r10_finalists.csv | 7,800 policy and restart records plus all 172,800 dense terminal population residuals |
| r10_signatures.csv | 3,900 frozen pose replays before separation filtering |
| r10_DO_comparison.png, r10_raw_vs_unique.png | Both figures also supplied as vector PDFs |
| inputs/, configurations.csv, model.hpp | R09 extract, route definitions and parameterized mechanics |
| sweep.log, validation.log, manifest.json | Completion log, numerical checks and file hashes |

The R09 model uses distributed curvature, relative forces, estimated tendon leverage and an approximate compliant palm. It lacks measured material parameters, pressure contact, dynamic release and sensor noise. Finger-pad signatures omit orientation, local shape and contact force. Human tactile confusion and physical calibration performance remain unknown.
