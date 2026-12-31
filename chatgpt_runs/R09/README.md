# R09 | DexKit hand motor efficiency

AI-assisted simulation of a tendon-driven foam hand. Counts refer to mechanical pose criteria. Physical accuracy, reopening reliability and human tactile recognition remain unmeasured. The target vocabulary and geometry are inherited hypotheses from the local R08 study. The only repository information used here is the controller mapping supplied in the request. All computations are offline.

## Reading the files

* **RESULTS.md** contains the strict winners, ratios and contact sensitivity. **r09_letter_coverage.png** compares every strict leader across the alphabet. **r09_overlap.csv** applies each static rule to every nominal selected input to detect overlapping criteria. It measures rule overlap only.

* **r09_ratio_curves.png** and **.pdf** show nominal curves. The left panel compares static coverage across four contact tolerances. The right panel compares the four efficiency denominators at 0.5 mm.
* **r09_summary.csv** has one row for each of 96 configurations at each of four bands. **r09_leaders.csv** includes the first three at each count and all nondominated choices. **r09_winners.csv** has just rank 1. **r09_frontier.csv** contains the global Pareto set. Filter tol_mm before comparing.
* **r09_letter_matrix.csv** gives A–Z outcomes for each configuration and band. **r09_failures.csv** includes every failed fixed-axis case. The full-mount failures are a subset. **r09_DO.csv** tracks D and O through all four thresholds for each selected command.
* **r09_starts.csv** contains one dense finalist per restart. **r09_commands.csv** identifies the single frozen vector used across tolerances. Inputs u0 through u11 are normalized model variables, unsuitable as servo commands. T I M R P denote thumb through pinky. XYZ are model millimeters, bend is added rotation in radians.
* **r09_grid.csv** contains raw residuals and signed pad gaps at each replay. **r09_replays.csv.gz** supplies the four threshold scores per cell for every restart, including rejected ones. Join using config, letter, seed, E, palm. The 'selected' flag denotes the frozen command. **r09_mount.csv** supplies waypoint and orientation assumptions. Experiment ID is R09 / configuration / letter / seed / E / palm / tolerance.
* **configurations.csv** specifies every active subset, ring and pinky coefficients, assignments and shared flexors. **r09_regression.csv** compares all family A selected commands against the unmodified R08 dense mechanics. **validation.log** records arithmetic and completeness checks.

## Reproduce

Run inside R09 using Python 3.11 and a C++17 compiler with thread support. The sweep and CSV analysis use the standard libraries. The chart uses Matplotlib. An optional check reads the original local sibling file ../R07/R08/dense.cpp. The study can run without that check. Run the commands individually, in order.

```sh
python3 configs.py
clang++ -std=c++17 -O3 -pthread -Wall -Wextra r09.cpp -o r09
./r09 2> sweep.log
python3 analyze.py --unit-cost 1
python3 -m pip install --target ./plot_lib matplotlib==3.11.2
PYTHONPATH=./plot_lib python3 chart.py
PYTHONPATH=./plot_lib python3 coverage.py
clang++ -std=c++17 -O3 -pthread overlap.cpp -o overlap
./overlap
python3 results.py
clang++ -std=c++17 -O3 -pthread compare_r08.cpp -o compare_r08
./compare_r08
python3 validate.py > validation.log
```

UNIT_COST = 1 is a placeholder in arbitrary units. Change the argument to rebuild estimated_motor_cost = n × UNIT_COST. The hand cost excludes arm and wrist actuators. Both ID masks and driver columns are provided so that equal-count designs can be distinguished.

The regression harness includes the original solver entry point under a different name. Some compilers warn that the renamed legacy entry function lacks a return. Only the R08 mechanics function is called. For an independent archive, the production sweep and aggregation have no dependency on R08. The optional regression expects the local sibling file. If that file is unavailable, validate.py can use the packaged regression table.

A preliminary run found five duplicate effective layouts, caused by orders that led to the same active routes. The production schedule replaced those subsets before ranking. The two complete runs matched exactly on 28,392 seed outputs over all 91 unchanged configurations. The pilot remains in the local pilot directory and contributes zero votes or extra starts to production results. The portable package includes the production data and pilot configuration list. Validation checks the pilot only if its raw starts are present.

## Mechanics and design space

R09 reuses the distributed curvature equations and endpoint assumptions of R08 final.cpp and dense.cpp. Each ray starts with a shared palm-load term and an approximate 35 mm compliant base. For local half-depth h and normalized moment vector M, solve κ(1 + 1.8 h²‖κ‖²) = 38 M / (E h⁴) by four Newton updates. The tendon flex arm is 5(1−0.16s) mm at normalized arc fraction s. Return arm is 1+6s mm. Flex and return share an exp(−0.12s) transmission factor and thumb multiplier 1.45. Lateral arm is 4.8(1−0.45s) mm times the routing weight. Index outward bias is 0.24s rad. The pinky contributes an extra 0.56 times its pull divided by E and palm stiffness to its base bend. Continuous integration uses midpoint tangent rotations, with no anatomical hinges.

