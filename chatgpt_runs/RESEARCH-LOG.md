# DexKit research log

## Historical reports from the user and Tendon Routing Validation

AI-assisted recovery. None of these simulations have been reproduced here. Original seeds, scoring code and per-result denominators remain unknown pending source recovery. Percentages are simulation summaries, never measured recognition.

* R01 — Approximate geometry, six layouts, eight configurations, 24 static targets. Reported 12/7 motors 58.3% each, six with sweep 54.2%, six with spacing and five motors 12.5% each. Thumb rest mattered.
* R02 — Photo scaling, 483,840 cases reported. Same order 39.7%, 39.7%, 36.3%, 9.9%, 9.9%. Balanced 39.7%, base-heavy 9.6%, tip-heavy 10.8%, modified leverage 40.0%. Check flange clearances.
* R03 — From 39.7%, repurposing 7 gave 43.1%, 5 gave 42.4%, both 45.8%, weak return with both 40.6%.
* R04 — 23 configurations, 376,832 cases reported. Revised F/W scoring. F 1.2% to 58.4% with thumb shift, separate curl test roughly 1% to 62%. W 80.3%. D/O unresolved. Bench synthetic only.
* R05 — STEP-based F 89.9%, W bending sensitive, greater thumb–pinky separation than R04. D/O unresolved.
* R06 — Continuous foam reported. X 10.21° to 10.19°, K 21.26° to 15.36°. Verify reported 27.8% from raw values because rounded values give 27.75% approximately. F some contact, W palm sensitive. D/O zero reported passes with unknown denominators. Verify what 1,024 variations means. No 26-letter score. Physical performance [UNKNOWN / NOT YET MEASURED].

## R07-001 — Source recovery
Wed Dec 23 05:12:28 UTC 2026

Archived 14 turns in R07/recovery/thread.json. Attachment bytes unavailable and final assistant text capped at 20,000 characters. Library denied archive access. No repository input. Local Downloads copies under Pose 2 Motors and DexHand XArm of Hand Surface with Wrist Mount v2 v2.step share SHA-256 fdc7a97fa26b8500cd836245bee445fe3ad5c0910a41056e33d3fee699522b76. Text inspection found two MANIFOLD_SOLID_BREP records per identical file (Foam and Body22). Identity with reported 14-solid model unverified. No geometry substituted. D/O causes [NOT YET ISOLATED].

## Phase 1 protocol — planned

1. Hash inputs, preserve originals, record environment and invocation. Inspect STEP units, coordinate frames, solids, rest curvature, sections, route endpoints, ports and gaps. Mark missing dorsal paths and every inferred span separately. Verify assembly slots independently of controller IDs.
2. Trace source lines for equilibrium, constitutive law, boundary conditions, tendon loads, solver, seeds, objective and all hard filters versus penalties. Identify absent physics. Count sampled, rejected, converged and scored cases per letter and routing.
3. Replay unmodified X/K and D/O. Compare raw and rounded metrics and report discrepancies. Verify instrumented copy preserves original outputs. Label regenerated attempts separately.
4. For D/O retain original objective winner and smallest maximum required contact miss among attempts satisfying other rules. If none satisfy those rules, report that and preserve nondominated violations. Save commands, tendon variables, fingertip XYZ and target-minus-achieved vectors in mm, using relative vectors for pair targets. Record surface gaps separately from center distances. For g <= 0 report signed margin -g and violation max(0,g). Never invent missing point targets.
5. Rescore fixed attempts then reoptimize paired cases with one change at a time. Test contact threshold, overlap/compression, curvature, strain, palm stiffness, opposition, lateral motion and independent distributed curvature versus tendon control. Test interactions if single changes fail. Repeat unchanged constraints with multiple starts and increased budgets. Relaxations are diagnostic only. A failed search cannot prove infeasibility.
6. Preserve failed runs, per-case CSV, JSON manifests, 3D residual plots and constraint tables with input hashes, code version, run ID, parameters, seed, score and denominators. Separate simulation from physical and recognition evidence.

## R07-001b — AI-assisted file recovery and geometry screening
Wed Dec 23 05:55:21 UTC 2026

