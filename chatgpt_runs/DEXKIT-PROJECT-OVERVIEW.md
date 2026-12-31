# DexKit tactile fingerspelling | Project overview and handoff

**Scope through R11_HW10** · Engineering research for ISEF · AI-assisted project record

[Current hand](#current-hand) · [Research history](#research-history) · [Model and scoring](#model-and-scoring) · [Earlier designs](#earlier-designs) · [R11 results](#r11-results) · [Next decisions](#next-decisions) · [File guide](#file-guide)

## The project in one minute

**The goal is to find the fewest independently controlled motors that can produce a useful set of distinguishable tactile fingerspelling poses on a soft robotic hand.** Success ultimately depends on whether the hand can form a pose, release it, move to the next pose and communicate the intended letter to a reader. The work so far addresses the first question in simulation and uses geometry to estimate how distinct the poses are.

Three results explain why the design recommendation changed.

| Study | Question | Simulated result | What that establishes |
|---|---|---|---|
| R09 | How few drives passed every static shape rule in the sampled designs? | Four eight-drive designs reached **24/24**. | These designs depended on ring and pinky flexion. Some poses met multiple rules. |
| R10 | How many of the saved commands were unique under a stricter test? | B12 led with **12/24**. A07 reached **11/24**. | Even complete raw coverage left many ambiguous shapes. Both designs use the now-banned IDs. |
| R11 | What survives with IDs 0 and 2 locked, roll offline and the original tendon functions retained? | **B and F** passed both tests with ten drives and with just **4 and 10**. | The model lacks a way to curl the ring and pinky far enough for the other targets. |

**My assessment.** The next useful question is how much the real ring and pinky move when other fingers pull. That observation could change the model and the design decision. I would keep the available hardware intact while checking it. The two-drive result identifies the smallest subset that preserves the current model’s two-letter coverage. It does not establish the motor count for a useful alphabet.

## Current hand

The latest hardware constraints supplied by the owner take precedence over the older design studies. The table describes controller IDs and intended functions. Physical assembly slot numbers use a different convention.

| Controller ID | Function | Current status reported by owner |
|---:|---|---|
| 0 | Pinky curl | **Permanently banned** |
| 1 | Thumb return | Available |
| 2 | Ring curl | **Permanently banned** |
| 3 | Index spacing | Available |
| 4 | Index curl | Available |
| 5 | Middle return | Available |
| 6 | Middle curl | Available |
| 7 | Index return | Available |
| 8 | Thumb curl | Available |
| 9 | Ring return | Available |
| 10 | Thumb sweep / opposition | Available |
| 11 | Pinky return | Available |
| 12 | Wrist roll | **Offline** |

R11 assumes separate tendons with their original functions. IDs 9 and 11 pull in the return direction. No surviving drive shares a ring or pinky flexor. A different physical routing would require a different model.

> **Keep the R11 CSV out of the live runner.** Its 0–1 numbers are dimensionless simulated pulls. The file includes failed attempts. The project has no verified mapping from these values to motor travel, force or speed. Zero in the solver means zero applied pull. The actual state of an unpowered tendon has not been measured.

### What I did and what I can verify

I organized the available project records, inspected local geometry, built and ran the simulation studies, compared motor subsets, checked the numerical results and prepared figures, logs, bench forms and judge-preparation material. I also documented an earlier reversible guide concept. Its physical performance remains unknown.

You reported conducting live bench tests. I did not operate the hand, observe those trials or collect sensor readings. The saved B12/A07 sheet still contains **32 planned rows and 160 unfilled observation fields**. The project folder therefore provides no measured success rate for those trials. This overview uses the existing records and adds no new simulation runs.

## Research history

### R01–R06 · Historical reports

The [research log](RESEARCH-LOG.md) preserves these reports. The original executable studies, complete trial data and matching R06 geometry were unavailable for reproduction. Their percentages use different experiments and denominators, so this history is kept separate from the later numerical comparisons.

| Revision | What the project explored | What carried forward |
|---|---|---|
| R01 | Approximate hand geometry, motor subsets and passive reopening | The resting thumb position could change the outcome. |
| R02 | Photo-scaled hand and forearm geometry | Where the foam bends along a finger appeared to matter. |
| R03 | Reusing dorsal drives for different bending profiles | Changing the role of a return tendon could affect both pose and recovery. |
| R04 | F and W scoring, thumb placement and photo measurement | A change to a scoring rule could change apparent coverage. The photo tool had synthetic checks only. |
| R05 | STEP-based geometry | The modeled distance between the thumb and pinky became a concern. |
| R06 | Continuous foam bending and attempts at X, K, F, W, D and O | D and O had no reported passes. The exact original misses and causes remain **[NOT YET ISOLATED]**. |

### R07–R11 · Work preserved in this workspace

| Revision | Work completed | Most useful finding |
|---|---|---|
| [R07](R07/refine.csv) | Recovered prior conversation material, inspected meshes and used an alternate STEP surface to estimate fingertip positions. Tested geometric reach separately from tendon mechanics. | The pinky limited the baseline D/O searches. With deliberately unrealistic extra freedom, D passed and O still missed by about 1.53 mm. |
| [R08](R07/R08/README.md) | Introduced distributed bending, modeled tendon leverage, palm coupling and denser interference checks. | The dense check initially rejected E, N, O, R and W. After reoptimization, design 246 reached 24/24 static and 20/26 fixed-axis targets. Search effort differed across counts. |
| [R09](R09/RESULTS.md) | Equalized search budgets for 96 designs across 12 to 1 hand motors. | Eight was the first sampled count to reach all raw static targets. D/O commands transferred poorly across stiffness settings. |
| [R10](R10/RESULTS.md) | Rescored ten finalists for distinctness and retuned D/O on five designs at each stiffness and tolerance. | Recalibration recovered many contacts. An O that made contact could still satisfy N. |
| [R11_HW10](R11_HW10/README.md) | Applied the owner’s motor restrictions and examined every remaining subset. | Under the direct routing assumption, the lost flexion functions limit coverage more than the total motor count does. |

**Geometry provenance.** R07 found a local two-solid STEP with an 83-face foam body and a separate wrist body. Its identity with the earlier reported 14-solid hand was unverified. The later solver uses approximate endpoints and assumed roots, taper and moment arms. It does not contain a measured reconstruction of every tendon, missing guide or dorsal route. R11’s D/O margins cannot be used to fill gaps in R06.

## Model and scoring

### How the simulated hand moves

The [C++ model](R09/r09.cpp) represents each digit as an initially curved strip. It calculates bending in two directions along the strip, then adds up the small changes in direction to locate the fingertip. A shared palm term moves the finger bases. The 96 final sampling stations describe a continuous curve without fixed anatomical joints.

The local bending law uses the following relationship.

```text
κ (1 + 1.8 h² ‖κ‖²) = 38 M / (E h⁴)
```

Here κ is the curvature vector, h is local half-depth, M is the modeled tendon moment and E is relative stiffness. Thicker sections resist bending more strongly. The constants are exploratory model choices. The casting’s elastic properties, friction, slack, compression, hysteresis, fatigue and recovery over time remain unmeasured. The model returns to its resting curve at zero input by construction.

### What a pass means

| Measure | What is counted |
|---|---|
| Raw static /24 | The intended handshape satisfies its own bend, spacing, contact, clearance and strain rules. J and Z are excluded. |
| Unique static /24 | A raw pass also matches no competing static rule and its five-pad signature is more than 5 mm RMS from every other A–Z attempt. Failed attempts and J/Z starts remain in the comparison. |
| Fixed /26 | The earlier upright-hand benchmark permits axial roll. G, H, P and Q lack the required orientations. J and Z lack the prescribed paths. R11 has roll offline. |
| Ideal mount /26 | R09 assumes exact tracking with roll, pitch, yaw and two translations. These five actuators are additional to the hand motors. |
| Mechanical survival /15 | Count of stiffness settings where a command satisfies the target. This is a sensitivity test with no probabilities assigned to the settings. |
| Physical performance and recognition | Actual pose, reopening, transitions and reader identification each require separate observations. All remain unverified in the saved record. |

**Two distances serve different purposes.** The strict contact test allows an absolute modeled pad gap of 0.5 mm. Gap equals the pad-center distance minus 18 mm. The exploratory 5 mm separation test compares whole handshapes using the square root of the mean squared 3D displacement of the five corresponding pads. At 3 mm instead of 5 mm, B12 and C08 tie at 12 unique targets. The cutoff has no measured tactile basis.

**Reading failures.** Positive signed residuals exceed a rule. A finger can miss a bend rule while its spatial margins pass. The CSV field `worst_mm_eq` combines weighted spatial, angle and strain residuals. Use `spatial_mm` for literal millimeters and `bend_margin_deg` for angles in R11.

### How the searches were checked

R09 used 12 differential-evolution starts per target, seeds 101–112, population 24 and 160 generations. Each search used 12 stations before a 96-station check of all final candidates. The dense check compares 49 × 49 distal points per digit pair. The 13 mm centerline clearance, 16 mm pad spacing and 0.45 strain proxy are screening assumptions. None establishes a physical safety limit.

The stiffness grid crosses five relative E values (0.52, 0.8, 1, 1.25, 1.92) with three palm stiffness multipliers (0.7, 1, 1.4). The nominal pair is (1, 1). Contact bands are 0.5, 1, 2 and 5 mm. Earlier studies used the same grid to select and evaluate commands, so these scores are in-sample.

## Earlier designs

### R09 · Why eight drives looked promising

The equal-budget sweep comprised 29,952 searches. A08, B08, C08 and D08 all used IDs **0, 2, 3, 4, 5, 6, 8, 10**. Each reached 24/24 static targets and 20/26 fixed targets. Their conditional 26/26 required the ideal mount, bringing the total to 13 actuators. No mount tracking or human reading test established that outcome physically.

![Simulated R09 raw coverage and efficiency by hand motor count](R09/r09_ratio_curves.png)

*Simulated R09 results. The left panel shows raw static coverage. The right panel shows the effect of changing the actuator denominator. [All leaders](R09/r09_winners.csv) · [All configurations](R09/r09_summary.csv)*

The apparent efficiency leader, H02, scored 7/24 raw with two drives. It assumed ID 8 could curl all five digits equally. The R11 two-drive design uses 4 and 10 with direct routing. These two designs have different mechanisms despite sharing a motor count.

### R10 · Which letters were actually separated in the model?

| Design | Raw /24 | Unique /24 | Unique letters at nominal stiffness |
|---|---:|---:|---|
| B12 | 24 | 12 | A B C D F M O R V W X Y |
| B09 | 24 | 10 | A B C D F M R V W Y |
| C08 | 24 | 11 | A B C D F L M R V W Y |
| D08 | 24 | 11 | A B C D F L R V W X Y |
| A07 | 21 | 11 | A B C D F L M V W X Y |
| C07 | 22 | 11 | A B C F L M R V W X Y |
| F06 | 19 | 9 | A B C F L M R V X |
| C05 | 16 | 7 | A B C F M W Y |
| F04 | 13 | 5 | A B C F L |
| H02 | 7 | 2 | B M |

*Simulated results from [R10 distinguishability](R10/r10_distinguishability.csv). See the [full distance matrices](R10/r10_rms_nominal.csv) and [nearest neighbors](R10/r10_nearest.csv).*

- **B12 vs. A07.** They share ten unique letters. Only B12 adds O and R in this comparison. Only A07 adds L. The designs also use different ring leverage assumptions, so the difference cannot be attributed solely to powered returns.
- **A07 vs. C07.** C07 shares middle and ring curl. It retained R where A07 retained D. C07 scored one more raw shape and tied on unique count, but never passed strict D or O after calibration.
- **H02.** Its N, S and T commands also passed X. C and X were close to failed L and O attempts. Removing failed neighbors from the comparison raised its score from 2 to 4.
- **Missing cues.** G/Q, H/U and K/P shared identical pad signatures within each pair. Orientation matters for them. I/J shared a starting signature and need motion to separate them.

### R10 · What calibration changed for D and O

D requires the middle, ring and pinky to approach the thumb simultaneously while the index stays extended. O adds the index to the contact set. R10 compared a single frozen input with commands independently optimized for each known stiffness pair and contact band. There were 600 matched comparisons and 7,200 searches.

| Design | D frozen → retuned | D retuned and unique | O frozen → retuned | O retuned and unique |
|---|---:|---:|---:|---:|
| B12 | 1 → 12 | 12 | 1 → 12 | 10 |
| C08 | 1 → 9 | 9 | 1 → 6 | 0 |
| D08 | 1 → 9 | 9 | 1 → 6 | 0 |
| A07 | 1 → 10 | 10 | 1 → 6 | 0 |
| C07 | 0 → 0 | 0 | 0 → 0 | 0 |

*Simulated counts out of 15 at 0.5 mm. The unique columns score the selected mechanical winners. [All bands](R10/r10_DO_survival.csv) · [Individual conditions](R10/r10_DO_calibrated.csv)*

![Simulated R10 comparison of frozen and retuned D and O inputs](R10/r10_DO_comparison.png)

*Simulated R10 results. The orange bars add the uniqueness test. All six passing A07 O poses also satisfied N.*

B12 had an alternative pair of saved D and O commands that made both unique in 12/15 conditions. That [secondary check](R10/r10_joint_choices.csv) changed the command selection. At E = 1.92 all five designs missed D and O even at 5 mm. E is a relative multiplier. No measurement establishes where the physical casting falls on that scale.

## R11 results

### Why the available ten drives produce fewer shapes than the earlier eight

The earlier eight-drive designs directly curled all five digits. The current ten-drive arrangement has five returns, three curls, index spacing and thumb sweep. Its only source of added forward bend for the ring and pinky is the small shared palm term. The return lines can reduce that bend.

At nominal stiffness the modeled upper bound is **0.024 × 2 = 0.048 radians** because only index and middle curl contribute to the long-finger palm load. Even at the softest grid setting the bound is about 0.132 radians. Every static target except B and F requires at least 0.7 radians of added bend in the ring or pinky. The calculation depends on the model’s particular palm coupling and its use of **added** bend relative to rest.

This explains why a larger search alone cannot recover the other targets under the same assumptions. A real hand with more passive curl, a different resting shape or stronger mechanical coupling could behave differently.

### What was searched

R11 screened **1,023 nonempty subsets** using the bend and thumb-position bounds plus targeted B/F searches. Of those subsets, 256 had raw B and F, 256 had B alone, and 511 had neither at nominal stiffness. The full A–Z optimization covered the initial configuration and every possible single deletion along the selected sequence, **55 configurations** in total. The combined search used 26,376 seeded optimizations.

The following sequence reached the raw coverage limit at every count. Several removal orders tie. The sequence describes simulated availability, with no instructions to remove physical motors.

| Hand drives | ID dropped | Remaining IDs | Raw /24 | Unique /24 | Unique targets |
|---:|---:|---|---:|---:|---|
| 10 | — | 1 3 4 5 6 7 8 9 10 11 | 2 | 2 | B F |
| 9 | 3 | 1 4 5 6 7 8 9 10 11 | 2 | 2 | B F |
| 8 | 11 | 1 4 5 6 7 8 9 10 | 2 | 2 | B F |
| 7 | 9 | 1 4 5 6 7 8 10 | 2 | 2 | B F |
| 6 | 5 | 1 4 6 7 8 10 | 2 | 2 | B F |
| 5 | 1 | 4 6 7 8 10 | 2 | 2 | B F |
| 4 | 7 | 4 6 8 10 | 2 | 2 | B F |
| 3 | 6 | 4 8 10 | 2 | 2 | B F |
| 2 | 8 | 4 10 | 2 | 2 | B F |
| 1 | 4 | 10 | 1 | 0 | None |

*Simulated nominal results. All other targets failed uniqueness. [Selected stages](R11_HW10/hw10_summary.csv) · [All drop candidates](R11_HW10/hw10_drop_trials.csv) · [Subset screen](R11_HW10/subset_screen.csv)*

**A tie in nominal coverage hides a difference in robustness.** From the saved [letter matrix](R11_HW10/hw10_letter_matrix.csv), the selected ten-drive B passed mechanically in 9/15 settings and F in 3/15. Both passed in the same 3/15 settings. With only IDs 4 and 10, B still passed in 9/15 but F and the pair passed in 2/15. These are intersections of the recorded pass flags for fixed inputs, with no new optimization.

### What went wrong and how it was handled

| Observation | Interpretation |
|---|---|
| Ten-drive D exceeded the ring contact limit by **+38.687 mm**. O exceeded it by **+38.686 mm**. | These are the selected nominal attempts’ signed spatial residuals, rounded. Both also missed bend and clearance checks. |
| Ten-drive W exceeded the pinky contact limit by **+27.179 mm**. | W isolates the requirement to bring the pinky toward the thumb while the other long fingers stay extended. |
| An early F passed despite a large backward pinky bend. | The extension test imposes an upper bound only. R11 preferred passing alternatives with less backward bend. The selected passes have no negative net added bend. |
| The initial two-drive F lay **1.984 mm** from a failed V attempt. | A saved alternative from seed 111 moved its nearest neighbor to A at **7.368 mm**. F then earned unique credit. |
| The selected one-drive B lay **0.623 mm** from failed G. | Of 10,001 sweep settings checked separately, 2,713 passed B mechanically and none cleared the 5 mm separation test against all frozen neighbors. |

The one-drive example exposes a limitation of the metric. A failed command that a user might never present can still disqualify a successful pose. Future comparisons should retain the original score for continuity and separately show separation among the letters actually offered. A reader’s confusion matrix remains a different measurement.

## Next decisions

### What I recommend now

**Keep IDs 0 and 2 banned and roll offline. Preserve the existing hardware.** Before pursuing another motor-count sweep, compare the model with evidence from the current hand. The most informative comparison is F versus W. Both require thumb contact, but they depend on different fingers.

| Evidence to collect or review | Question it answers | How it would change the next step |
|---|---|---|
| Same-view rest, B and release images | Does the posture start and end where the model assumes? | Residual curl or sticking would make reopening a separate design constraint. |
| F and W views showing the thumb and all long fingers | Does the index reach the thumb? Can the pinky approach it with its curl drive unavailable? | Repeatable W would challenge the model’s passive-bend bound and justify revisiting coupling or the resting shape. |
| D and O views with the ring and pinky visible | Which pads approach the thumb at the same time? Is the index extended for D? | A smaller observed shortfall would motivate revising the geometry before changing routes. |
| The actual active IDs, tendon assignments and any manual assistance for each trial | Does the physical setup match the simulated configuration? | Label assisted poses and different routings separately. They answer different engineering questions. |

The earlier [B12/A07 bench sheet](FINAL_PAPER/BENCH_COMPARISON_SHEET.csv) is a historical comparison. Both configurations require 0 and 2. Label evidence collected under the current restriction **R11_HW10** with its actual active IDs. Keep any earlier observations under the configuration that produced them.

For each observation preserve the trial ID, target letter, hand identity, photo filenames, visible contacts, named comparison letter, release result and any assistance. The earlier protocol uses palm-normal, side and end-on views with a scale in the measurement plane. A single photograph cannot establish a 3D RMS distance. Record missing evidence as **[FILL FROM BENCH]**.

### Where the research could go next

1. **If ring and pinky motion exceeds the prediction**, fit the resting shape and passive coupling to measured observations. Check the revised model on separate trials that were excluded from fitting.
2. **If the motion stays small**, the next design question is how to provide forward curl while respecting the banned IDs. A shared flexor or a reassigned return is a possible future simulation. R11 did not evaluate either change. A gain in curl could also impair reopening or independent finger control.
3. **If poses become repeatable**, measure transitions and distinguishability before making recognition claims. Any study asking other people to identify letters by touch requires prior review under the [ISEF human participant rules](https://www.societyforscience.org/isef/international-rules/human-participants/). No reader study is documented here.

## File guide

All links are relative to the project root. Keep this file beside the research folders so its figures and source links continue to work.

| Need | Start here |
|---|---|
| Project chronology through R10 and recovery record | [Research log](RESEARCH-LOG.md) · [Recovered conversation](R07/recovery/thread.json) |
| Geometry and early design experiments | [R07 model](R07/model.py) · [R08 methods](R07/R08/README.md) · [Checked candidates](R07/R08/checked-leaders.csv) |
| Historical visual proposals | [Design guide](R07/guide/DexKit-guide.pdf) · [Reversible guide concept](R07/guide/Retrofit.pdf). These predate the current motor restrictions. |
| Equal-budget study | [R09 methods](R09/README.md) · [Design definitions](R09/configurations.csv) · [Per-letter scores](R09/r09_letter_matrix.csv) · [Validation](R09/validation.log) |
| Separation and calibration | [R10 methods](R10/README.md) · [Summary](R10/RESULTS.md) · [D/O failures](R10/r10_DO_failures.csv) · [Validation](R10/validation.log) |
| Current restricted hand | [R11 methods](R11_HW10/README.md) · [Model wrapper](R11_HW10/hw.cpp) · [Selection logic](R11_HW10/run.py) · [Failures](R11_HW10/hw10_failures.csv) · [Verification](R11_HW10/validation.log) |
| Numerical inputs for offline analysis only | [R11 model vectors](R11_HW10/hw10_commands_AZ.csv). All 260 rows include simulation warnings. |
| Science fair preparation | [Evidence and paper outline](FINAL_PAPER/ISEF_RESEARCH_PAPER_DRAFT.md) · [Judge questions](FINAL_PAPER/JUDGE_PREP_QA.md). These cover the earlier R10 comparison. |

**Record check.** The saved files matched all 33 entries in the [R09 manifest](R09/manifest.json), 40 in [R10](R10/manifest.json) and 47 in [R11](R11_HW10/manifest.json) when this overview was prepared. That verifies file integrity. Physical accuracy, hardware safety and tactile recognition remain open questions.

**Bottom line.** The strongest finding so far is that the functions available to the hand determine what reducing motor count costs. R11 isolates the consequence of losing two specific curl functions. Whether the real foam supplies more motion than the model allows is the most useful uncertainty to resolve next.