**A08 is design 246**, A07 is 206. A adds progressive middle return 5 at eight hand motors, cup 11 at nine, ring inward 9 at ten, then index and thumb returns. The activation order is explicit in configs.py. All configurations use the same mechanical law. B prioritizes returns. C couples middle to ring when ring is absent. D can link ring and pinky. E prioritizes cup before middle return. F can link pinky to middle and ring. G can group all four long digits. H can group all five digits. A driver of −1 means no flex input. A repeated ID imposes equal normalized pull on the listed digits and contributes each digit’s pull to palm load. This idealization assumes a suitable transmission and sufficient shared torque. It is optimistic for reduced counts. IDs 9 and 11 can provide ring and pinky extension, or provide ring inward pull and a linked ring/pinky cup respectively. Drivers and assignments are hypotheses, not measured tendon paths.

## Equal search budget

Each of 12 counts gets eight distinct designs. The primary run has 96 × 26 × 12 = 29,952 searches. Each uses MT19937 seeds 101 through 112, 24 members (one zero command and 23 uniform draws), and 160 generations of best/1 differential evolution, crossover 0.72, difference weight 0.75 and additive noise decreasing from ±0.04. Inputs are clipped to [0,1]. Each search makes 3,864 evaluations using 12 stations and a conservative 13.65 mm collision surrogate on seven distal samples per digit. Then all 24 population survivors receive 96-station evaluation using a 13 mm limit across every 49 × 49 distal sample pair for all ten digit pairs. Closest signed worst margin wins per seed. Every saved finalist receives the same dense replay on all 15 grid cells at each band. Initial surrogate and dense thresholds are identical across counts. Search is finite and does not prove impossibility or global minimality.

Every seed is optimized at E = palm = 1, tolerance 0.5 mm. For each letter, select the smallest positive violation first (zero for all passing poses), then the most strict passing conditions, then the lowest nominal signed residual and lowest seed. Hold that command fixed across thresholds and materials. This uses the grid for selection, so reported robustness is in-sample. E = 0.52, 0.8, 1, 1.25, 1.92. Palm stiffness multiplier = 0.7, 1, 1.4, with compliance proportional to its reciprocal. Sensitivity points are equally weighted. They have no assigned probabilities. A robustness cell is one letter at one E and palm setting using fixed input. robust_cells uses the ideal mounted scope out of 390. Fixed and shape-only counts have explicit denominators 390 and 360. These totals include any passing cells even when nominal pose fails.

## Scores, signs and ratios

Signed residuals use actual minus upper bound or lower bound minus actual. Positive values fail, zero is on the limit, negative values pass. signed_spatial_mm is the worst literal geometry residual. A passing spatial margin may accompany a failed bend or strain proxy. angular_margin_deg and strain_margin preserve native units. signed_worst_mm_eq is the maximum after applying R08 weights of 15 mm-equivalent/rad and 50 mm-equivalent/unit strain. This weighted score is not physical travel. The search minimizes the squared positive maximum plus 0.03 times the sum of squared positive residuals. Feasible candidates maximize slack. closest_* reports the best margin among all twelve saved starts at each band. It can differ from the fixed command used for the curves. For fixed-axis misses read the separate angular or longitudinal margin and fixed_worst_mm_eq.

Pad gap = center separation minus 18 mm. Negative indicates modeled overlap. Absolute near-contact targets are A and F (index), E (middle), W (pinky), D (middle, ring and pinky), O (all four). The same 0.5, 1, 2 or 5 mm band applies to every such target, including all required pairs simultaneously. Other letter-specific opening and regional distances are unchanged. The original_R08 columns rescore the same commands at A 8, E 7, F/W 5 and D/O 0.5 mm. r09_grid.csv uses −1 in contact_abs_mm when a letter lacks a near-contact test. Strain proxy ≤0.45, pad center separation ≥16 mm, distal clearance ≥13 mm. The exact A–Z bending, spread, crossing and thumb rules are in shapes and assess in r09.cpp. No solver safety limits are inferred from these thresholds.

shape24 omits J/Z and credits static finger shapes without axis tests. fixed26 includes separate axial roll ID 12 and holds the base upright. G/H require a horizontal axis, P/Q a downward axis with an assumed 10° tolerance. Rotation about the forearm preserves its longitudinal direction. Fixed-axis J/Z use R08 held I-like and pointing start shapes and a 5 mm path tolerance. The required peak axial displacements are 40 mm for J and 30 mm for Z, giving lower bounds of 35 and 25 mm outside tolerance. The time-varying flex strategy is untested.

full26_with_mount uses an ideal stage adding four independently actuated axes to n hand motors and one roll motor. Yaw −90° about Y sends +X to +Z for G/H, pitch 180° about Z sends +X to −X for P/Q. The longitudinal X and transverse Z slides follow the R08 piecewise linear J and Z paths in r09_mount.csv. These are assigned target motions under exact tracking. Full credit is conditional on the underlying hand pose and those four added axes. The motion check covers only prescribed orientation and waypoint geometry. It does not simulate mount torque, speed, mechanical reach or contact with a reader. Total n+5 describes this particular mount design. It is not a lower bound on arm DOFs.

Ranking at each count and tolerance maximizes shape24, full26_with_mount, fixed26, robust_cells, then fixed robustness, breaking remaining ties by ID. Pareto dominance minimizes n and maximizes all three coverage counts and robust_cells, with at least one strict improvement. Each gain is relative to the previous count's winner at the same tolerance, so switches in routing may contribute. The one-motor gain is blank. A one-motor advantage in the ratio can coexist with low absolute coverage. No pass count establishes distinct recognition, safe force, return or transition success. Material calibration, actual tendon geometry, pulley routing, twist, slack, fatigue and pressure contact are unresolved.
