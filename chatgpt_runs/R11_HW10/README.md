# R11_HW10 | Continuous-foam subset study

**Offline simulation only. No hardware replay.** The requested CSV contains dimensionless inputs to a static model. There is no measured transformation to safe motor position, travel, tension or speed. Zero is zero modeled pull. The file includes infeasible search results, some with simultaneous opposing pulls or values at the optimization bound. A PASS does not establish safe actuation, real contact or recognition. Even the inherited extended-finger test has only an upper bend limit. It can admit highly negative bends.

## Reading the results

- [Nested order](hw10_summary.csv) lists enabled IDs, the current deletion, and exact passing and failing letters for each stage. Many orders tie on coverage. [Drop candidates](hw10_drop_trials.csv) includes the initial mask and every immediate alternative along the selected path.
- [Offline normalized inputs](hw10_commands_AZ.csv) contains 260 rows. Active IDs are separated by spaces. All ten u columns refer to controller IDs. Inactive values are zero. No columns for banned 0 and 2 or offline 12 are exported. The internal audit retains u0 and u2 to verify exact zero. No inference about assembly slots or live controller state.
- [Selected A–Z diagnostics](hw10_letter_matrix.csv) and [failures](hw10_failures.csv) include seed, pad positions, nearest letter, true signed spatial margin in mm, bend in degrees, strain and mixed-unit objective. Positive residuals fail. A negative spatial residual can accompany a failed bend. worst_mm_eq is the maximum of spatial mm, 15 times bend residual in radians and 50 times strain residual. It is a weighted score. contact_abs_mm = −1 denotes no contact test. R10 separation requires strictly more than 5 mm. A zero separation margin fails. J/Z are failed trajectories with attempted starts only. The fixed-path deficits are +35 and +25 mm under the prior stationary-base convention. G/H and P/Q also lack the required orientations. The static denominator omits J/Z.
- [Every attempted drop](hw10_all_letters.csv), [subset screen](subset_screen.csv) and [validation](validation.log) trace the results. Mask bits run from least to most significant in the order 1,3,4,5,6,7,8,9,10,11. source_mask identifies any smaller set supplying a passing solution. The grid bitmap follows E = 0.52, 0.8, 1, 1.25, 1.92, each with palm stiffness 0.7, 1, 1.4. Support counts are frozen replays of a single input out of 15. These scenarios have no assigned probability.

## Mechanics and coverage bound

Unchanged R09 simulator and R10 separation routines, copied locally. B12 direct routing is retained, with ring and pinky flexion removed. Their returns 9 and 11 can only extend. No motor is repurposed or coupled. The allowed inputs are bounded to [0,1] in the optimizer. Wrist roll is absent. Nominal E and palm multipliers equal one. All contact tests use 0.5 mm.

Only index and middle pull contribute to the long-finger palm load. The greatest nominal added ring or pinky bend is 0.024 × 2 = 0.048 radians. Return inputs can only reduce it. Even at the softest grid point the bound is 0.048/(0.52 × 0.7), below 0.7 radians. Every shape other than B and F requires at least that much added bend in ring or pinky. This bound is specific to the inherited geometry and added-bend rules.

B's thumb region requires z ≥ −32 mm. Without 10 the nominal thumb stays at z = −64.56 mm. F requires index curl, impossible without 4. It also requires a thumb–index center distance of at most 18.5 mm. Without 10 the minimum lateral separation is 22.808 mm. The index tangent's in-plane norm is invariant under planar bending. With zero spacing input its integrated z is −41.752 mm. The spacing input adds only positive side rotation, bounded at 1.719 rad by summing unhardened lateral moments and the base term. The initial side angle is between −0.24 and 0 and the tangent z component is negative. Until zero rotation the z projection increases, and from zero through this bound the sine stays nonnegative and the cosine is at most one. Thus the zero-spacing case gives the minimum z. See verify_export.py for the discrete sum.

Consequently, at nominal stiffness the 1,023 masks need only 512 B and 256 F searches at the subset level. All 768 tasks found passes directly. The 256 masks containing 4 and 10 reach both, 256 containing 10 alone among those two reach B, and 511 lack 10. Separately, the full A–Z search covers all 55 immediate-drop candidates, including structurally excluded targets. The selected path reaches the raw upper bound at every count. This certifies raw coverage for this model only. The first eight drops can be permuted without losing nominal raw coverage.

## Selection and reproduction

R09 differential evolution uses seeds 101–112 per task, 24 individuals and 160 generations. Coarse 12-station trials precede 96-station scoring of all final individuals with 49 × 49 distal samples per pair. The full-letter baseline retains the R09 choice by violation, grid support, nominal signed score, then seed. nNN_poses.csv preserves those original winners. Separate seed records retain the candidate inputs and margins.

For B and F, solutions from contained subsets can transfer unchanged with extra inputs at zero. Rank passing witnesses by least backwards total bend on any digit, greatest grid support, smallest peak input, input sum, signed score, mask and seed. Compare the pooled and original choices on the full command set. If a preferred passing witness is within 5 mm of a neighbor, also consider the successful restarts of that same mask for that target. Keep all failed commands fixed. The preliminary results without this fallback are in initial_summary.csv. R10 unique credit requires no competing static rule and more than 5 mm RMS displacement across five corresponding pads from each of the other 25 commands, including failed attempts and J/Z starts. Rank drops by unique count, raw count, best nested raw counts from subset dynamic programming, least backward bend across passes, most supporting grid cells, smaller peak and total input, then lower mask. This tie-break is a simulation preference only. The exported selection avoids negative net added bend on all passing poses.

To reproduce in a clean offline directory copy model.hpp, separation.py, hw.cpp, run.py and verify_export.py. The driver reuses completed stage files when present. No device libraries or hardware access are used.

```sh
clang++ -std=c++17 -O3 -pthread hw.cpp -o hw
nice -n 12 python3 -B run.py > sweep.log 2>&1
nice -n 12 python3 -B verify_export.py > validation.log
# Optional independent low-count diagnostic, also copy refine.cpp and refine.py
clang++ -std=c++17 -O3 refine.cpp -o refine
nice -n 12 ./refine
python3 -B refine.py > refine.log
```

AI-assisted model reuse, implementation and analysis. Physical pose fidelity, passive recovery, actual hardware limits and human recognition are unmeasured in R11.

## Results and separation sensitivity

Stages 10 through 2 each retained B and F on both measures. At two drives the first F missed separation, only 1.984 mm from the failed V. Selecting saved seed 111 instead moved the nearest neighbor to A at 7.368 mm. The separate 400 × 401 grid for F found 366 isolated poses among 1,175 mechanical passes. That grid is diagnostic only.

At one drive ID 10 retained B mechanically. It did not retain a unique pose. The selected B was 0.623 mm from the failed G command. An independent 10,001-point ID 10 grid returned 2,713 mechanical B passes, none farther than 5 mm from every frozen neighbor. The best nearest distance was 4.360 mm. This is a finite search with those neighbors fixed. Different failed attempts can change the uniqueness score. See refine_diagnostics.csv. The initial verification assumption that all raw passes would be unique failed. The final verifier checks each distance and count against actual poses independently.
