# DexKit R04 • December 22, 2026 • AI-assisted simulation notebook

Research question · Which additional motions are worth testing before removing drives? No hardware was operated, no participant data collected. R02 and R03 logs are included for continuity. The design remains provisional. R04 is a four-letter diagnostic and cannot replace the R03 24-letter result.

## 1 — Review the scoring rule
F and W had been hard-coded as failures in R02/R03. The references emphasize index-thumb closure for F, pinky-thumb contact for W and other digits upright. Treat independent fan as optional and report the spacing screen separately. D uses middle, ring and pinky to thumb, and O uses all four to thumb. These simultaneous spherical tip checks are more restrictive than possible pad-to-pad contacts or a connected cluster. D orientation, hole shape, letter transitions and tactile legibility are unscored. Do not classify these outcomes as signed letters.

Sources accessed for this revision
- https://www.handspeak.com/word/2465/ (F)
- https://www.handspeak.com/word/2482/ (W)
- https://www.handspeak.com/word/2463/ (D)
- https://www.handspeak.com/topic/408/ (alphabet)
- Earlier R02 dimensions, R03 selective tendon study and targets.csv. No additional CAD or physical observations.

## 2 — Screen motion requirements
Reuse R02 assumed base locations, digit sizes and two compliant bends with constant moment arms and modeled cable stretch. Synthetic geometry, stiffness and friction dominate these results. Two curl angles are calculated from the same tension using the original 2×2 compliance. The simplified receiver applies one normal correction to fingertip coordinates using finite differences. Reopening uses a residual floor rather than a physical return trajectory. Every trial is a static sample. No verified servo loads, material model or routable path is implied.

Tested 23 virtual motion conditions. Standard has five curl controls and thumb sweep with index lateral held neutral. Existing_index also permits index movement. Tilt rotates the thumb bending frame, reverse_tilt rotates it away, twist and deeper_thumb vary the bend plane. Ring_fan, pinky_fan and both_fan spread the indicated fingers. Cup variants move them inward. Cup_shared links both motions. Cup_deep also lifts outer bases. Thumb_advance translates the base distally, thumb_diagonal toward the fingers and middle of the palm, thumb_cup inward and out of plane. Index_advance adds existing index spacing to thumb advance. Index_twist combines spacing and plane change. Combined names indicate combinations. These are kinematic opportunities, not proven motor-to-anchor routings. No thumb base translation was observed on hardware.

Per design and letter, draw 22,000 candidate inputs with a common seed, shortlist 80 by nominal error and optional spread, select on 48 variations (908), freeze, then evaluate 1,024 shared perturbations (48931) in standard, doubled geometry variation, weak reopening and no gauge. 23 × 4 × 4 × 1,024 = 376,832 calculated outcomes sharing inputs. These are not independent physical tests. Widths and angular assumptions appear in contact_lab.py. The input sample is bounded, so zero successes do not establish impossibility. Model-only inputs in frozen.csv are never servo commands.

Fixed pass requires nonthumb angles within 0.24 radians of the original targets, signed subject fingertip gaps between −4 and +5 mm and all pair gaps at least −5 mm. Negative values are sphere overlap, not measured compression. Strict scales each tolerance by 0.6. Spread adds 10 mm minimum gap between adjacent raised fingertips for F/W. It does not replace the overall score. Median worst gap measures the farthest specified pad gap. Contact near zero must still be checked physically.

## 3 — Results and challenges
- W with standard mechanics reached 80.27% loose but 9.57% strict. Pinky spreading scored 73.24% loose and 19.04% strict. The ordering depends on tolerance. Retain the return for now.
- F with the existing index axis reached 1.17% at fixed angles. Adding simulated independent thumb advance raised it to 58.40%, dropping to 43.75% under larger geometry variation and 10.65% under strict scoring. This is an optimistic mobility bound. No evidence a rerouted motor can produce the translation.
- F independent thumb travel scan (travel.csv, seed 59105, 2,048 draws each) gave 10.99% with 6 mm allowed versus 53.61% with 18 mm allowed. When the index followed half the thumb movement the latter fell to 18.60%. For thumb_cup, cap_mm scales a vector of length 18.76 at nominal cap 18. Use selected_base_shift_mm for actual modeled distance.
- D and O failed every fixed condition. Even the thumb-cup case left median worst gaps of roughly 16 and 24 mm. This may reflect missing compliant pad contact, folding palm and other geometry errors. Reject a claim of physical impossibility.

## 4 — Separate criterion changes from control improvements
shape.py uses an alternative rubric for contacting fingers, allowing mean bend of 0.40 to 1.32 radians and keeping straight fingers within 0.24. This is a sensitivity test, not a validated improvement. crosscheck.py (4,096 draws, seed 41822) holds commands constant while changing scoring, then vice versa. F stock fixed commands scored 0.88% fixed and 53.44% under the range rule. Reoptimizing under range yielded 63.26% under range but only 0.54% fixed. Proximity alone went from 53.44% to 63.28%. Most apparent improvement came from the scoring rule. W range tuning reduced proximity. Set thresholds from observed reference examples before the formal comparison.

## 5 — Verification and next evidence
Resolved an array broadcast error on alternate thumb axes. Separated index-axis noise from common history draws. Replayed all 368 scenario rows, checked finite coordinates, stricter-score inclusion, neutral controls and deterministic repeats. Bench.html uses local photos with ruler projection and subtracts index movement from thumb movement. Synthetic coordinates tested with Node stubs, not real photographs or a live browser. The original SolidWorks foam geometry remains unverified. Only the hand-side proxy is used in R04. The forearm spacing and clearance limitations from R02 remain unresolved.

Run Python 3.12 with NumPy in this folder, in order: contact_lab.py, travel.py, shape.py, crosscheck.py, checks.py. Node is required for the browser logic check. Outputs overwrite generated CSVs only. Use START.md for next observations. Do not combine these four-letter rates with the earlier whole-alphabet proxy.