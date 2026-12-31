"""Cross-check the two analyses against prior exports and direct recomputation."""
from pathlib import Path
import hashlib, itertools, json, math, collections
from separation import (CONFIGS, RETUNE, AZ, STATIC, FIXED, CELLS, BANDS, read,
                        group_signatures, SEPARATION_MM, PAD_KEYS)
from calibration import cell_key

def close(a,b):
    assert math.isclose(float(a),float(b),abs_tol=1e-10,rel_tol=1e-12),(a,b)

def compare_pads(a,b):
    for col in PAD_KEYS:
        close(a[col],b[col])

def check_geometry():
    commands={(r['config'],r['letter']):r for r in read('inputs/r09_commands.csv')}
    rubrics={(r['config'],r['pose']):r for r in read('inputs/r09_overlap.csv')}
    old={(r['config'],r['letter']):r for r in read('inputs/r09_letter_matrix.csv')}
    report={r['config']:r for r in read('r10_distinguishability.csv')}
    signatures=group_signatures()
    assert len(signatures)==150 and set(report)==set(CONFIGS)
    matrix={(r['config'],float(r['E_scale']),float(r['palm']),r['letter']):r for r in read('r10_rms_matrix.csv')}
    detail={(r['config'],float(r['E']),float(r['palm']),r['letter']):r for r in read('r10_nearest.csv')}
    assert len(matrix)==len(detail)==3900
    for c in CONFIGS:
        raw=unique=fixed=0
        for l in AZ:
            k=c,l
            r=signatures[c,1,1][l]
            compare_pads(commands[k],r)
            close(old[k]['signed_worst_mm_eq'],r['worst_mm_eq'])
            assert r['other_static_rules']==rubrics[k]['other_static_tests_passed']
            assert (float(r['worst_mm_eq'])<=0)==(old[k]['pose']=='PASS')
            if l in STATIC and old[k]['pose']=='PASS':
                raw+=1
                credit=not rubrics[k]['other_static_tests_passed'] and min(
                    float(matrix[c,1,1,l][x]) for x in AZ if x!=l)>SEPARATION_MM
                unique+=credit
                fixed+=credit and l in FIXED
        assert (raw,unique,fixed)==tuple(int(report[c][j]) for j in ('raw_shape24','unique_shape24','unique_fixed26'))
        for e,p in CELLS:
            group=signatures[c,e,p]
            for l in AZ:
                row=matrix[c,e,p,l]
                values=[]
                for other in AZ:
                    dist=math.dist([float(group[l][j]) for j in PAD_KEYS],
                                   [float(group[other][j]) for j in PAD_KEYS])/math.sqrt(5)
                    close(dist,row[other])
                    close(row[other],matrix[c,e,p,other][l])
                    if other!=l:values.append(dist)
                close(min(values),detail[c,e,p,l]['nearest_mm'])
    print('PASS 260 nominal R09 poses, all strict rule overlaps, 3,900 nearest neighbors, 101,400 matrix entries')
    for r in read('r10_missing_cues.csv'):
        assert float(r['distance_mm'])==0
    print('PASS all 600 structural-pair records have zero RMS')