In R07, run Python 3.11 with requirements.txt, then python recover.py and python rings.py. Deterministic, no seed or simulation. hashes.txt records nine supplied engineering files and two additional local candidate references (the hand-and-tendons assembly and wrist part). Screenshot used only as inventory. PyMuPDF installation failed, so pypdf extracted text without figure interpretation. SolidWorks geometry unresolved. Original STEP and R06 simulation still missing.

mesh.csv records local vertex extents before print placement for 34 objects across six files. All 12 pulley meshes span 24.000 × 23.999 × 4.000 mm. Effective winding radius and installed clearance remain unknown. Batch Print metadata labels objects 3 and 4 PTFE tube retainers. rings.csv tests six hypothesized centers per retainer at x = −10, −6, −2, 2, 6, 10 mm, y = 0. At each rounded z, group radii to 0.001 mm below 2 mm and accept angular gaps below 20 degrees. Both retainers support all six centers with 0.5 mm radius rings at two depths (24 rings total). Pitch 4 mm. These are mesh features, independent of wrist port geometry and actual printed tolerances.

Inner Forearm Assembly pages 1 and 10 use 1–12 for tendon motors with rear servo 12. Motor IDs page 22 uses 0–12 for all 13. No verified correspondence to physical channels. Retain user mapping with roll 12. No hardware operations or simulation runs. D and O [NOT YET ISOLATED].
Initial checksum verification rejected single-space formatting. Corrected writer and manifest, then reran validation.

## R07-002 to 004 • 2026-12-23 • AI-assisted recovery
Git main 7e25bc2c1e2ad4872dc6678063e0ab20b92e87af. Consult upstream/fingerspelling/research/Science-Fair-R05.md and Science-Fair-R06.md. Git history filenames and releases checked. No original beam, continuous or contact scripts, raw trial data or matching ddcbc1db955f30f1c9f99aa813e8bdb9c3a572cb11a860ecb9a6b1177d3db092 STEP located. Repository config/hand.yaml disables five returns. No assumption of actual wiring, force or travel. No hardware commands.

R06 reports 64 stations fixed at X=45, EI with I=wd³/12 and M=EIκ[1+h(κd/2)²], Newton solution. Independent strips omit shared deformation and force contact. X/K used 46² force pairs with load and strain penalties, median over 1024 draws seed 9482 of mean RMS tangent error over three targets. Distinct earlier 61² screen seed 32119. Contact used 4096 candidates, shortlist 32, replay 1024 variations. Exact denominator, pair definitions, seed, overlap and missing spans unresolved. Strain 0.45 screens extrapolation, not validated safety. X/K replication blocked. R04 median gaps cannot substitute for R06 closest attempts.

## R07-005 • Independent geometric diagnostic v0.1
Run in R07 with Python 3.11 and sim-requirements.txt. Execute surface.py, screen.py, refine.py, summarize.py in order. Initial OCP Face_s API failed, corrected to Face. Local fdc7a97f… STEP (full hash above) yielded 83 foam faces plus separate wrist body. No tube spans reconstructed. model.py takes upper 4 mm vertex band means by Z window minus 8 mm X for approximate pad centers. Assumed fixed strip origins and quadratic neutral paths, no anatomical hinges. Rotate rest derivative continuously by s times total bend then s times sweep, midpoint integration over 64 stations. These are geometric controls only. No material, tendon, palm load, collision along shafts, strain or release prediction.

D tests thumb against middle/ring/pinky with index unloaded. O adds index. Exploratory 9 mm spheres. Score = max over absolute surface gaps minus 5 mm and 16 mm minus minimum distance between participating long digit centers. Pass ≤0. CSV vectors move each digit toward fixed thumb to zero gap. XYZ in STEP mm. Controls in TIMRP order, thumb sweep, index lateral (radians), then optional MRP Z offsets (mm). Base long bends 0.75–2.8, thumb 0–2.8, sweep 0–1.8, lateral 0–0.35. Sweep expands to 3, lateral to 1.2. Combined expands both and adds independent ±30 mm tip shifts, a deliberately nonphysical bound.

