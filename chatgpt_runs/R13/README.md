# R13 · Build the eight-tendon hand

| Controller | Face and proposed port | Decision | What to do, first hole → knot |
|---:|---|---|---|
| 0 | Back D6 | **LEAVE UNSTRUNG** | Preserve the existing line. Leave the port empty. |
| 1 | Palm P1 | **REDESIGN** | Pinky toward ring. Start 5.3 mm toward the thumb, end 4.2 mm toward the thumb. Use five passes to include the outer palm. |
| 2 | Back D2 | **LEAVE UNSTRUNG** | No ring return. Keep its parts. |
| 3 | Palm P2 | **REDESIGN** | Ring toward middle. Start 0.7 mm toward the thumb, finish at center. |
| 4 | Back D5 | **REDESIGN** | Aim the index toward the middle. Start 6.4 mm toward the pinky and end 5.1 mm that way. Do not cross the web. |
| 5 | Palm P3 | **REDESIGN** | Middle curl, 0.7 → 1.6 mm toward the pinky. |
| 6 | Back D3 | **LEAVE UNSTRUNG** | No separate spread tendon. Check V against U after fitting. |
| 7 | Palm P4 | **REDESIGN** | Index curl, 0.9 → 1.5 mm toward the pinky. |
| 8 | Back D4 | **REDESIGN** | Move the old ring-side line to the back of the middle finger. Start 6.3 mm toward the index and end 1.0 mm that way. |
| 9 | Palm P5 | **KEEP** | Keep the working second thumb line, sweep path and original knot. |
| 10 | Back D1 | **LEAVE UNSTRUNG** | Preserve the pinky return line intact. This build depends on passive reopening. |
| 11 | Palm P6 | **REDESIGN** | Thumb curl, 3.8 → 4.0 mm toward the outside of the thumb, away from 9. |

**Build N08_37.** Six palm lines and two dorsal lines. Use 1, 3, 4, 5, 7, 8, 9 and 11. ID 12 is only the upright spin axis, for nine total powered axes. All twelve hand IDs were eligible in the repaired-hand study. The unused four were omitted by design. This is one proposed build, with no new parts and no cuts. Nothing on the physical hand has been changed.

[Print the 14-page field guide](print/R13_field_guide.pdf) · [Open the rotatable 3D model](R13_viewer.html) · [Open the STEP](cad/R13_hand_routes.step) · [Download the decision table](build_decisions.csv)

**Read the offsets across the finger from its modeled center in a flat view.** They are proposed locations. They are not measured from a seam. Positive angles point toward the pinky along the wrist-to-tip axis. The side is anatomical and does not reverse when you turn the hand over. Both rows count from the pinky edge. Each port name is a routing label, not a motor slot. Trace the existing line to its pulley with power isolated. Do not use a one-position shift.

## Assembly order

1. **Photograph and trace the original hand first.** Disconnect motor power, isolate the supply and unload the line. Mark flat rest at 0° across each spool and body. Verify the existing tube, tendon and glue can be reused without cutting or damaging the skin. If a knot cannot be undone intact, the tube will not reach or a path rubs, leave the working route in place.
2. **Dry fit 8 and 4 first.** Use page 10. D4 carries the new middle return, D5 the diagonal index line. The lines remain separate. Leave the finger web free. Unstring spare drives only after confirming all eight existing lines can reach. Save the loose lines intact away from moving parts.
3. **Keep 9 untouched.** Mark the remaining palm routes from pages 7–9. Work one at a time. Place the last OUT about 3/4 in (19.05 mm) down from the actual cot tip along the chosen side. Count backward in 1/4 in (6.35 mm) intervals to the first IN. Slide the curved needle between textile and foam, then leave the next interval outside. Keep the needle out of the foam. Tie the double constrictor to a small bundle of cloth fibers at the marked final OUT. See the six pictures on page 13.
4. **Match the existing tubes.** The tube mouth meets IN1. G1, G2 and G3 are distances along the exposed tube from IN1 toward the wrist. Each is a short glue bridge from cloth to cloth. Keep both ends clear and check sliding after each bridge cools. These are layout lengths only. Retain existing material and tails. Do not shorten anything to match a CAD number.
5. **Restore the original wraps.** Match the 0° marks. At the existing tangent, wrap the pulley 1–2 times. With the screw started halfway, wrap the line around it 2–3 times clockwise viewed from above. Tighten fully. These counts describe line wraps. Keep the hand unpowered until attachment, free return, travel, force limits and the stop control have been checked. Simulation values cannot be replayed as motor settings.

[Front](print/01_palm.png) · [Back](print/02_dorsal.png) · [Wrist map](print/03_wrist_ports.png) · [Original vs. R13](print/04_old_vs_new.png) · [Sewing sequence](print/05_sewing.png) · [Every stitch](cad/stitch_sequence.csv) · [Angles, lengths and glue distances](cad/routes.csv)

## What the model found