def check_calibration():
    active={r['config']:set(map(int,r['active_ids'].split())) for r in read('configurations.csv')}
    old={(r['config'],r['letter'],float(r['E']),float(r['palm']),int(r['seed'])):r for r in read('inputs/r09_grid.csv')}
    ref={(r['config'],r['letter'],r['seed']):r for r in read('inputs/r09_starts.csv')}
    selected={cell_key(r):r for r in read('r10_DO_calibrated.csv')}
    assert set(selected)=={(c,l,e,p,t) for c in RETUNE for l in 'DO' for e,p in CELLS for t in BANDS}
    audited={}
    for key,group in itertools.groupby(read('r10_finalists.csv'),lambda r:(*cell_key(r),int(r['seed']))):
        members=list(group)
        assert key not in audited and [int(r['member']) for r in members]==list(range(24))
        for r in members:
            close(r['worst_mm_eq'],max(float(r['spatial_mm']),15*float(r['angle_rad']),50*float(r['strain_margin'])))
        audited[key]=min(float(r['worst_mm_eq']) for r in members)
    assert len(audited)==7200
    failures=set()
    baseline=0
    by_key={}
    for key,g in itertools.groupby(read('r10_attempts.csv'),cell_key):
        c,l,e,p,tol=key
        assert key not in by_key
        rows=list(g)
        f=rows[0]
        assert f['policy']=='frozen' and [int(x['seed']) for x in rows[1:]]==list(range(101,113))
        for row in rows:
            for id in range(12):
                assert 0<=float(row[f'u{id}'])<=int(id in active[c])
            gap=max(abs(float(row['gap_'+d])) for d in ('IMRP' if l=='O' else 'MRP'))
            close(gap,row['contact_abs_mm'])
            close(row['spatial_mm'],max(gap-tol,float(row['noncontact_mm'])))
            close(row['worst_mm_eq'],max(float(row['spatial_mm']),15*float(row['angle_rad']),50*float(row['strain_margin'])))
            if row['policy']=='retuned':
                close(audited[(*key,int(row['seed']))],row['worst_mm_eq'])
                if e==p==1 and tol==.5:
                    prior=ref[c,l,row['seed']]
                    for id in range(12):close(prior['u'+str(id)],row['u'+str(id)])
                    compare_pads(prior,row)
                    baseline+=1
        prior=old[c,l,e,p,int(f['seed'])]
        value=max(float(prior['noncontact_worst_mm']),15*float(prior['angle_margin_rad']),
                  50*float(prior['strain_margin']),float(prior['contact_abs_mm'])-tol)
        close(value,f['worst_mm_eq'])
        best=min(rows[1:],key=lambda x:float(x['worst_mm_eq']))
        chosen=selected[key]
        for policy,item in [('frozen',f),('calibrated',best)]:
            close(chosen[policy+'_worst_mm_eq'],item['worst_mm_eq'])
            close(chosen[policy+'_signed_worst_mm'],item['spatial_mm'])
            assert chosen[policy+'_seed']==item['seed']
            assert (chosen[policy+'_status']=='FAIL')==(float(item['worst_mm_eq'])>0)
            if float(item['worst_mm_eq'])>0:failures.add((*key,policy))
        by_key[key]=f,best
    assert set(by_key)==set(selected) and baseline==120
    assert failures=={(*cell_key(r),r['policy']) for r in read('r10_DO_failures.csv')}
    print('PASS 172,800 dense finalists and 7,200 independent seed winners across 600 cells')
    print('PASS all 120 strict nominal retuned restarts reproduce R09 commands and coordinates')
    print('PASS all 600 R09 frozen comparisons and',len(failures),'failed policy-cell records')
    signatures=group_signatures()
    for (c,l,e,p,t),row in selected.items():
        for i,policy in enumerate(['frozen','calibrated']):
            a=by_key[c,l,e,p,t][i]
            x=[float(a[k]) for k in PAD_KEYS]
            others=[by_key[c,'D' if l=='O' else 'O',e,p,t][i]]
            others.extend(signatures[c,e,p][j] for j in AZ if j not in 'DO')
            nearest=min(math.dist(x,[float(r[k]) for k in PAD_KEYS])/math.sqrt(5) for r in others)
            close(nearest,row[policy+'_nearest_mm'])
            exclusive=float(a['worst_mm_eq'])<=0 and not a['other_static_rules'] and nearest>5
            assert exclusive==(row[policy+'_unique']=='PASS')
    for r in read('r10_DO_survival.csv'):
        sub=[selected[r['config'],r['letter'],e,p,float(r['tol_mm'])] for e,p in CELLS]
        for policy in ['frozen','calibrated']:
            for suffix,out in [('_status','_of_15'),('_unique','_unique_of_15')]:
                assert int(r[policy+out])==sum(row[policy+suffix]=='PASS' for row in sub)
    print('PASS both D/O overlap filters and survival counts at all four tolerances')

def main():
    if Path('../R09/r09.cpp').exists():
        for name,digest in json.loads(Path('inputs/r09_sha256.json').read_text()).items():
            with (Path('../R09')/name).open('rb') as stream:
                assert hashlib.file_digest(stream,'sha256').hexdigest()==digest
        print('PASS original R09 input hashes')
    check_geometry()
    check_calibration()
    for name in ['r10_raw_vs_unique','r10_DO_comparison']:
        assert Path(name+'.png').read_bytes().startswith(b'\x89PNG')
        assert Path(name+'.pdf').read_bytes().startswith(b'%PDF')
    print('PASS both plot formats')
if __name__=='__main__':
    main()

if __name__=='__main__':
    lines=[s for s in Path('RESULTS.md').read_text().splitlines() if s.startswith('| ')][1:]
    assert len(lines)==21
    for r,line in zip(read('r10_distinguishability.csv'),lines[:10]):
        vals=[x.strip() for x in line.split('|')[1:-1]]
        assert vals[:-1]==[r[k] for k in 'config raw_shape24 exclusive_rule24 rms_separated24 unique_shape24 unique_fixed26'.split()]
        assert vals[-1].replace(' ','')==r['unique_static_letters']
    summary={(r['config'],r['letter'],float(r['tol_mm'])):r for r in read('r10_DO_survival.csv')}
    for line in lines[11:]:
        vals=[v.strip() for v in line.split('|')[1:-1]]
        for t,cell in zip(BANDS,vals[2:6]):
            r=summary[vals[0],vals[1],t]
            assert cell==r['frozen_of_15']+' → '+r['calibrated_of_15']
        assert vals[-1]==summary[vals[0],vals[1],.5]['calibrated_unique_of_15']
    print('PASS both RESULTS tables')
