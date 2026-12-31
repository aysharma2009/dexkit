# R10 | Which targets are distinct, and can calibration recover D and O?

**B12 leads with 12 unique static targets out of 24.** A07 and C07 each achieve 11 with seven hand drives. Their available letters differ. A07 retains D and C07 retains R. With a separate command tuned to each stiffness combination, B12 reaches the strict D and O mechanical targets together in 12/15 cases, up from 1/15 with frozen inputs.

The figures below are AI-assisted simulation results. The commands, measurements and thresholds belong to a reduced-order model. Physical pose fidelity and tactile recognition remain unmeasured.

## 1. Distinguishability of the original commands

![R10 comparison of raw and unique scores](r10_raw_vs_unique.png)

The raw handshape score uses the original R09 rubric. Unique credit requires a target pass, failure of every competing static rule on that pose, and more than 5 mm RMS pad-center separation from every other A–Z command. Comparisons include failed target attempts and J/Z starts. Five millimeters is an exploratory separation threshold. The D/O contact band for this table is 0.5 mm.

| Design | Raw /24 | Rule-exclusive /24 | RMS-separated /24 | Unique /24 | Unique fixed /26 | Unique letters |
|---|---:|---:|---:|---:|---:|---|
| B12 | 24 | 13 | 17 | 12 | 12 | A B C D F M O R V W X Y |
| B09 | 24 | 11 | 15 | 10 | 10 | A B C D F M R V W Y |
| C08 | 24 | 13 | 15 | 11 | 11 | A B C D F L M R V W Y |
| D08 | 24 | 12 | 17 | 11 | 11 | A B C D F L R V W X Y |
| A07 | 21 | 12 | 16 | 11 | 11 | A B C D F L M V W X Y |
| C07 | 22 | 12 | 15 | 11 | 11 | A B C F L M R V W X Y |
| F06 | 19 | 9 | 13 | 9 | 9 | A B C F L M R V X |
| C05 | 16 | 8 | 13 | 7 | 7 | A B C F M W Y |
| F04 | 13 | 5 | 6 | 5 | 5 | A B C F L |
| H02 | 7 | 4 | 3 | 2 | 2 | B M |

* **Zero-distance pairs.** G/Q, H/U and K/P need orientation. I/J need trajectory information. Each pair has identical signatures in the R09 command sets. The fixed-axis gate excludes G, H, P, Q, J and Z. Those targets already receive zero static uniqueness credit, so the two unique columns coincide here. In configurations where a base shape also fails, the missing cue is only part of the problem. See [per-pair flags](r10_missing_cues.csv).
* **H02.** N, S and T all satisfy X. C is 3.681 mm from its failed L command, and X is 4.711 mm from its failed O command. Excluding failed neighbors changes H02 from 2 to 4. The other nine rankings are unchanged. See [neighbor sensitivity](r10_neighbor_scope.csv).
* **B12 versus C08.** B12 has 16 additional directed rule matches across 11 passing static poses. In particular, its E pose also meets M and N. C08's S and X are only 4.944 mm apart. At 1–3 mm RMS, B12 and C08 tie at 12. At 5 mm B12 leads alone. At 10 mm it retains 11. See [threshold sensitivity](r10_separation_sensitivity.csv).
* **Scope.** The scores concern one frozen command for each letter. They do not bound the number of distinguishable poses under a future separation-aware optimization. The pre-existing handshape rules can overlap even when the actual optimized commands differ appreciably.

## 2. Retuning each stiffness and contact band

![D and O frozen and calibrated survival](r10_DO_comparison.png)

Each entry is frozen → retuned, out of the same 15 conditions. The last column applies the additional uniqueness gates to the best mechanical command at 0.5 mm. It compares the retuned D and O with each other and with the 24 other frozen commands at the same stiffness.

| Route | Letter | 0.5 mm | 1 mm | 2 mm | 5 mm | Retuned and unique at 0.5 mm |
|---|:---:|---:|---:|---:|---:|---:|
| B12 | D | 1 → 12 | 1 → 12 | 1 → 12 | 1 → 12 | 12 |
| B12 | O | 1 → 12 | 1 → 12 | 1 → 12 | 1 → 12 | 10 |
| C08 | D | 1 → 9 | 1 → 11 | 1 → 12 | 1 → 12 | 9 |
| C08 | O | 1 → 6 | 1 → 8 | 1 → 9 | 1 → 12 | 0 |
| D08 | D | 1 → 9 | 1 → 9 | 1 → 12 | 1 → 12 | 9 |
| D08 | O | 1 → 6 | 1 → 8 | 1 → 9 | 1 → 12 | 0 |
| A07 | D | 1 → 10 | 1 → 11 | 1 → 12 | 1 → 12 | 10 |
| A07 | O | 1 → 6 | 1 → 8 | 1 → 9 | 1 → 12 | 0 |
| C07 | D | 0 → 0 | 0 → 0 | 0 → 4 | 0 → 10 | 0 |
| C07 | O | 0 → 0 | 0 → 0 | 0 → 4 | 0 → 12 | 0 |

**Calibration recovers much of the lost reach.** B12 passed both targets at all three palm settings for E = 0.52, 0.8, 1 and 1.25. At E = 1.92, all five designs missed both letters across all palm settings and tolerances. Even at 5 mm, the closest of these high-stiffness attempts exceeded a spatial limit by 5.072 mm. Ring contact was the worst constraint in 21 of the 30 high-stiffness 0.5 mm searches. The finite search and assumed force limits leave physical impossibility unresolved.

**O remains ambiguous on the lower-count finalists.** All six mechanically passing strict O commands in each of C08, D08 and A07 also matched N. At that band, C07 had no mechanically passing D or O. For B12, two of the twelve passing O commands also matched other rules. An additional check paired every saved D restart with every saved O restart in the same condition. B12 had a unique pair in all twelve reachable cases. None of the four lower-count candidates had one at 0.5 mm. This secondary selection used the same 12 × 12 candidates, with no extra searches. See [joint choices](r10_joint_choices.csv).

**Interpretation.** R09's frozen 1/15 result understated reach with material-specific tuning. Exact in-model tuning still depends on modeled stiffness and routing. A mechanically successful O can remain ambiguous under the letter rules. Human tactile confusion cannot be inferred from these tests.

## Audit trail

The 600 matched comparisons used 7,200 searches, 27,820,800 trial evaluations and 172,800 dense population checks. All 260 nominal pose and overlap records, 120 strict nominal restart vectors, 600 frozen comparisons and all matrix entries were checked. The [failure log](r10_DO_failures.csv) contains 568 frozen and 238 calibrated failed cases, with signed geometry and separate angle and strain margins. Positive values exceed a threshold.

[Methods and reproduction](README.md) · [Verification](validation.log) · [Nominal pair matrices](r10_rms_nominal.csv) · [All 600 comparisons](r10_DO_calibrated.csv)
