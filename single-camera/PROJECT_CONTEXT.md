# DexKit research handoff

Start here when continuing the project. This is a curated project record from the planning, video analysis and tracker development sessions. The [single-camera README](README.md) contains setup and the [tracker](track.py) runs independently of the motor controller.

## Current status

The next milestone is a live camera check on Hand 1. Setup instructions have been sent to the teammate operating the hand. There are no live results in this record yet. The code was smoke-tested on a saved image from each run. Preserve the current tendon routing, tension, hardware and motor safeguards. Software-only changes to the active motor set are in scope. The earlier proposal to reroute the pinky tendon was dropped.

## Purpose and project boundaries

Working title **Beyond Sight and Sound — Engineering Accessible Robotic Fingerspelling Through Motor Optimization**.

Can we reduce the number of commanded motors while preserving differences between ASL fingerspelling handshapes? At the same motor count, which choices preserve the most recognizable letters?

The longer-term motivation is a device that could convey text through touch for DeafBlind users who use tactile fingerspelling. This mock science fair project studies visual handshape production on one hand. It has no tactile user validation, complete language translation, verified manufacturing savings or established minimum motor count. Involve DeafBlind collaborators and obtain the appropriate project approvals before any participant studies.

Credit Dr. Jonathan P. King for the existing DexKit foam hand and 12-motor assembly. The team's work concerns physical mapping, motor selection, failure analysis and measurement. Disclose AI assistance with scripts, simulation, frame extraction, visual review, charts and presentation preparation.

The original planning window was 3–4 days, with a trifold photo deadline listed as January 15, 2027. Earlier notes describe a 17-slide deck, trifold, pitch and deeper-curl script. Check their current versions before reuse. The deeper-curl follow-up was proposed and has no confirmed result here.

## Hand 1 configuration

The initial software map disagreed with physical motion. The project overview reports the following mapping from the individual-motor video. Verify against the specific hand and controller before interpreting new trials.

| IDs | Reported functions |
|---|---|
| 1, 3, 5, 7 | Pinky, ring, middle and index curl respectively |
| 9, 11 | Thumb sweep and thumb curl |
| 4, 6, 8, 10 | Index dorsal, finger spread, ring twist and pinky extension |
| 0, 2 | Locked out throughout. Keep excluded. |
| 12 | Wrist roll disconnected in these runs |

The ten-channel baseline uses 1, 3, 4, 5, 6, 7, 8, 9, 10 and 11. Document whether an excluded channel holds neutral under torque or is slack. Powered holding can still contribute mechanically. Preserve voltage, temperature, load and ramp safeguards. The original notes mention a corrected load sign bit and an initial startup abort before the completed sweep. This handoff is not a control script.

## Experimental record

The motor assignments, letter grades and telemetry below come from the supplied project overview. Sampled video frames were inspected. Exact motor timestamps and load values still need reconciliation with the controller logs.

| Recording | Approx. duration | Purpose and evidence |
|---|---:|---|
| newtestrun1.mov | 1:34 | Individual movements and map discovery |
| Testrun2.MOV | 5:43 | Six palm motors, 14 poses. Preliminary I and Y grades 4/10 and 7/10 |
| Testrun3.MOV | 6:02 | Deeper curls and added 10 and 6, 14 poses. I and Y both graded 9.5/10. Several changes occurred together |
| Testrun4.MOV | 27:12 | Ten down to one commanded motor, seven targets at each step. Logged sequence about 26:33 |

Twenty letters were attempted across the earlier hand tests. G, H, P, Q, J and Z were outside the fixed-hand scope. Attempting a letter does not establish recognition.

### Run 4 exploratory sweep

Targets were B, D, F, I, O, V and S. Exclusions accumulate down the table.

| Active | Newly excluded | Visually clear / 7 | Observation |
|---:|---|---:|---|
| 10 | — | 7 | Baseline |
| 9 | 4 | 7 | No visible loss reported |
| 8 | 8 | 7 | Candidate for repeat testing |
| 7 | 6 | 6 | V narrows toward U |
| 6 | 10 | 5 | I loses pinky alignment |
| 5 | 9 | 3 | F, O and S affected |
| 4 | 1 | 2 | Pinky remains extended |
| 3, 2, 1 | 3, then 5, then 7 | 1 each | B remained clear at one motor |

All 70 commands completed in the successful run. Only one trial per condition was graded. Reported peak load magnitude was 252/1023, temperatures 23–38 °C, and 13/70 poses showed temporary return lag after 0.45 s. These readings alone cannot justify motor downsizing. The eight-channel candidate uses 20% fewer commanded channels than the tested ten. The original assembly has twelve installed motors. Verify actual part prices and redesign implications before quoting savings.

