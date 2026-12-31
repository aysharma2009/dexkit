# Minimum Viable Dexterity
## DexKit tactile fingerspelling research and tendon-routing handoff

22 December 2026 • Two-week science fair engineering study

**Next decision:** Choose one physical tendon layout for the existing right foam hand. Compare candidate paths digitally, then install only the winner. Preserve the existing motor bank, all twelve mounting positions, six per side, and each motor's orientation. Do not assume a side is a flexor or extensor bank. The six-plus-six constraint is physical. Fewer active motors may be tested without moving the others. No second routing for another trial condition.

**Working recommendation:** Retain five independent palm-side curl paths and five dorsal return paths, one thumb positioning path and one index spacing path. Start the four long fingers with near-balanced bending leverage. Preserve separate thumb and index lines because they let us study thumb placement and finger spacing independently. This is a candidate topology, not a verified optimum or a drilling template. Exact guides, line offsets and anchor coordinates need the physical geometry. No robot has been actuated for this handoff.

## 1. What the study should answer

For a robotic hand intended for American tactile fingerspelling, which controllable movements can be removed, and which physical drives could be replaced by passive returns, while preserving repeatable, distinguishable handshapes against a fixed receiving surface?

1. **Motion study.** Compare subsets of the same hand's movement commands. Two motors pulling opposite tendons may produce one curl command and influence stiffness. Count commanded motions, installed motors and powered motors separately.
2. **Motor study.** Hold task and routing constant. Compare powered reopening against passive reopening. A disabled command, a locked spool and a removed motor have different mechanical effects. Cost a smaller build only after verifying the relevant return mechanism.
3. **Limits.** Determine the lowest tested configuration meeting a predeclared benchmark. No claim of a universal minimum, fluent signing, human recognition, safe human contact or a working sub-$100 product. An inexpensive solution should preserve familiar letter features. No invented code, sequential Braille, failure-recovery project or visual-only signing demo.

The strongest demonstration is a pair of letters that becomes distinguishable when one motion is restored. Show the same pairing under free motion and the rigid constraint. A null result is useful if it identifies what movement the next design needs.

## 2. Prior research and why it changes this design

