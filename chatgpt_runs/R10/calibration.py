"""Summarize matched frozen vs. from-scratch cell-specific D/O searches."""
from collections import defaultdict
import math
from separation import AZ, RETUNE, BANDS, CELLS, SEPARATION_MM, passed, read, write, status
from separation import group_signatures, signature, rms

def cell_key(r):
    return (r['config'],r['letter'],float(r['E']),float(r['palm']),float(r['tol_mm']))

def reason(r):
    m=float(r['worst_mm_eq'])
    if m==float(r['contact_abs_mm'])-float(r['tol_mm']):
        return 'contact_'+r['contact_digit']
    if m==float(r['noncontact_mm']):
        if r['spatial_rule']=='shaft_clearance':
            return 'clearance_'+r['distal_pair']
        return r['spatial_rule']
    if m==15*float(r['angle_rad']):
        return 'bend_'+r['angle_digit']
    assert m==50*float(r['strain_margin'])
    return 'strain'

def columns(r, prefix):
    vals={'status':status(passed(r)), 'seed':int(r['seed']),
          'worst_mm_eq':float(r['worst_mm_eq']), 'signed_worst_mm':float(r['spatial_mm']),
          'limiting_rule':reason(r),'contact_abs_mm':float(r['contact_abs_mm']),
          'contact_margin_mm':float(r['contact_abs_mm'])-float(r['tol_mm']),
          'contact_digit':r['contact_digit'],'bend_margin_deg':math.degrees(float(r['angle_rad'])),
          'strain_margin':float(r['strain_margin']),'clearance_margin_mm':13-float(r['distal_mm']),
          'distal_pair':r['distal_pair'],'other_static_rules':r['other_static_rules']}
    for j in 'IMRP':
        vals['gap_'+j+'_mm']=float(r['gap_'+j])
    return {prefix+'_'+k:v for k,v in vals.items()}

def transfer_margin(r,tol):
    return max(float(r['contact_abs_mm'])-tol, float(r['noncontact_mm']),
               15*float(r['angle_rad']),50*float(r['strain_margin']))

def main():
    attempts=defaultdict(list)
    frozen={}
    for r in read('r10_attempts.csv'):
        key=cell_key(r)
        if r['policy']=='frozen':
            frozen[key]=r
        else:
            attempts[key].append(r)
    assert len(attempts)==len(frozen)==600
    calibrated={}
    for key,rows in attempts.items():
        assert sorted(int(r['seed']) for r in rows)==list(range(101,113))
        calibrated[key]=min(rows,key=lambda r:(float(r['worst_mm_eq']),int(r['seed'])))
    grid=group_signatures()
    comparisons=[]
    summary=[]
    for config in RETUNE:
        for letter in 'DO':
            for tol in BANDS:
                block=[]
                for e,palm in CELLS:
                    key=(config,letter,e,palm,tol)
                    f,c=frozen[key],calibrated[key]
                    row=dict(config=config,letter=letter,E=e,palm=palm,tol_mm=tol,
                             **columns(f,'frozen'),**columns(c,'calibrated'))
                    row['passing_seeds_of_12']=sum(passed(x) for x in attempts[key])
                    row['change_mm_eq']=float(f['worst_mm_eq'])-float(c['worst_mm_eq'])
                    row['rescued']=int(passed(c) and not passed(f))
                    row['lost']=int(passed(f) and not passed(c))
                    # Secondary diagnostic only. Keep band-specific results in the primary counts.
                    row['best_prior_band_margin_mm_eq']=min(
                        transfer_margin(calibrated[config,letter,e,palm,band],tol) for band in BANDS if band<=tol)
                    for label,policy in [('frozen',frozen),('calibrated',calibrated)]:
                        current=policy[key]
                        center=signature(current)
                        distances=[]
                        for l in AZ:
                            if l==letter:
                                continue
                            other=policy[config,l,e,palm,tol] if l in 'DO' else grid[config,e,palm][l]
                            distances.append((rms(center,signature(other)),l))
                        nearest,name=min(distances)
                        row[label+'_nearest']=name
                        row[label+'_nearest_mm']=nearest
                        row[label+'_unique']=status(passed(current) and not current['other_static_rules']
                                                      and nearest>SEPARATION_MM)
                    row.update({f'calibrated_u{j}':float(c[f'u{j}']) for j in range(12)})
                    block.append(row)
                comparisons.extend(block)
                def count(col):
                    return sum(r[col]=='PASS' for r in block)
                summary.append(dict(config=config,letter=letter,tol_mm=tol,
                    frozen_of_15=count('frozen_status'),calibrated_of_15=count('calibrated_status'),
                    gain=sum(r['rescued']-r['lost'] for r in block),
                    rescued=sum(r['rescued'] for r in block),lost=sum(r['lost'] for r in block),
                    frozen_unique_of_15=count('frozen_unique'),calibrated_unique_of_15=count('calibrated_unique'),
                    best_prior_or_current_of_15=sum(r['best_prior_band_margin_mm_eq']<=0 for r in block),
                    both_DO_calibrated_of_15=sum(all(passed(calibrated[config,l,e,palm,tol]) for l in 'DO')
                                                for e,palm in CELLS),
                    passing_restarts_of_180=sum(r['passing_seeds_of_12'] for r in block),
                    failed_E_palm=' '.join(f"{r['E']}/{r['palm']}" for r in block if r['calibrated_status']=='FAIL')))
    write('r10_DO_calibrated.csv',comparisons)
    write('r10_DO_survival.csv',summary)
    failures=[]
    for row in comparisons:
        for p in ['frozen','calibrated']:
            if row[p+'_status']=='FAIL':
                failures.append(dict(config=row['config'],letter=row['letter'],E=row['E'],palm=row['palm'],
                    tol_mm=row['tol_mm'],policy=p,**{k[len(p)+1:]:v for k,v in row.items()
                    if k.startswith(p+'_') and not k.startswith('calibrated_u')}))
    write('r10_DO_failures.csv',failures)
    for r in summary:
        if r['tol_mm']==.5:
            print(r['config'],r['letter'],r['frozen_of_15'],r['calibrated_of_15'],r['calibrated_unique_of_15'],
                  r['both_DO_calibrated_of_15'])
if __name__=='__main__':
    main()