Video examples worth checking include Run 3 at 1:25 and 1:45 for I/Y and 2:05 and 2:25 for A/S. Run 4 V examples appear at 2:31, 8:56 and 12:06. The inferred counts are 10, 8 and 7. Verify with logs. Camera movement, zoom and operator contact limit comparisons.

### Simulation background

Earlier AI-assisted models R01–R08 explored foam bending and sensitivity to stiffness. R09 compared 96 configurations under equal search budgets. Twelve- and eight-motor candidates each reached 24/24 nominal static targets in that model. R10 added a distinguishability requirement and stiffness-specific calibration. The reported unique counts dropped to 12/24 and 11/24 respectively. Simulated feasibility does not establish real-hand recognition. R11_HW10 used the superseded wiring assumption.

## Camera analysis and validation

The tracker uses a 360 × 640 portrait crop, the dark wrist collar, gray cover texture and contour geometry. It splits touching regions using spatial clustering. The simple view joins an estimated palm and wrist to cover centers. The detailed view adds contours and projected axes for isolated covers. Amber points are inferred splits. Markers sorted by x do not retain anatomical IDs. A single view cannot establish depth, contact or hidden joints.

Offline processing sampled 2 frames/s, yielding 188, 685, 724 and 3,265 frames respectively, or 4,862 total. Earlier 80- and 120-frame reviews informed tuning. The final automatic audit used 40 samples per recording. Three AI critics participated, with two reviewers per sample. The table uses the stricter decisions. Reviewers checked wrist placement, distinct cover markers and outline alignment. Crops and hidden covers counted against complete-hand performance.

| Run | Automatic skeleton | Automatic detail | Both after assisted review |
|---|---:|---:|---:|
| 1 | 34/40 | 33/40 | 36/40 |
| 2 | 35/40 | 35/40 | 39/40 |
| 3 | 36/40 | 36/40 | 39/40 |
| 4 | 39/40 | 39/40 | 39/40 |
| Total | 144/160 | 143/160 | 153/160 |

Only the assisted gallery cleared the above-95% target. Seventeen disputed stills received manual annotations, including approximate cover ellipses. Seven remained incomplete. Automatic results were 90.0% and 89.4%. These are sampled visual tracking pass rates. They do not measure letter recognition, live camera accuracy or agreement with human ground truth.

Keep recordings and captures private. The local Tracking folder contains index.html, Run1–Run4 MP4 and CSV files, reviewed stills, reviewed.csv, scores.csv and DexKit-review.zip. They are not bundled here. For new tests, record camera framing, intended letter, active configuration, filename, trial, failures and recovery delay. Common failures include clipped hands, dark index covers, overlapping fingers, picture frames and motion blur.

## Next controlled experiment

1. Pilot the [camera checklist](README.md). Use one fixed camera, stable lighting, a plain background and a visible collar. Check open, I/Y, A/S and U/V. Keep failed attempts.
2. Freeze retained pose commands, framing, capture time and neutral recovery criteria before collecting scored data. Obtain the Run 4 CSV, controller scripts and letter configuration for alignment.
3. Compare baseline with three eight-channel sets excluding 4+8, 4+9 or 4+1. Predict that 4+8 preserves the most letters, 4+9 impairs F/O/S and 4+1 impairs D/O/V/S. Effects are conditional on ID 4 being excluded.
4. Randomize configuration order within each of five blocks and the seven targets within each configuration. This gives 140 trials. If time is short, choose three blocks (84 trials) before testing. Budget 2–3 hours including setup. Local planning files are DexKit-Protocol.md, DexKit-Trials.csv and DexKit-Blind.csv.
5. Have both partners independently identify shuffled raw stills with target and configuration hidden. Allow A–Z or unclear. Score a trial correct only when both identify the target. Report denominators, disagreements, missing captures and mechanical failures. Plot per-letter confusion and changes from baseline. A proposed 95% identification target is separate from tracking quality.
6. Explore projected thumb–index gap divided by palm width and finger spread with consistent views. Mark hidden features missing. Optional word demonstrations such as BID or SOS require sequence tests and clear repeat-letter transitions.

## Presentation and references

Lead with the communication problem, show the existing hand and the team's contribution, then compare equal-count designs. Explain how the exploratory sweep confounded count with identity. Use matched photographs and a confusion matrix. Separate observed findings from predictions.

- [ISEF engineering criteria](https://www.societyforscience.org/isef/grand-award/criteria/)
- [TATUM tactile communication research](https://pubmed.ncbi.nlm.nih.gov/34892268/)
- [eiBraille project abstract](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=26338) and [2025 ISEF awards](https://www.societyforscience.org/press-release/regeneron-isef-2025-full-awards/)
- [Lemelson communication glove example](https://www.societyforscience.org/blog/five-questions-with-julian-olschwang-winner-of-the-10000-lemelson-award-for-invention/)

Update this record after the live test. Keep automatic measurements, assisted annotations and user feedback separate.
