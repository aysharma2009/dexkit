# DexKit R12 · Reuse the existing twelve tendon paths

**Start with the two back lines, 8 and 4.** The field guide shows the complete proposed 6 + 6 layout. An intermediate version changes only those two lines. It kept the same number of distinct static shapes as the full ten-drive redesign and passed more stiffness cases with fixed inputs. This is an offline engineering study. No hardware was moved. IDs **0 and 2 stay locked off** and roll 12 remains offline. The extra paths for 0 and 2 are drawings only.

[Open the rotatable 3D hand](R12_viewer.html) · [Print the 17-page guide](print/R12_field_guide.pdf) · [Open the CAD overlay](cad/R12_hand_routes.step) · [Read the source audit](audit/SOURCES.md)

## What to do on the hand

Use page 15 to choose a trial, pages 5–6 for the process, pages 7–12 for the line cards and pages 16–17 for close-ups. Disconnect and isolate power before touching a line. Save photos of the original anchors and trace each tube to its actual retainer and pulley. Mark flat rest on both pulley and body before loosening a line. Keep the original route if there is too little material, a blocked port, glued-in tubing that will not lift cleanly or a path that rubs. There are no additions, spacers, holes, splices or substitute materials in this design.

1. **Trace 6 and leave it alone.** The verified record describes ring/middle spread. The picture assumes a pull on the ring side of the middle finger. Trace the real one before laying out 8. Keep 5, 7, 9, 10 and 11 where they work for this first trial.
2. **Dry fit 8 on the middle finger.** From the index-facing side of the middle finger, approach its center near the tip. On page 11, OUT6 is 69.85 mm along the design path from IN1. The proposed exposed tube is 111.13 mm. G1, G2 and G3 sit 18.89, 55.56 and 92.24 mm along that tube from IN1 toward the wrist. Check K and free return. If the installed sheath or line cannot reach without pulling the cloth, keep the old route.
3. **Dry fit 4 along the middle-facing edge of the index.** Aim the line toward the middle base and keep it entirely on the index finger until its tube. On page 12, OUT5 is 57.15 mm from IN1. Proposed exposed length is 104.24 mm, with bridges 17.72, 52.12 and 86.52 mm from IN1. Check that the pads can pass in different depth planes. The tendons themselves should stay separate. Check R against U and V.
4. **Treat the palm changes as a separate trial.** IDs 1 and 3 angle toward the thumb. They helped nominal D in this model. Adding them to 4 and 8 reduced fixed-input survival for I and Y. An extra gain on 11 yielded no new nominal raw shape. Preserve 9 and its reach toward the pinky side without routing it over 7. Do not change all lines at once.
5. **Use the actual finger cot as the anchor datum.** Find the final exit about 3/4 in (19.05 mm) down from the cot tip along the selected side. Count back in 1/4 in (6.35 mm) steps to locate IN1. Under the textile from IN to OUT, outside until the next IN. The knot holds a small bundle of textile fibers. Keep enough line to finish the knot, leave about 1/2 in at the tip, and keep the original pulley wraps. Check the full run before undoing a working knot. No old line is assumed to retain the original roughly 20 in.
6. **Finish only after a successful dry fit.** Put the open tube mouth directly at IN1. Use only existing glue and keep it out of the tube. Check sliding after each bridge has cooled. Match the flat-rest marks. The manual shows 1–2 turns around the pulley, then 2–3 clockwise wraps of the line around the half-seated screw viewed from above. Tighten the screw fully. The 0° reference is a proposed witness mark. Actual travel, force limits, spool radius and safe tick bounds remain **[UNKNOWN / VERIFY ON HAND]**. Do not power from this design or simulation.

## Proposed routing key

Number holes on **each face from pinky toward thumb**, even after turning the hand over. The back picture reads right to left. These port names belong to this design. An actual servo slot number must come from tracing the physical line. If a proposed port would require a crossing or displacing a working line, leave it in place and reconcile the drawing first.

| Port | Controller | Proposed action | Exposed tube, mm | To assumed wrist face, mm | IN to OUT passes |
|---|---:|---|---:|---:|---:|
| P1 | 1 | Pinky inward toward ring | 101.58 | 121.86 | 4 |
| P2 | 3 | Ring slightly toward middle | 112.44 | 132.92 | 5 |
| P3 | 5 | Middle centered | 111.72 | 132.42 | 6 |
| P4 | 7 | Index centered | 111.66 | 132.57 | 5 |
| P5 | 9 | Thumb sweep | 80.12 | 101.16 | 4 |
| P6 | 11 | Deeper thumb curl | 79.05 | 100.10 | 4 |
| D1 | 10 | Pinky return | 112.18 | 133.14 | 3 |
| D2 | 2 | Ring return, locked | 99.55 | 120.53 | 6 |
| D3 | 6 | Spread, preserve existing route | 110.94 | 131.92 | 6 |
| D4 | 8 | Middle progressive return | 111.13 | 132.04 | 6 |
| D5 | 4 | Index diagonal toward middle | 104.24 | 125.08 | 5 |
| D6 | 0 | Thumb helper, locked | 75.46 | 96.25 | 5 |