Six fingerspelling labels share three static handshapes under the inherited rules. With no orientation information, the eight-line build passes 24/24 nominal shape rules and separates 18/24 exclusively. The pairs are G/Q, H/U and K/P. Spin about the vertical axis cannot change the direction of the fingers from up to sideways or down. Under the selected orientation convention **G, H, P and Q require pitch**. K and U stay upright. Model B assumes a second mount axis and remains a hypothetical comparison. It adds no parts to the build.

| Simulated configuration | Shape rules /24 | Shape only distinct /24 | Upright distinct /24 | With pitch distinct /24 | Frozen /360 | Retuned /360 |
|---|---:|---:|---:|---:|---:|---:|
| Reconstructed original 12 | 17 | 15 | 15 | 17 | 90 | 228 |
| Best 7 | 21 | 16 | 17 | 20 | 91 | 256 |
| **Selected 8** | **24** | **18** | **20** | **24** | **105** | **288** |
| Best 12 | 24 | 18 | 20 | 24 | 124 | 295 |

Frozen and retuned above count all 24 shape rules × 15 relative stiffness scenarios. The selected build's **upright distinct** survival is 77/360 frozen and 235/360 retuned. With the hypothetical pitch cue it is 102/360 and 283/360. These are simulated geometric tests. There are no physical success rates or tactile recognition measurements.

**Why eight.** It is the smallest sampled count achieving the top raw and distinct scores together. Seven loses K and P with a thumb-to-middle residual of +4.641 mm. R misses its index bend by +4.994° and its largest spatial limit by +1.292 mm. T also overlaps X. Eight achieves 3.0 raw handshapes and 2.5 distinct upright letters per hand tendon. The 6-line and 8-line leaders tie at 2.5 distinct upright letters per tendon, but the six-line leader gives up five of the 20 upright letters. The five-, six- and seven-line leaders also return 3.0 raw shapes per tendon. No exhaustive physical minimum is claimed.

**What four more motors buy.** The independently optimized 12-line design added 19 frozen and 7 retuned shape cells out of 360, with no extra nominal letters. Adding all four to the same eight-line routing instead added 8 frozen and 2 retuned cells. ID 10 alone raised frozen I from 6 to 8 and Y from 6 to 9 of 15. Check passive pinky reopening early. Four fewer HLS3620-C002 units avoid **$160–$212** in a future purchase at the owner's $40–$53 range. Existing motors produce no cash refund when left unstrung.

**The main risks are measurable.** Nominal M/N separation is 5.085 mm, only 0.085 mm over the exploratory cutoff. A [6 mm cutoff](r13_separation_sensitivity.csv) removes both and leaves 18/24 upright and 22/24 with pitch. Restoring the old 4 function lost H, O, R and U. Restoring the old 8 function lost K, P and R. Removing the added palm motion lost O. Halving the transmitted lateral gains lost O and R. These reruns support testing the change on the real hand. They cannot prove the skin transfers the modeled forces.

| Contact band | D frozen /15 | D retuned /15 | O frozen /15 | O retuned /15 |
|---|---:|---:|---:|---:|
| **0.5 mm strict** | 1 | 10 | 1 | 8 |
| 1 mm | 1 | 11 | 1 | 9 |
| 2 mm | 1 | 11 | 1 | 9 |
| 3 mm | 1 | 11 | 1 | 9 |

At nominal stiffness D and O pass the strict test. Their largest absolute contact errors are 0.0367 and 0.0478 mm in the simulation. The wider bands only rescore the saved commands. They allow separation and overlap, so they cannot certify actual compression or contact.

## Files and limits

* [All counts and original control](r13_summary.csv) · [Letter results and signed misses](r13_letters.csv) · [12-versus-8 comparison](r13_best12_comparison.csv) · [Matched controls](r13_controls.csv) · [D/O replays](r13_DO_bands.csv) · [RMS matrices](r13_rms_mm.csv)
* [Methods, sources and assumptions](METHODS.md) · [All 49 primary finalists](sim/bounded/all_finalists.csv) · [All scored cases, compressed](sim/bounded/scored_cells.csv.gz) · [Verification](audit/verification.txt). Use the top-level reports for the selected build. The files immediately under sim/ preserve the comparison with R12's permissive extension rule.
* [STEP curves only](cad/R13_paths.step) · [Station points](cad/R13_stations.step) · [3D pair clearance](cad/pair_clearance.csv) · [Geometry per count](cad/count_leader_geometry.csv). Enable curves and points when importing. The STEP contains the two existing reference solids, eight spline edges and 120 station points including 80 sewing holes and 24 glue centers. There are no added solid parts.
* The local R07 hand STEP is a substitute for the unverified native RSS model. The wrist spans and original dorsal geometry are reconstructed. The nearest proposed centerlines are 3.926 mm apart on 4 and 8 in the inferred insert region. The tightest modeled tube bend is 9.839 mm. No same-face centerlines cross in the flat drawing. Installed fit, bore mapping, glue width, moving clearance, safe travel and physical return are **[UNKNOWN / VERIFY ON HAND]**.

To reproduce on the original Mac, review [the run script](reproduce.sh) and run it from a copy of R13. It regenerates the results. The included HTML works offline. The original PDF pages and screenshots remain necessary to rebuild the print bundle. This study is AI-assisted.
