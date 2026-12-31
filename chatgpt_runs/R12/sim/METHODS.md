# R12 simulation and interpretation

**All outputs here are model predictions.** The physical servos are the same twelve Feetech HLS3620-C002 units on each side of the comparison. Model inputs are dimensionless unit pulls, with no calibrated torque, ticks, spool radius or pull length. Never feed these rows to a runner. No hardware I/O occurs in this experiment.

## Experiments

| Model | Meaning | Nominal raw /24 | Exclusive /24 | Frozen /360 | Retuned /360 |
|---|---|---:|---:|---:|---:|
| OLD10 | Reconstructed old functions, 0 and 2 locked | 17 | 12 | 91 | 216 |
| NEW10 | All proposed changes, 0 and 2 locked | 23 | 13 | 96 | 276 |
| OLD12 | Old functions plus assumed returns on 0 and 2 | 19 | 11 | 108 | 241 |
| NEW12 | Proposed 6 + 6, including the two hypothetical pulls | 23 | 13 | 94 | 276 |
| NO_CUP10 | NEW10 with added cup gain zero | 22 | 11 | 65 | — |
| HIGH_CUP10 | NEW10 with twice the added cup gain | 23 | 13 | 98 | — |

[Summary](summary.csv) and [24-letter results](comparison.csv) are generated from [cell records](detail.csv). Fixed settings can be worse even as tuned reachability improves. The denominator 360 means 24 letters × 15 assumed stiffness pairs. A letter contributes up to 15 times. The cases are deterministic scenarios with equal weight and no assumed distribution in real foam. They do not form independent human trials.

[Isolation experiments](isolation_summary.csv) start with OLD10 and substitute exactly the listed functional changes. They use the same nominal and per-cell budget as the four primary configurations. ID1_3 includes the added cup assumption. ID4_8 scored 22 raw and 13 exclusive, including 115 frozen and 273 retuned cells. It maintained the old frozen I and Y counts, 8 and 9 of 15. NEW10 decreased these to 5 and 5. The first hypothesis to check is that changing two lines helps without disturbing those palm paths. Physical risk has not been measured.

## Model and mapping

The solver uses R09's distributed, tapered, two-direction beam approximation with a deformable palm base and a nonlinear curvature limit. There are no fixed knuckles. At fractional arclength s the radius proxy is h = r(1.12 − 0.24s), with r in mm equal to (10, 9, 9, 9, 7.5) for thumb, index, middle, ring and pinky. Rest tangents use the R09 root-to-tip vectors and a spatially varying curl term. They are an approximation to the reference geometry. There is no new sectional material fit.

For each digit let f, t and a be flex, reverse and lateral inputs. C = 38/h⁴. Let D = C exp(−0.12s) times 1.45 for thumb or 1 otherwise. The pre-limit curvature components are

    b = [5(1 − 0.16s) f − (1 + 6s) t] D / E
    z = 4.8(1 − 0.45s) a C / E
    λ + 1.8 h² (b² + z²) λ³ = 1
    κ = λ (b, z)

Four Newton iterations solve the scalar correction. The tangent integrates through the distributed curvature with midpoint angles. Maximum h‖κ‖ is a strain proxy. Palm rotation scales with load and 1/(E × palm). The finger term is 0.024 times the sum of the four non-thumb flex inputs. Added cup is 0.28 times pinky input on the pinky base only. Lateral base angles use factors (0.79, 0.24, 0.24, 0.45, 0.53). See [generated equations](model.hpp) for all displacements, index bias and rest data. E and palm are **relative stiffness multipliers**. Increasing palm here reduces compliance. E = 1.92 is a sensitivity setting, with no units of MPa.

| ID | OLD | NEW |
|---|---|---|
| 1 | Pinky flex | Add inward lateral gain −0.51708 and the cup term |
| 3 | Ring flex | Add inward lateral gain −0.23240 |
| 5, 7 | Middle and index flex | Unchanged |
| 9 | Thumb lateral gain 1.28 | Same gain, preserve sweep |
| 11 | Thumb flex | Trial factor 1.08 |
| 10 | Pinky reverse | Unchanged |
| 6 | Middle lateral gain 0.63688 and 0.15 reverse | Unchanged. This approximates V and does not identify the physical anchor |
| 4 | 0.30 index reverse | Retain that fraction, add 0.53292 index lateral gain |
| 8 | 0.45 ring lateral and 0.15 ring reverse | Replace both with middle reverse at unit gain |
| 0 | Assumed thumb reverse | 0.65 thumb lateral and 0.25 reverse, hypothetical only |
| 2 | Assumed ring reverse | Ring reverse, hypothetical only |

Ten-drive masks use the physical IDs 1, 3, 4, 5, 6, 7, 8, 9, 10 and 11. Inputs 0 and 2 are exactly zero in every checked ten-drive cell. Wrist roll 12 is never modeled. The two missing original roles in OLD12 were chosen to give a useful baseline. No wrist or arm motion is credited.

**How the splines enter the model.** The mean signed Z offset from each design axis in the sewn region of 1, 3, 4 and 6 is multiplied by an assumed 0.5 transmission fraction and divided by the nominal 4.8 mm lateral arm. The offset is sampled along CAD X. Other changes are explicit assumed gains. The distal return law 1 + 6s is inherited from R09. Its use on the new middle path tests a hypothesis. The change in the side offset of 8 does not prove this moment-arm profile. The solver does not integrate loads from every sheath point or model textile slip. There is no measured constitutive curve, full torsion, axial stretch, gravity, dynamic lag, calibrated surface compression, friction law, motor force model or full-hand contact equilibrium. The digit shafts are screened after bending. The CAD clearance screen is independent. These limitations rule out using sub-millimeter differences as fabrication tolerances.