**These are computed lengths for layout only.** The second length includes an assumed internal span. Neither column gives an installed cut length. The extra inch in the hand manual is an assembly allowance before the forearm is trimmed. Retainer seating, line needed below the wrist, bore path, existing tube length, tube diameter, seam position and knot bulk are **[UNKNOWN / VERIFY ON HAND]**. Geometry is displayed with decimal precision so the proposed paths can be reproduced. The precision of an actual stitch is unknown.

[Front](print/01_palm.png) · [Back](print/02_dorsal.png) · [Wrist table](print/03_wrist_ports.png) · [Old vs. new](print/04_old_vs_new.png) · [Clearance](print/05_clearance.png) · [All static shapes](print/06_simulation.png) · [First changes](print/07_first_changes.png) · [Knot](print/08_knot.png) · [Assembly](print/09_assembly.png)

## Simulation results

| Modeled configuration | Raw /24 | Exclusive /24 | Fixed inputs /360 | Retuned /360 |
|---|---:|---:|---:|---:|
| Current ten usable, reconstructed | 17 | 12 | 91 | 216 |
| **Change 4 and 8 only** | **22** | **13** | **115** | **273** |
| All proposed changes, ten usable | 23 | 13 | 96 | 276 |
| Old 6 + 6, hypothetical | 19 | 11 | 108 | 241 |
| New 6 + 6, hypothetical | 23 | 13 | 94 | 276 |

The two-line trial adds H, K, P, R and U under nominal static rules. It misses D and O. The full ten-drive proposal also passes D, but with fixed inputs D passes only 1/15. Its one retuned O pass also meets M, N and X. At nominal stiffness the ring misses O by 0.247 mm beyond the band and a separate shaft clearance fails. No configuration solves the alphabet. The strongest nominal exclusive count shown is 13/24. The new ten-drive exclusive set is B, C, D, E, F, I, L, M, R, V, W, X and Y. J and Z, wrist orientation, tactile recognition and physical release lag were outside this static test.

The full 12-drive comparison is a counterfactual. Original 0 and 2 functions are undocumented. Both layouts share the same assumed motor capacity. No evidence here justifies unlocking them. The old model uses reconstructed roles. The new model uses some geometric offsets plus assumed gains. It cannot predict the actual output angle of a particular sewn tendon.

[Methods and failure analysis](sim/METHODS.md) · [Configuration summary](sim/summary.csv) · [Change one group at a time](sim/isolation_summary.csv) · [24-letter comparison](sim/comparison.csv) · [D/O residuals](sim/DO_contacts.csv) · [Full trial records](sim/detail.csv)

## What the CAD establishes

The named native RSS part was present. A matching RSS STEP was unavailable. The reference used was the local R07 **Hand Surface with Wrist Mount v2 v2.step**. Its match to this particular hand is **[UNKNOWN / VERIFY ON HAND]**. The original wrist geometry lacks traceable internal channels. All dorsal routing and the through-insert spans are explicit proposals. The STEP reimport found the two original solids, 12 additional spline edges and 178 station vertices. No new solids were introduced.