- [Stanford / VA, Evolution of Mechanical Fingerspelling Hands](https://web.stanford.edu/group/rrd/TTran/jrrd.html). Dexter-II used five digit flexions, index separation, thumb opposition and wrist flexion. The Gallaudet device used eight servos and flexible passive return. Nine DeafBlind people tested it. Ralph later used active extension. This is the closest precedent for the active versus passive comparison. Its index direction, thumb opposition and wrist flexion cannot simply be equated to DexKit's motions.
- [Johnson et al., TATUM, 2021](https://pubmed.ncbi.nlm.nih.gov/34892268/). Fifteen actuated motions across hand and wrist. Its reported 94.7% recognition was visual. [Later Tatum interview](https://www.buzzsprout.com/2509152/episodes/18572148-robots-for-good-a-conversation-with-tatum-robotics) reports 18 DOF. Neither number establishes a necessary minimum. Separate knuckle and upper-finger bending is a capability that one curl path may lose.
- [Tactual reception of fingerspelling](https://pubmed.ncbi.nlm.nih.gov/2273891/) describes the receiving hand monitoring shapes and movement. [Topp et al.](https://pubmed.ncbi.nlm.nih.gov/38990181/) found location-dependent errors for a different Australian tactile alphabet. The present rigid gauge cannot measure what a person perceives.
- [Al Arabi and Kim, FABRIC](https://hcied-website.vercel.app/papers/2025IROS-Fabric_Final.pdf), pp. 3, 6–7. Useful for passive hinges, routed cables and low-cost fabrication. Its 22/26 visual alphabet coverage and roughly $250 robot BOM are not tactile benchmarks.
- [CMU DexKit, Fig. 2 and hardware section](https://graphics.cs.cmu.edu/nsp/temp/ISER25_0007_FI.pdf). Molded foam, wrist insert, PTFE paths, twelve hand motors. Published hand plus bank cost approximately $800. Their routes support manipulation tasks. Re-optimize for letter features, low-load motion and reopening instead of grip strength.
- [Bauer et al., Design and Control of Foam Hands for Dexterous Manipulation](https://graphics.cs.cmu.edu/nsp/papers/Design_Control_Foam_Hands_IJHR2020.pdf), especially §7. Closest design-method reference. Optimize tendon endpoints and intermediate paths against target deformations. Discourage erratic paths and account for glove friction and model mismatch. See also [CMU modeling work](https://labs.ri.cmu.edu/foamroboticslab/projects/modeling-and-simulation/).
- [American manual alphabet reference](https://www.lifeprint.com/asl101/fingerspelling/abc.htm). Use for pose definitions, never as evidence of tactile perception.

## 3. Existing assets and constraints

- [Owner repository](https://github.com/aysharma2009/dexkit) and [historical YAML](https://github.com/aysharma2009/dexkit/blob/b296c13834da0d7de28ae628cf93c00bc7f4c71c/config/hand.yaml). [Control handoff](https://chatgpt.com/library?file_id=libfile_7b54075ea3948191bcfff1fa8a69d1b7&account_id=personal). Mapping below is from that handoff. Verify current revision, wiring, installed models, winding direction and physical slots before fabrication. Preserve the ongoing controller rewrite and existing calibration records. Historical ticks are not travel limits for a new route.
- Right foam hand already built. Unequal pull and release travel, slack, friction, string breakage, anchor damage and inconsistent return have complicated control. No equal-and-opposite motor assumption. Use measured take-up and release curves, with separate opening and closing calibration. No need for the gantry.
- [DexKit-Bench.html](https://chatgpt.com/library?file_id=libfile_bced65aefd48819184ec61e40fa45d8a&account_id=personal) is a starting prototype. It exports two identical saddle supports, a stepped rigid hand-shaped gauge and shims. The local webcam tool records six-second video and one marker's pixel coordinates. It does not command motors, validate contact or automatically score letters. The default dimensions are placeholders. It is not a fitted anatomical model.

| Digit | Curl ID | Return ID | Extra ID and observed intent |
|---|---:|---:|---|
| Thumb | 8 | 1 | 10 toward mid-palm |
| Index | 4 | 7 | 3 toward thumb |
| Middle | 6 | 5 | — |
| Ring | 2 | 9 | — |
| Pinky | 0 | 11 | — |

ID 12 is separate optional roll. Keep it disabled for the primary study. Roll cannot substitute for wrist flexion. Verify whether ID 3 increases or decreases the index–middle gap. Thumb travel across the palm may lack true opposition.

## 4. One routing to take into CAD

Use a palm-fixed frame with origin at wrist center, +Y toward middle fingertip, +X toward thumb and +Z out of the palm. Photograph both bank faces, neutral palm, back and side with a ruler. Tag slots left/right 1–6 from a documented viewing direction. Trace each line from spool exit to wrist port before assigning paths. Measure neutral digit centerlines, local thicknesses, anchor condition, available travel, effective spool radius, port locations and soft bending zones. Preserve good existing channels wherever possible.

| Lines | Proposed path downstream of fixed wrist ports | Acceptance check |
|---|---|---|
| 4, 6, 2, 0 | Each follows its own digit's palm-facing longitudinal centerline across both bending zones to a reinforced distal attachment. Keep paths recessed from the receiving surface. | Curl without twisting. Partial curl and full curl stay distinct. No bowstringing or tip collapse. |
| 7, 5, 9, 11 | Corresponding dorsal longitudinal path with distributed distal support. Keep the same guides for active and passive return. | Reopens without driving a neighboring digit. Inspect for abrasion and foam cut-through. |
| 8 and 1 | Follow the thumb's own oblique bending plane on opposing faces. Keep the base free to sweep across the palm. | Curl does not consume the available travel of ID 10. |
| 10 | Approach the thumb base from the palm-center direction with an offset around the base, attaching on the proximal thumb away from the curl tip. | Changes thumb position relative to index with little unwanted tip curl. |
| 3 | Approach the thumb side of the proximal index near its base, offset sideways from the bend center and close to the neutral flexion plane. | Changes U/V spacing without appreciable curl. Never assume it can cross fingers for R. |

Use smooth separate guides at wrist exits. Avoid unsupported sharp turns, rubbing pairs, exposed loops and extra punctures. Favor broad load-spreading anchors over cutting through foam with point loads. Keep the six motor housings on each face in their present orientation. Use measured pulley tangents and existing tube entrances, not a presumed straight line through the bank. If a route cannot physically clear a fixed port, reject it digitally.

**Important coupling issue:** Laterals are pull-only. Verify natural return toward neutral when released. If it is insufficient, model a fixed passive bias before freezing the design. For dorsal lines, plan one removable coupling at the bank end so the same line can terminate at either its existing drive or a characterized elastic return. Keep the guide path, rest reference and distal anchor identical. No swapping guides, anchors or hand-side paths between trials. If the fixed bank cannot accommodate this, restrict claims to motion reduction.

## 5. Preliminary simulation performed

Question screened: how should one flexor distribute its leverage between the knuckle region and the upper-finger region? A two-zone model tested six distal-to-proximal moment-arm ratios, with the same total squared leverage, against 2,000 shared synthetic stiffness/loss combinations. For each target and combination it searched 121 normalized pull levels. Values below are dimensionless RMS pose errors, lower is better.

| Distal / proximal | Equal weighting | Hook weighted ×3 | Knuckle bend weighted ×3 |
|---:|---:|---:|---:|
| 0.50 | 0.2738 | 0.3611 | 0.2444 |
| 0.75 | 0.2370 | 0.3094 | **0.2418** |
| 1.00 | **0.2256** | 0.2750 | 0.2608 |
| 1.25 | 0.2261 | 0.2530 | 0.2836 |
| 1.50 | 0.2329 | 0.2408 | 0.3050 |
| 2.00 | 0.2551 | **0.2365** | 0.3412 |

**Decision:** Start the geometry search near 1.0–1.25. The gap of 0.0005 is too small to justify precision. Changing the pose mix reverses the ranking. These are effective lever ratios, not coordinates or pulley ratios. The model uses five illustrative shapes, not 24 measured letters. It grants each draw its own best pull, making it optimistic. It omits receiver contact, thumb, lateral axes, return dynamics, actual friction history and collisions. It cannot predict alphabet accuracy or prove the proposed routing works. Reproduction code is at the end.

## 6. Next engineering task — select and freeze one route

Continue autonomously offline until a physical measurement is indispensable. Do not actuate hardware or alter the original repository. Use a separate working directory. Deliver runnable code, tests and data, not only an optimization proposal.

1. **Inventory geometry.** Inspect current repo, CAD, photos, existing ducts, motor direction and controller calibration. Create a table with motor ID, physical slot, side, spool exit, port, ordered 3D guide coordinates, anchor, line length, safe measured stroke and confidence. Mark missing values explicitly. Generate dimensioned front, back and side views. Do not invent a bank-side assignment.
2. **Define targets before tuning.** Build a 24-row static pose library excluding J and Z. Annotate joint regions, thumb contact region, finger separation, crossing, tip gaps and palm orientation. Include challenging sets A/S/T, M/N/T, U/V/R, C/O, G/Q and K/P. Fixed-wrist orientation failures count. No encoding a letter with arbitrary nonstandard differences for the classifier. Define tolerances from reference variation and measurement repeatability before the main experiment.
3. **Build a fast quasi-static model.** Use two or three compliant bending zones per digit, a thumb sweep and index lateral axis. Fit resting angles and coupled stiffness using existing observations if available. For each pose compute the sum of distances between guides and its derivative with respect to each coordinate. Tendons pull only. Solve equilibrium between tendon forces, elastic restoring torques, joint limits and unilateral contact with the receiver mesh. Include passive return pretension, direction-dependent deadband and friction. Check analytic derivatives against finite differences. Use a higher fidelity deformable model only if the simple model fails held-out checks.
4. **Search digitally.** Compare the as-built baseline with virtual changes to guide depth, offset, anchor position, thumb leverage and lateral return bias. For each candidate optimize legal motor pulls per letter, then replay fixed pulls under perturbed stiffness, slack, receiver position and friction. Use identical perturbations across candidates. Test both travel directions and several preceding letters. Reject edge contact, tendon interference, excessive stroke, poor release, impossible assemblies and unsafe loads. Do not infer safe loads from simulation.
5. **Rank and validate.** First enforce mechanical feasibility. Then maximize repeatable target-feature passes under contact across the smaller configurations. Break ties using worst letter-pair separation, low sensitivity to mounting error and fewer new guides. Reserve unseen perturbations for final evaluation. Report per-letter failures and sensitivity to pose weighting. Include a zero-pull relaxation test, symmetric straight-routing case, constrained vs free displacement check, and a passive-return failure case. If rankings change with plausible inputs, name the measurement that would settle the decision.
6. **Freeze one layout.** Supply one final motor-to-anchor drawing, routing table, assembly order, BOM and predicted limitations. Save a versioned routing ID and photos. Bench-check one digit before scaling up. If hardware evidence forces changes, document the revision and restart comparable trials. Do not pool different routes.

## 7. Experimental configurations

Counts below assume opposing pairs stay actively coordinated for all curls in A–E. Unused lateral lines must be consistently released with verified neutral behavior. A motor holding a fixed angle is still powered. All twelve bank positions remain physically unchanged.

| Mode | Intended motions | Nominal active drives | Purpose |
|---|---:|---:|---|
| A | 5 curls | 10 | Baseline |
| B | A + thumb sweep | 11 | Thumb contribution |
| C | A + index spacing | 11 | Compare equal counts |
| D | Both extras | 12 | Full fixed-wrist reference |
| E optional | D + wrist roll | 12 + 1 | Separate orientation experiment |
| P | Repeat best retained subset with passive reopening | 5, 6 or 7 | Test actual drive substitution |

For a **six-powered-motor target**, compare five curl drives plus either 10 or 3, with five passive dorsal returns. Check that the motor positions remain unchanged. This does not promise that all six driven spools sit on one physical face. If six active on a single face is mandatory, verify the slot map and rerun routing selection before threading. The other six mechanisms must not impose hidden powered holding or locked-spool drag. Disconnecting motor power alone is inadequate. Compare one passive return at a time before testing all five together. Confirm repeated release and return under the gauge. Do not count a motor as removable if it supplies preload or reset.

## 8. Build and measurement plan

- Rigid board, two fitted housing supports, straps or existing rigid mounting points, crossbar on two adjustable supports, shims, clamps, ruler, webcam mount, diffuse lighting and plain background. Confirm housing width, depth, mounting holes, hand length, palm width, printer volume and full motion envelope. Use PLA for a single-piece relaxed receiving hand. No sensors in receiver, silicone, articulated joints or pressure glove. Measure deflection of the mount against a fixed visual reference.
- Aim a fixed webcam obliquely from the clear side. Track the **DexKit** hand under the receiver. Use markers on visible segments plus fixed calibration points. A single camera measures projected motion only. Add a synchronized second view for depth or occlusion. Never label hidden contact from projected overlap. Score it unknown. If key features remain hidden, change the setup before trials.
- With power off verify clearance and a safe release path. Use supervised conservative controller limits, accessible cutoff, no human hands in the workspace, no driving into a rigid stop. Stop on stall, line escape, unexpected heating, binding, anchor movement or inability to return. Confirm applicable fair approvals and prior-work disclosure before collection. Keep this experiment distinct from earlier ISM hardware and AP Research container tests.
- Pilot A vs D × A/L/U/V × free vs gauge × three repeats = **48 attempts**. Start with the free condition. Check camera visibility, unintended contact, clearance, stability, return drift and whether the gauge actually constrains a meaningful motion. A hand hovering above the robot with no interaction cannot support a contact claim.
- Main scope A–D × 24 × ten constrained attempts = **960 attempts**. E adds 240 for the earlier 1,200 plan. One matched passive mode adds 240 more. A full free-condition comparison doubles those counts. Prioritize a passive comparison over optional roll. A valid smaller option is five blocks of one attempt per letter per mode with uncertainty reported. Keep free-condition claims limited to the letters actually compared.
- Use randomized letters within blocks, counterbalance mode order, distribute repeats across sessions, standardize neutral start, hold time, receiver height and hand positioning. Separate calibration from evaluation. Allow equal tuning effort per mode. Keep impossible letters in the denominator. Record occlusions separately and report conservative sensitivity counting them as failures.
- Suggested log fields: session, block, trial, routing_version, mode, active_IDs, powered_hold_IDs, passive_returns, wrist, gauge_gap_mm, requested_letter, previous_letter, command_time, hold_window, video, visible_features, pose_pass, contact_evidence, reset_error, abort_reason.
- Primary metric: fraction of 24 letters meeting predefined geometric criteria on at least 8/10 constrained attempts. Secondary: within-letter repeatability, free-to-gauge change, successful reset rate, cycle time, and confusion matrix from measured landmarks only. For classification hold out entire sessions, never split frames of one clip across training and testing. Exclude filenames, motor commands, time order and backgrounds as predictors.
- Suggested decision rule to preregister: at least 18/24 repeatable letters and within two letters of D, with no unresolved mechanical stop condition. These are proposed engineering targets, not clinical thresholds. Report raw counts and what changes at stricter thresholds. If nothing qualifies, report that. Compare projected replacement BOMs including passive parts, drivers, supply, printed material, tendon hardware and assembly. Separate test equipment, sunk hardware, installed cost and build-from-scratch cost.
- **Interpretation:** A rigid gauge measures resistance to obstruction and handshape fidelity. Vision cannot establish skin pressure, tactile perception or comprehension. Describe findings as mechanically relevant to tactile fingerspelling. Future human testing requires separate review and community involvement.

## 9. Two-week order of work

Days 1–2: measure geometry, check controller status, define poses and review fair paperwork. Days 3–4: run candidate search, choose one route and fit the stand. Days 5–6: verify low-load motion and webcam visibility. Day 7: 48-attempt pilot and freeze criteria. Days 8–10: randomized main blocks. Day 11: matched passive comparison if ready. Days 12–14: inspect errors, analyze cost versus coverage, archive raw data and prepare poster. If the hand is delayed, prioritize geometry, simulation, synthetic tracking checks and analysis scripts. Never present simulated trials as physical results.

## Appendix — reproduce the initial screening

Save the block as screen.js and run `node screen.js`. Columns are ratio and the three table scores. The seed fixes all synthetic draws. Proximal and distal stiffness are each uniform 0.75–1.25, distal transmission 0.85–1 and shared resistance 0–0.12. Assumed targets in order are straight, partial, closed, hook and knuckle-dominant. No packages or hardware required.

```js
// Node 18+. Abstract two-zone finger. Units are normalized, not motor commands.
let seed=7503
const rand=()=> (seed=(1664525*seed+1013904223)>>>0)/4294967296
const draws=Array.from({length:2000},()=>[.75+.5*rand(),.75+.5*rand(),.85+.15*rand(),.12*rand()])
const poses=[[0,0],[.45,.45],[.9,.95],[.15,.85],[.85,.15]]
for(const ratio of [.5,.75,1,1.25,1.5,2]){
 let a=Math.SQRT2/Math.hypot(1,ratio),b=a*ratio
 let err=poses.map(([x,y])=>{
  let sum=0
  for(let [kp,kd,f,drag] of draws){
   let best=Infinity
   for(let i=0;i<=120;i++){
    let t=i/100
    let p=Math.min(1,Math.max(0,(a*t-drag)/kp))
    let d=Math.min(1,Math.max(0,(b*t*f-drag)/kd))
    best=Math.min(best,((p-x)**2+(d-y)**2)/2)
   }
   sum+=best
  }
  return sum/draws.length
 })
 const rms=w=>Math.sqrt(err.reduce((s,v,i)=>s+v*w[i],0)/w.reduce((s,v)=>s+v))
 console.log(ratio,...[[1,1,1,1,1],[1,1,1,3,1],[1,1,1,1,3]].map(w=>rms(w).toFixed(4)))
}
```