## Scoring and search

The letters are ABCDEFGHIKLMNOPQRSTUVWXY. J and Z require motion and are outside the requested 24. The exact digit states and per-letter tests are in `shapes` and `assess` in [model.hpp](model.hpp). Criteria include the following.

* Extension requires bend ≤0.32 rad, normal curl 1.48–2.8 rad, relaxed curl 0.75–2.8 for D/O/F/W, C 0.7–1.5 rad, and X 1–31/15 rad plus distal bend ≥0.68 rad. Selected thumb constraints vary by shape.
* Thumb contact uses |distance − 18 mm| ≤0.5 mm. D requires middle, ring and pinky contact. O also requires index. All pad spacings must be ≥16 mm. The closest sampled pair on the distal half of two different shafts must be ≥13 mm at final evaluation. Strain proxy must be ≤0.45. These are scoring conventions only.
* R requires middle Z minus index Z ≤−4 mm. The test does not establish over/under order or a feasible crossing trajectory. K/P require 26–65 mm spread, thumb Z between index and middle, and thumb within 24 mm of the middle midshaft. M/N/T apply thumb windows between neighboring tips. G/Q, H/U and K/P share static rules. NEW10 additionally shows A, N, S and T each meeting X. See the directed `other_static` field.
* A raw pass needs every residual ≤0. Positive values fail. `spatial_mm` is the maximum signed spatial violation including any required contact. `bend_deg` gives a signed angular residual and `strain_margin` is dimensionless. `worst_mm_eq` is the maximum of the spatial residual, 15 times the angular residual in radians, and 50 times the strain residual. It is a numerical score, never a measured gap. `gap_I/M/R/P` are signed distances minus 18 mm whether required or not.
* A nominal exclusive pass requires a raw pass, no other static rule passing on that pose, and RMS separation >5 mm from each of the other 23 selected fingertip patterns, including failed attempts. RMS = √(sum of five squared 3D pad distances / 5). R10 compared all 26 outputs. R12 limits this test to the 24 static targets. It is a geometric screen, with no human recognition data.
* E grid = 0.52, 0.80, 1, 1.25, 1.92 and palm = 0.7, 1, 1.4. Nominal is (1,1). Use 12 independent MT19937 starts numbered 101–112 at every searched setting. Each runs 24 candidates with 160 differential-evolution rounds, crossover 0.72, scale 0.75 and decaying noise. Candidate zero starts at rest. Trial integration uses 12 stations per digit and a 13.65 mm shaft screen. If the worst residual w is positive, minimize w² plus 0.03 times the summed squared positive residuals. Otherwise minimize 0.0001w. All 24 survivors are checked at 96 stations and the smallest signed worst residual wins each start.
* Among starts, first minimize the positive part of that residual. At nominal, tie-break by most grid passes with the same input, then signed margin and seed. Elsewhere use margin and seed. A frozen trial replays that nominal winner. Retuning is a fresh search for each stiffness. The finite search is not guaranteed to recover every already feasible vector. Frozen survival is used for nominal selection, so it is not independent validation.
* Primary and cup checks produced 17,856 start winners and 3,600 scored rows, including 2,039 failures. The two cup-only controls used nominal optimization and 15-cell frozen replay. Six additional partial redesigns produced 25,920 start winners and 4,320 rows including 2,251 failures. The totals include separate frozen and retuned rows at nominal. See [checks](validation.log), [main starts](seeds.csv), [failures](failures.csv), [partial starts](isolation_seeds.csv) and [partial cases](isolation_cells.csv). Each configuration, letter, E, palm, seed and policy identifies a scored result. Full precision is retained for replication.

## D and O

[Pair vectors](DO_contacts.csv) contain pad minus thumb coordinates, signed gap and band residual. NEW10 D passed nominally with 0.166 mm remaining on the nearest shaft constraint. Turning the added cup off lost the nominal pass. D retuned survival stayed at 6/15, the same as OLD10. The change can shift **which** hand passes, without raising total survival.

NEW10 O at nominal (seed 111) missed the contact band by +0.2355, +0.1570 and +0.2467 mm on index, middle and ring. The pinky was inside by 0.0372 mm. Thumb–middle shaft spacing also missed by 0.0685 mm. NEW12 O (seed 101) missed by +0.2895 mm at the middle, +0.2279 mm at the ring and +0.0033 mm on middle–ring shaft spacing. The pinky is no longer the largest residual in these attempts. Neither case proves an unreachable letter.

The independent NEW10 search found O once, at (0.8,1.4), seed 105. The same pose also passed M, N and X. Its exclusive O score is zero. NEW12 found zero. Because the same equations permit input 0 = input 2 = 0, that ten-input case is also feasible in NEW12. [Transfer check](transfer.csv) gives 277/360 for NEW12 if that additional candidate is admitted. It is excluded from the equal-budget headline. Similarly, ID4 alone found O in 3/15 retuned settings and ID1_3 found D in 12/15. Both specialized paths missed at least one of R and K nominally. No configuration in this study passed all 24 nominally. Search failures do not diagnose an individual servo.