screen.json and NPZ retain 16384 uniform attempts per letter per condition seed 9482. Free uses different offsets ±0.48 times X span without expanded angles. All eight random sets failed. refine.json and refine.csv record differential evolution seeds 71/72, counts per run, signed scores and residuals. Both baseline searches per letter limited by pinky. Expanded sweep improves both. Combined meets D in both runs and misses O by about 1.53 mm in both. No global optimality, motor feasibility or recognition inference. D/O historical causes [NOT YET ISOLATED].

## R08 • 2026-12-23 • AI-assisted simulation
See R07/R08/README.md for chronological experiments, assumptions, scoring and negative runs. Tight contact initially failed. Palm coupling plus offset changes allowed contact proxies. A dense collision check rejected five initial static poses. Reoptimization yielded design 246 with 24/24 nominal shapes and 20/26 fixed-axis proxies. D and O each survived only 1/15 parameter cases. No verified minimum, physical contacts, dynamics or recognition. Keep hardware intact.

## 2026-12-25 • Reversible pinky retrofit proposal
Fabrication manual pp. 27–38 indicates stitched routes and bonded tube guides. R07/guide/Retrofit.pdf proposes two temporary rows on a separate fabric cap. The halfway offset is an exploratory comparison. No hardware tests performed.

## R09 • 2026-12-25 • Equal-budget simulation of 12 through 1 hand motors
AI-assisted offline C++ study. R09/README.md defines the experiment. R09/RESULTS.md summarizes results. R09/manifest.json identifies outputs and source hashes. First schedule contained five redundant effective subsets. Replaced them and ran a full production sweep. Pilot results excluded. All 91 matching designs reproduced exactly across 28,392 search records. R08 dense primary-route geometry matched to within 1.15e-13 mm. No hardware interaction.

Each of 96 alternatives received 26 targets, 12 starts (101–112), population 24 and 160 generations. 29,952 searches, 449,280 fixed-input dense material replays and 1,797,120 tolerance assessments. Eight hand drives first reach 24/24 static proxies and 20/26 with axial roll. Ideal pitch, yaw and two slide axes raise the conditional score to 26/26 for 13 actuators total. C08 and D08 tie at 114/390 mounted grid cells. The primary A08 design gets 113/390. C07 misses D and O, including distal clearance failures when contact tolerance reaches 5 mm. Each D and O command survives at most one of 15 cells across all four thresholds. H02 reaches 7/24 or 3.5 targets per drive under shared flexion, with N/S/T overlapping X. The true minimum and human recognition remain unknown.

## R10 • 2026-12-25 • Pairwise separation and per-stiffness calibration
AI-assisted local simulation. Methods, inputs, SHA-256 checks, failed runs and figures in R10/. Replayed the ten named R09 finalists over 15 E × palm combinations. Required exclusive static-rule passage and >5 mm exploratory RMS separation from all 25 other commanded hand signatures including motion starts. B12 led at 12/24 unique and 12/26 fixed. C08, D08, A07 and C07 had 11. H02 fell from seven raw to two unique. At 3 mm B12 and C08 tie. G/Q, H/U, K/P and I/J have zero distance under the inherited hand model. See r10_missing_cues.csv for cases with additional shape failures.

R10-2 ran 600 matched D/O cells with 12 seeds (101–112), 160 generations and 24 population members per restart. All 172,800 dense terminal evaluations were retained. Strict frozen → retuned mechanical counts out of 15 were B12 D and O 1 → 12, C08 and D08 D 1 → 9 and O 1 → 6, A07 D 1 → 10 and O 1 → 6, C07 both 0 → 0. Selected B12 O was unique in 10/15. Another pair of same-budget commands recovered unique D and O in all 12 reachable B12 cases. All four lower-count routes lacked a strict unique O among the saved restart winners. At E = 1.92 every retuned case failed even at 5 mm. Outcome remains conditional on the solver and ideal parameter knowledge. No physical or participant data. Verified 260 nominal R09 replays, 120 strict nominal restart vectors and 600 frozen comparisons. See R10/RESULTS.md and R10/validation.log.
