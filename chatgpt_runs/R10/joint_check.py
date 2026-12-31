"""Diagnostic: can a different D/O combination from the same searches pass both uniqueness gates?"""
from collections import defaultdict
import itertools
from separation import AZ, CELLS, RETUNE, BANDS, SEPARATION_MM, group_signatures, read, write, signature, rms, passed

def main():
    groups=group_signatures()
    starts=defaultdict(list)
    for row in read('r10_attempts.csv'):
        if row['policy']=='retuned':
            starts[row['config'],float(row['E']),float(row['palm']),float(row['tol_mm']),row['letter']].append(row)
    records=[]
    for c,t in itertools.product(RETUNE,BANDS):
        for e,p in CELLS:
            key=c,e,p,t
            fixed=[signature(r) for l,r in groups[c,e,p].items() if l not in 'DO']
            candidates={}
            for l in 'DO':
                candidates[l]=[]
                for r in starts[key+(l,)]:
                    q=signature(r)
                    unique=passed(r) and not r['other_static_rules'] and min(rms(q,o) for o in fixed)>SEPARATION_MM
                    candidates[l].append((q,unique,int(r['seed']),float(r['worst_mm_eq'])))
            assert all(len(candidates[l])==12 for l in 'DO')
            options=[]
            for d,o in itertools.product(candidates['D'],candidates['O']):
                distinct=rms(d[0],o[0])>SEPARATION_MM
                ud,uo=distinct and d[1],distinct and o[1]
                options.append((int(ud),int(uo),max(d[3],o[3]),d[2],o[2]))
            best=min(options,key=lambda x:(-x[0]-x[1],x[2],x[3],x[4]))
            records.append(dict(config=c,tol_mm=t,E=e,palm=p,unique_D_available=max(x[0] for x in options),
                  unique_O_available=max(x[1] for x in options),
                  both_unique_available=int(sum(best[:2])==2),distinct_joint_choices=sum(x[0]*x[1] for x in options),
                  best_D_seed=best[3],best_O_seed=best[4],best_pair_worst_mm_eq=best[2]))
    write('r10_joint_choices.csv',records)
    for c in RETUNE:
        subset=[r for r in records if r['config']==c and r['tol_mm']==.5]
        print(c,*(sum(r[k] for r in subset) for k in ['unique_D_available','unique_O_available','both_unique_available']))
if __name__=='__main__':
    main()
