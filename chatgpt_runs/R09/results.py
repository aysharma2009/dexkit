"""Write the R09 results page directly from the aggregate files."""
import csv
from pathlib import Path
def read(name):
    with open(name) as f:
        return list(csv.DictReader(f))

summary=read('r09_summary.csv')
winners=[r for r in summary if r['tol_mm']=='0.5' and r['rank']=='1']
out=['''# R09 | Results for the 12-to-1 sweep

**Eight hand motors were sufficient for all 24 nominal static shape tests in four sampled routings.** Those are A08 (R08 design 246), B08, C08 and D08. They all use controller IDs 0, 2, 3, 4, 5, 6, 8 and 10. Each gets 20/26 with axial roll and 26/26 only under the ideal four-axis mount assumption. The maximum conditional coverage thus takes 13 modeled actuators in this architecture. The true physical minimum is unknown.

## Leaders at 0.5 mm

All counts use eight variants per hand motor count and 12 starts per letter. Static is out of 24. Fixed and mounted are out of 26. Robust is the number of successful mounted letter-condition cells out of 390. Gains compare the adjacent leaders as the count increases. The original quantities and unrounded ratios are in r09_winners.csv.

| Hand | Route | Active IDs | Static | Fixed | Mount | Static / hand | Fixed / hand | Fixed / incl. roll | Mount / total | Robust | Robust / hand | Static gain |
|---:|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|''']
for r in winners:
    cols=['n','config','active_ids','shape24','fixed26','full26_with_mount',
          'shape24_per_n','fixed26_per_n','fixed26_per_n_plus_roll','full26_per_total_dofs',
          'robust_cells','robust_cells_per_n','gain_shape']
    out.append('| '+' | '.join(f'{float(r[k]):.3f}' if '_per_' in k else r[k] for k in cols)+' |')
out.append('''
## Which design to use for each research comparison

* **H02** gets 7/24 static targets with two hand drives, or 3.50 per hand drive. ID 8 imposes equal flex input on all five digits, and ID 10 sweeps the thumb. The targets are B, C, M, N, S, T and X. The selected N, S and T poses also pass X, a limitation of the current constraints. See r09_overlap.csv. This is a deliberately optimistic low-cost comparison.
* **C07** links middle and ring curl to ID 6. It retains the powered middle return. It covers 22/24 shapes, 18/26 fixed and 24/26 mounted. A separate seven-drive route A07 uses independent curls but omits 5. It covers 21/24, loses K/P/R and retains D/O. A07 maximizes mounted condition passes per hand drive at 107/7.
* **C08 and D08** restore independent ring control. Their respective inward ring weights of 0.18 and 0.20 tie at 114/390 mounted cells and 81/390 fixed cells. C08 wins the alphabetical tiebreak. A08 has 113/390 mounted cells. B12 leads the tested strict pool in total mounted robustness at 142/390. Cell differences on this chosen grid carry no significance test.

## Efficiency and the coverage cliff

The fixed score per actuator including roll peaks at 7/3 for H02 and 14/6 for C05. The mounted peak of 2.00 occurs for C07 and the four complete eight-drive routes. The static envelope loses six targets from four to three motors and again from two to one. F04 gives the index independent flexion while 0 links middle, ring and pinky. H03 spends one drive on spacing and shares all flexion. The envelope loses A, E, F, G, L and Q. In the within-family F04-to-F03 comparison, losing independent index flexion reduces coverage from 13 to 4. Removing sweep from H02 leaves H01 with zero passes. The best single-drive candidate, E01, uses sweep alone and passes B. These comparisons describe the sampled pool and proxy definitions.

## Contact sensitivity

Each value below counts passing cells pooled over 96 configurations × 15 conditions per letter. The same saved inputs are replayed throughout.

| Band (mm) | D / 1440 | O / 1440 | C08 D / 15 | C08 O / 15 | C07 D / 15 | C07 O / 15 |
|---:|---:|---:|---:|---:|---:|---:|''')
for t in ['0.5','1.0','2.0','5.0']:
    rows={r['config']:r for r in summary if r['tol_mm']==t}
    values=[sum(int(r[l+'_of_15']) for r in rows.values()) for l in 'DO']
    values.extend(rows[c][l+'_of_15'] for c in ['C08','C07'] for l in 'DO')
    out.append('| '+t+' | '+' | '.join(map(str,values))+' |')
out.append('''
C08's largest absolute pad gaps are 0.0204 mm (D) and 0.3561 mm (O) at nominal parameters. Every D/O input in this frozen-winner set passes at most one of the 15 conditions, even at 5 mm. C07 misses the strict pinky gap by 0.964 mm for D and 1.013 mm for O. At 5 mm its frozen D pose still violates middle/ring clearance by 0.547 mm, and O violates index/middle clearance by 0.569 mm. Rounding is for display. Use the matrix for individual signed residuals, native units and best-by-band alternative starts.

At 5 mm the four-drive and six-drive static leaders gain one shape each relative to the strict band. Eight is still the first count reaching 24. R09 compares fixed inputs across tolerances. The ranking can change as different inputs survive the material grid.

The overlapping handshape rules and exact mount tracking assumption make these simulation scores optimistic. A pose meeting a rule may still be ambiguous. See README.md for reproducibility and limitations.
''')
Path('RESULTS.md').write_text('\n'.join(out))