* The [main STEP](cad/R12_hand_routes.step) contains the reference plus named curves and station groups. Enable wire and point display. If the importer suppresses them, open the [curve-only STEP](cad/R12_paths.step) and [points-only STEP](cad/R12_stations.step) in the same coordinate frame or use the offline viewer. Drag to rotate, select an ID and enable See through for the assumed wrist span.
* X increases toward the fingertips, Y toward the back, Z toward the pinky. Each route starts at X = 25 mm, Y = −17 or +17, Z = +10, +6, +2, −2, −6 or −10. Emergence at X = 45 is assumed. The forearm mesh supports the 4 mm pitch. The registration, face alignment, exit X and channel shape are hypotheses.
* [Parametric curves](cad/routes.py) use cubic splines, a 0.2 mm mesh-depth grid, a smoothed surface projection and a nominal 1 mm Y display offset tapering to the stitch. The small negative offsets in [routes.csv](cad/routes.csv) indicate local intersection with the unsmoothed envelope. The paths represent surface traces. Textile thickness, actual needle depth and a tube's outer surface are unknown. Sewing depth is deliberately encoded as alternating intervals, never as an invented penetration depth through foam.
* [Wrist ports](cad/wrist_ports.csv), [all stations](cad/stations.csv), [stitch sequence](cad/stitch_sequence.csv) and [sampled paths](cad/centerlines.csv) use mm. The 178 stations comprise 12 port points, 12 assumed exits, 36 proposed bridge centers and 118 holes including 12 final anchors. Negative distances from IN1 run toward the wrist. The printed cards use positive distances in the named direction. Each bridge center lies at 17%, 50% or 83% of the exposed run from IN1. The count and positions are proposed, with no specified bridge width. The offset column is the signed projection against the design digit axis, positive toward the pinky. Actual offsets require confirmation on the unpowered hand.
* [Clearance and friction review](cad/clearance_friction.csv) and [all 66 pairs](cad/pair_clearance.csv) record unloaded geometry. The 30 same-face cubic projection pairs have no centerline intersection. The closest exposed centers are 2 and 6 at 4.104 mm. The closest complete curves are 4 and 0 at 3.877 mm inside an assumed span. On the palm, the 7/9 separation improved from 3.610 to 4.156 mm after redirecting 9. The 9/11 spacing is also 4.156 mm. Pair 1/3 gives 4.374 mm and 4/8 gives 4.288 mm. Approximate edge clearance is center separation minus half the sum of the two outside diameters, before allowing for glue and movement.
* Curve radius is speed cubed divided by the magnitude of the cross product of first and second derivatives. Sampling is about 0.05 mm along X. The tightest trial bend is 6.56 mm on 10, at 82.08 mm from IN1. Line 0 has 6.79 mm. The integrated absolute turn in radians is a geometric friction indicator only. Line 7 has the most turning. An actual allowable radius, moving clearance, friction force, spool travel and tube-mouth gap are **[UNKNOWN / VERIFY ON HAND]**. Target mouth gap is zero. Do not force a tighter bend on a working line.

## Reproduce

Run from this R12 directory. The original Mac used Python 3.11.9 with NumPy 2.4.6, SciPy 1.17.1, Pillow 13.0.0 and cadquery-ocp-novtk 8.0.1.1.0. The STEP script uses the Python Open CASCADE bindings from CadQuery. The print script uses system Python with PyMuPDF 1.24.11, ReportLab 5.1.0 and macOS Arial. C++ used Apple Clang 17. Commands rebuild local outputs. Keep the original package if comparing a modified path.

~~~sh
p=../R07/.env/bin/python
"$p" cad/routes.py
"$p" cad/check.py
"$p" cad/export_step.py
"$p" cad/name_steps.py
"$p" audit/verify_step.py
"$p" cad/shade.py
"$p" cad/viewer.py
(
  cd sim
  python3 make_model.py
  clang++ -O3 -std=c++17 -pthread simulate.cpp -o simulate
  ./simulate 2>run.log
  python3 isolate.py 2>isolate.log
  python3 verify_more.py >validation.log
)
python3 print/build.py
python3 audit/package.py
~~~

For a standalone copy set p to a Python interpreter with the CAD dependencies above. The included reference meshes and depth grid support CAD regeneration. The print rebuild requires the original local PDFs and screenshots under the folder in [the audit](audit/SOURCES.md). The existing PDF and viewer work offline without them. Optional source checks on the original workspace use `python3 audit/evidence.py` and `"$p" audit/fit_ports.py`. Change the waypoint table and axis assumptions in [routes.py](cad/routes.py) to fit a measured hand. After changing geometry review every role, gain, label and interpretation manually. Printed narrative and historical findings are specific to this revision.

## Research record

1. Reviewed the motor map, manuals, screenshots, procurement files, partner material, mail, real-hand log and earlier geometry and solver files. The file inventory and limitations are in [SOURCES.md](audit/SOURCES.md).
2. Fitted the two forearm rows, made an initial route set, found the close 7/9 pair and saved [first pair distances](audit/first_pairs.csv) and [first lengths](audit/first_routes.csv). Revised the turn and checked the exported curves.
3. Evaluated old and new layouts and two cup controls. Tested six partial revisions at all settings to separate the effects. Found that the new full model still misses nominal O. The [search completeness check](sim/transfer.csv) shows a retuned O missed by the twelve-input search.
4. Rechecked seeds, locks, signed results, station spacing, projection crossings, rendered guide pages, viewer and STEP imports. AI assistance was used for file review, CAD, scripting, modeling, analysis and writing. The owner supplied the hardware and historical records. No physical result was generated by this study.
