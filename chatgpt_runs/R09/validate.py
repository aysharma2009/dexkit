"""Independent bookkeeping and numerical checks on the completed R09 exports."""
import csv
import collections
import math
import itertools
from pathlib import Path
from string import ascii_uppercase as AZ
from analyze import MATERIALS,TOLERANCES
def read(file):
    with open(file) as f:
        yield from csv.DictReader(f)
def identity(r):
    return (r['config'],r['letter'],int(r['seed']))
def check():
    configs={r['config']:r for r in read('configurations.csv')}
    assert len(configs)==96
    keys=set()
    for key,c in configs.items():
        active=set(map(int,c['active_ids'].split()))
        assert len(active)==int(c['n']) and active<=set(range(12))
        flex={int(c[j+'_driver']) for j in ['thumb','index','middle','ring','pinky']}
        assert flex-{-1}==active.intersection([0,2,4,6,8])
        assert (c['id11']=='off')==(11 not in active)
        assert (c['id9']=='off')==(9 not in active)
        effective=tuple(v for k,v in c.items() if k!='config' and
                 not (k in ['ring_gain','pinky_gain'] and c[k.replace('gain','driver')]=='-1'))
        assert effective not in keys
        keys.add(effective)
    controls={}
    for r in read('r09_starts.csv'):
        k=identity(r)
        assert k not in controls
        active=set(map(int,configs[k[0]]['active_ids'].split()))
        assert all(0<=float(r['u'+str(i)])<=int(i in active) for i in range(12))
        controls[k]=r
    assert set(controls)==set(itertools.product(configs,AZ,range(101,113)))
    print(len(controls),'complete search records, inactive inputs all zero')
    selected={(r['config'],r['letter']):int(r['seed']) for r in read('r09_commands.csv')}
    assert len(selected)==96*26
    olddir=Path('pilot')
    if (olddir/'r09_starts.csv').exists():
        original={r['config']:r for r in read(olddir/'configurations.csv')}
        same={k for k in configs if configs[k]==original[k]}
        matched=0
        for r in read(olddir/'r09_starts.csv'):
            if r['config'] in same:
                assert controls[identity(r)]==r
                matched+=1
        assert matched==len(same)*26*12
        print(matched,'start records exactly repeated in pilot across',len(same),'matching configurations')
    support=collections.Counter()
    totals=collections.Counter()
    nominal={}
    cells=0
    for k,group in itertools.groupby(read('r09_grid.csv'),key=identity):
        trial=list(group)
        assert [(float(r['E']),float(r['palm'])) for r in trial]==MATERIALS
        cells+=len(trial)
        assert k in controls
        c=controls[k]
        for j in 'IMRP':
            d=math.dist([float(c['T_'+a]) for a in 'xyz'],[float(c[j+'_'+a]) for a in 'xyz'])
            assert abs(d-18-float(trial[7]['gap_'+j]))<1e-9
        if selected[k[:2]]!=k[2]: continue
        for r in trial:
            contacts={'A':'I','E':'M','F':'I','W':'P','D':'MRP','O':'IMRP'}.get(k[1],'')
            gap=max((abs(float(r['gap_'+j])) for j in contacts),default=-1)
            assert gap==float(r['contact_abs_mm'])
            clear=float(r['min_distal_mm'])>=13 and float(r['noncontact_worst_mm'])<=0
            good=clear and float(r['angle_margin_rad'])<=0 and float(r['strain_margin'])<=0
            for t in TOLERANCES:
                passed=good and gap<=t
                key=(*k[:2],t)
                support[key]+=passed
                if r==trial[7]:nominal[key]=passed
                totals[k[0],t]+=passed
    assert cells==449280
    print(cells,'dense replays,',cells*4,'tolerance assessments')
    matrix=list(read('r09_letter_matrix.csv'))
    assert len(matrix)==9984
    sets=collections.defaultdict(set)
    for r in matrix:
        t=float(r['tol_mm']); c=r['config'];l=r['letter'];k=(c,l,t)
        assert (r['pose']=='PASS')==nominal[k]
        assert int(r['robust_of_15'])==support[k]
        if r['pose']=='PASS':sets[c,t].add(l)
        assert (r['fixed26']=='PASS')==(nominal[k] and l not in 'GHPQJZ')
        assert int(r['seed'])==selected[c,l]
        if t>.5:
            prior=TOLERANCES[TOLERANCES.index(t)-1]
            assert support[k]>=support[c,l,prior]
            assert nominal[k]>=nominal[c,l,prior]
    summary=list(read('r09_summary.csv'))
    assert len(summary)==384
    for row in summary:
        c=row['config'];t=float(row['tol_mm']);n=int(row['n'])
        full=sets[c,t]
        assert int(row['robust_cells'])==totals[c,t]
        for scope,metric,excluded in [('shape','shape24','JZ'),('fixed','fixed26','GHJPQZ'),('full','full26_with_mount','')]:
            hits=full-set(excluded)
            assert len(hits)==int(row[metric]) and set(row[scope+'_kept'])==hits
        for ratio,numerator,denominator in [('fixed26_per_n','fixed26',n),('shape24_per_n','shape24',n),
            ('fixed26_per_n_plus_roll','fixed26',n+1),('full26_per_total_dofs','full26_with_mount',n+5),
            ('robust_cells_per_n','robust_cells',n)]:
            assert float(row[ratio])==int(row[numerator])/denominator
    for t in TOLERANCES:
        winners=[x for x in summary if x['rank']=='1' and float(x['tol_mm'])==t]
        assert len(winners)==12
        for curr,prev in zip(winners,winners[1:]):
            for key,col in [('shape','shape24'),('fixed','fixed26'),('full','full26_with_mount')]:
                assert int(curr['gain_'+key])==int(curr[col])-int(prev[col])
    regress=list(read('r09_regression.csv'))
    assert len(regress)==312
    print('Max R08 vs R09 position error (mm)',max(float(x['max_position_difference_mm']) for x in regress))
    print('PASS: candidate identities, margins, replay support, mount credit, ratios, gains and thresholds')
if __name__=='__main__':check()
