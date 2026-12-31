"""R11. Compare all live-ID subsets, then fully search every immediate drop."""
import os,sys,subprocess,csv,math,itertools
from collections import defaultdict
from pathlib import Path
from string import ascii_uppercase as AZ
import separation as sep
IDS=(1,3,4,5,6,7,8,9,10,11)
def ids(m):return [i for k,i in enumerate(IDS) if m>>k&1]
def name(m):return ' '.join(map(str,ids(m)))
def children(m):return [m^(1<<k) for k in range(10) if m>>k&1]
def vector(r):return [float(r['u'+str(i)]) for i in range(12)]
def sim(prefix,*args,data=None):
    subprocess.run(['./hw',prefix,*map(str,args)],text=True,input=data,check=True)
def make_record(m,r):
    return ' '.join(map(str,[m,r['letter'],r['seed'],*vector(r)]))+'\n'
def rows(name):return list(sep.read(name))
def pose_key(r):
    u=vector(r)
    return (max([0.]+[-float(r[d+'_bend_rad']) for d in 'TIMRP']),-int(r['support']),max(u),sum(u),float(r['worst_mm_eq']),int(r['mask']),int(r['seed']))
def screen():
    if not Path('screen_seeds.csv').exists():sim('screen','screen')
    raw=rows('screen_seeds.csv')
    assert len(raw)==768*12
    good=[r for r in raw if sep.passed(r)]
    sim('witness','replay',data=''.join(make_record(r['mask'],r) for r in good))
    pool=defaultdict(list)
    for r in rows('witness_poses.csv'):
        assert not r['other_static_rules']
        pool[int(r['mask']),r['letter']].append(r)
    direct={k:min(x,key=pose_key) for k,x in pool.items()}
    best={};dp={0:()};report=[]
    for m in range(1,1024):
        for l in 'BF':
            opts=[best.get((k,l)) for k in children(m)]+[direct.get((m,l))]
            opts=[r for r in opts if r]
            if opts:best[m,l]=min(opts,key=pose_key)
        got=''.join(l for l in 'BF' if (m,l) in best)
        dp[m]=(len(got),)+max(dp[k] for k in children(m))
        report.append(dict(stage_n=len(ids(m)),mask=m,active_ids=name(m),raw_static_witness=got,
            best_nested_counts=' '.join(map(str,dp[m])),B_source=best[m,'B']['mask'] if (m,'B') in best else '',
            F_source=best[m,'F']['mask'] if (m,'F') in best else '',
            unpooled=''.join(l for l in 'BF' if (m,l) in direct)))
    sep.write('subset_screen.csv',report)
    return best,dp

