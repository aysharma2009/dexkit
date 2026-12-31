# DexKit research history

Dr. Jonathan P. King created the baseline CMU DexKit hand. The subsequent routing proposals, simulations and analyses are AI-assisted student research.

The stage order follows the recovered work. Publication commits were made during archival. The first six entries are excerpts of previously reported results. Their source packages were unavailable. All counts that follow are simulated unless explicitly labeled as hardware observations. No recognition rates are inferred.

[File exclusions](LARGE_FILES_INDEX.md) · [Archive layout](R14A/README.md) · [Latest stitch card](R14/print/R14_stitch_card.pdf) · [Original research log](RESEARCH-LOG.md)

## [R01](R01) · Approximate geometry (reported only)

Approximate geometry, six layouts, eight configurations, 24 static targets. Reported 12/7 motors 58.3% each, six with sweep 54.2%, six with spacing and five motors 12.5% each. Thumb rest mattered.

## [R02](R02) · Photo-scaled hand and forearm (reported only)

Photo scaling, 483,840 cases reported. Same order 39.7%, 39.7%, 36.3%, 9.9%, 9.9%. Balanced 39.7%, base-heavy 9.6%, tip-heavy 10.8%, modified leverage 40.0%. Check flange clearances.

## [R03](R03) · Dorsal motor reassignment (reported only)

From 39.7%, repurposing 7 gave 43.1%, 5 gave 42.4%, both 45.8%, weak return with both 40.6%.

## [R04](R04) · F and W scoring revision (reported only)

23 configurations, 376,832 cases reported. Revised F/W scoring. F 1.2% to 58.4% with thumb shift, separate curl test roughly 1% to 62%. W 80.3%. D/O unresolved. Bench synthetic only.

## [R05](R05) · STEP-based geometry (reported only)

STEP-based F 89.9%, W bending sensitive, greater thumb–pinky separation than R04. D/O unresolved.

## [R06](R06) · Continuous foam pass (reported only)

Continuous foam reported. X 10.21° to 10.19°, K 21.26° to 15.36°. Verify reported 27.8% from raw values because rounded values give 27.75% approximately. F some contact, W palm sensitive. D/O zero reported passes with unknown denominators. Verify what 1,024 variations means. No 26-letter score. Physical performance [UNKNOWN / NOT YET MEASURED].

## [R07](R07) · Recover sources and screen D and O

The recovery captured a partial prior thread. Original attachment bytes were unavailable. The geometry screen used a two-solid alternate STEP. The first CAD API call failed and was corrected. All eight random screens failed. In the combined geometric search both D runs passed and O still missed by about 1.53 mm. This did not isolate the historical R06 failure.

## [R08](R07/R08) · Test continuous bending, contact and dense collisions

Revised palm coupling and route offsets enabled simulated contact. A denser collision check rejected five initial static poses. Layout 206 scored 21/24 raw and 246 scored 24/24, with 18 and 20 respectively on the fixed 26-target test. Only two layouts received the tight check. Search budgets differed.

## [R08A](R07/guide) · Draft the reversible pinky comparison

The proposed retrofit compared centered and shifted lines using a removable cap. The blank recording sheet carries no physical measurements. This earlier proposal predates the zero-new-materials design.

## [R09](R09) · Compare 12 to 1 hand drives with matched search budgets

Five redundant subsets prompted a revised schedule. Pilot and final attempts are preserved subject to the size limit. Across 96 layouts the first eight-drive leader to cover every static shape was C08. Its fixed result was 20/26. The modeled 26/26 result required extra mount axes. H02 passed overlapping shape rules.

## [R10](R10) · Separate competing rules and retune D and O

A 5 mm RMS and rule-exclusivity test reduced B12 from 24 raw to 12 unique static shapes. A07 and C07 each had 11 and H02 had two. At a 0.5 mm contact tolerance B12 D and O each rose from 1/15 frozen to 12/15 retuned. C07 scored 0/15 for both after retuning at that tolerance.

## [R10A](FINAL_PAPER) · Preserve the paper draft and bench recording sheets

This draft froze the R01–R10 account before the subsequent motor-map corrections. The bench form and judge questions are included as written. Empty or marked fields are requests for evidence. No new trial is claimed.

## [R11_HW10](R11_HW10) · Test constrained motor subsets with IDs 0 and 2 unavailable

The historical controller assignment yielded B and F at ten drives. The study preserved the initial screen, refinement, failures, witnesses and normalized inputs. Backward bending exposed a weakness in the rubric. The later physical map changed the interpretation. The CSV is simulation output with no safe motor conversion.

## [R11A](DEXKIT-PROJECT-OVERVIEW.md) · Record the project handoff and open questions

The overview summarizes the conflicting constraints and unresolved measurements through R11. Its recommended next steps reflect the evidence available then.

## [R12](R12) · Compare old and proposed 6 + 6 routing

The physical map and prior bench observations informed a proposed zero-new-parts design. OLD12 scored 19/24 and NEW12 scored 23/24. O still failed. Raw frozen survival fell from 108 to 94 of 360 while retuned survival rose from 241 to 276. The proposal itself was simulated.

## [R13](R13) · Bound backward bending and rank independent routes

The original rule admitted extreme backward bends. The bounded model selected N08_37 with eight lines, 24/24 raw and 20/24 upright distinct. Frozen and retuned counts were 105 and 288 out of 360. Both D and O survived just 1/15 frozen. The older 70-row hardware log supplies context about the earlier hand only.

## [R14](R14) · Challenge the eight-line design and publish stitch targets

PINK moved the pinky route and kept 24/24 raw and 20/24 upright distinct in the primary run. Raw counts increased to 108/360 frozen and 289/360 retuned. Retuned upright distinction fell from 235 to 230. One repeat gave 19/24 upright distinct. Optimistic coupling still needed eight sewn legs. No new physical validation or tactile recognition trial occurred.

## [R14A](R14A) · Index the archive and document publication limits

The archive preserves scripts, failed runs, diagnostics, unfilled forms, guides and prior drafts. The GitHub connector rejected the 47,757,232-byte nested Git pack as a single request. Its three pieces retain all bytes. The donor checkout is historical reference material. No motor was operated during archival.