def chain():
    best,dp=screen()
    alternates=defaultdict(list)
    for r in rows('witness_poses.csv'):
        alternates[int(r['mask']),r['letter']].append(r)
    current=1023
    choices=[];allrows=[];selected=[];ladder=[]
    for n in range(10,0,-1):
        opts=[current] if n==10 else children(current)
        tag='n%02d'%n
        f=Path(tag+'_poses.csv')
        if not f.exists() or len(rows(f))!=26*len(opts) or set(int(x['mask']) for x in rows(f))!=set(opts):
            sim(tag,*opts)
        grouped=defaultdict(dict)
        for r in rows(f):
            grouped[int(r['mask'])][r['letter']]=r
        # Check original R09 winners as well as feasible sub-mask witnesses.
        ranks={}
        for m in opts:
            assert len(grouped[m])==26
            original=grouped[m]
            variants=[]
            for l in 'BF':
                if (m,l) in best:
                    variants.append([best[m,l]]+([original[l]] if sep.passed(original[l]) else []))
                else:variants.append([original[l]])
            # If the first comparison leaves an overlap, inspect other saved passes.
            # Failed commands remain fixed. Full R10 distances are recomputed below.
            pre=dict(original,B=variants[0][0],F=variants[1][0])
            for i,l in enumerate('BF'):
                if sep.passed(pre[l]) and sep.closest(sep.make_distances(pre),l,AZ)[0]<=5:
                    variants[i].extend(alternates[m,l])
            candidates=[]
            for b,fpose in itertools.product(*variants):
                g=dict(original,B=b,F=fpose)
                d=sep.make_distances(g)
                stat=sep.summarize('R%02d'%n,1,1,g,d,5.)
                raw=stat['raw_static_letters'];unique=stat['unique_static_letters']
                assert set(raw)<=set('BF')
                ext=max([-float(g[l][j+'_bend_rad']) for l in raw for j in 'TIMRP']+[0.])
                cells=sum(int(g[l]['support']) for l in raw)
                peak=max([max(vector(g[l])) for l in raw]+[0])
                total=sum(sum(vector(g[l])) for l in raw)
                # Prioritize uniqueness and raw count, then future coverage, avoid backward bends.
                key=(len(unique),len(raw),dp[m],-ext,cells,-peak,-total,-m)
                record=dict(stage_n=n,mask=m,active_ids=name(m),dropped_id='' if n==10 else ids(current^m)[0],
                    raw_shape24=len(raw),unique_shape24=len(unique),raw_pass_AZ=raw,unique_pass_AZ=unique,
                    raw_fail_AZ=''.join(l for l in AZ if l not in raw),
                    unique_fail_AZ=''.join(l for l in AZ if l not in unique),
                    best_nested_raw_counts=' '.join(map(str,dp[m])),max_negative_bend_magnitude_rad=ext,
                    passing_support_cells=cells,peak_passing_input=peak,total_passing_input=total,
                    original_raw= ''.join(l for l in sep.STATIC if sep.passed(original[l])),
                    original_unique=sep.summarize('R%02d'%n,1,1,original,sep.make_distances(original),5.)['unique_static_letters'])
                candidates.append((key,record,g,d))
            ranks[m]=max(candidates,key=lambda x:x[0])
        current=max(ranks,key=lambda m:ranks[m][0])
        for m,(key,rec,g,d) in ranks.items():
            rec['selected']=int(m==current);choices.append(rec)
            for l in AZ:
                r=dict(g[l],source_mask=g[l]['mask'],mask=str(m),stage_n=n,active_ids=name(m),selected=int(m==current))
                r['raw_pass']=sep.status(l in rec['raw_pass_AZ'])
                r['unique_pass']=sep.status(l in rec['unique_pass_AZ'])
                r['nearest_mm'],r['neighbor']=sep.closest(d,l,AZ)
                r['rms_margin_mm']=5-r['nearest_mm']
                r['bend_margin_deg']=math.degrees(float(r['angle_rad']))
                r['contact_margin_mm']=float(r['contact_abs_mm'])-.5 if float(r['contact_abs_mm'])>=0 else ''
                r['path_margin_mm']={'J':35,'Z':25}.get(l,'')
                r['axis_margin_deg']={'G':80,'H':80,'P':170,'Q':170}.get(l,'')
                r['fixed_worst_mm_eq']=max(float(r['worst_mm_eq']),r['path_margin_mm'] or -math.inf,15*math.radians(r['axis_margin_deg'] or -math.inf))
                r['fixed_spatial_mm']=max(float(r['spatial_mm']),r['path_margin_mm'] or -math.inf)
                allrows.append(r)
                if m==current:selected.append(r)
        winner=ranks[current][1]
        ladder.append(winner)
        print(n,current,name(current),winner['raw_pass_AZ'],winner['unique_pass_AZ'],winner['max_negative_bend_magnitude_rad'],flush=True)
        for file,data in [('drop_trials',choices),('summary',ladder),('all_letters',allrows),('letter_matrix',selected)]:
            sep.write('hw10_'+file+'.csv',data)
    return selected
if __name__=='__main__':chain()
