"""Audit all R11 results offline and save a model-only CSV. No device interface."""
from run import *
import hashlib,json,re
def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def valid(r):
    mask=int(r['mask']);u=vector(r)
    assert 1<=mask<=1023 and all(0<=v<=1 for v in u)
    assert all(v==0 for i,v in enumerate(u) if i not in ids(mask))
    assert u[0]==u[2]==0
    assert int(r['support'])==r['grid_bitmap'].count('1')
    assert (r['grid_bitmap'][7]=='1')==sep.passed(r)
def check_bounds():
    src=Path('model.hpp').read_text()
    shapes=re.findall('"([0123]{4})"',src.split('constexpr const char* shapes[]=')[1].split('};')[0])
    assert len(shapes)==26 and ''.join(l for l,s in zip(AZ,shapes) if s[-2:]=='00')=='BF'
    assert .048/(.52*.7)<.7
    # Index Z is unaffected by planar flexion when the lateral input is zero.
    # For positive lateral input the total sweep is bounded by suppressing hardening.
    n=96; length=math.dist((130,6,-26),(208.24,-16.18,-31.84))
    z=-26.;upper=.24*.86
    for j in range(n):
        s=(j+.5)/n
        h=9*(1.12-.24*s)
        upper+=.86*4.8*(1-.45*s)*38*length/(h**4*n)
        v=math.hypot(78.24,-22.18+35*(.5-s))
        z+=(v*math.sin(-.24*s)-5.84*math.cos(-.24*s))/n
    assert upper<math.pi and z-(-64.56)>18.5
    print('Bound on lateral angle',upper,'minimum index z',z,'minimum separation without 10',z+64.56)
    print('Only B and F survive ring/pinky bound. F requires 4 and 10. B requires 10.')
def main():
    assert sha('model.hpp')==sha('../R09/r09.cpp')==json.load(open('../R09/manifest.json'))['sha256']['r09.cpp']
    assert sha('separation.py')==sha('../R10/separation.py')==json.load(open('../R10/manifest.json'))['sha256']['separation.py']
    check_bounds()
    table=rows('subset_screen.csv')
    assert set(range(1,1024))=={int(r['mask']) for r in table} and len(table)==1023
    for r in table:
        m=int(r['mask'])
        assert r['raw_static_witness']==('BF' if m&260==260 else 'B' if m&256 else '')
    print('All 1023 masks meet their analytical raw bounds using pooled poses')
    trials=rows('hw10_drop_trials.csv');stages=rows('hw10_summary.csv')
    assert len(trials)==55 and len(stages)==10
    allr=rows('hw10_all_letters.csv')
    winners=rows('hw10_letter_matrix.csv')
    assert len(allr)==55*26 and len(winners)==260
    assert winners==[r for r in allr if r['selected']=='1']
    seeds=0
    for prefix in ['screen']+['n%02d'%i for i in range(1,11)]:
        bykey=defaultdict(list)
        for r in rows(prefix+'_seeds.csv'):
            valid(r)
            bykey[int(r['mask']),r['letter']].append(r);seeds+=1
        for group in bykey.values():
            assert sorted(int(r['seed']) for r in group)==list(range(101,113))
        for r in rows(prefix+'_poses.csv'):
            valid(r)
            def key(z):
                a=float(z['worst_mm_eq'])
                return max(0,a),-int(z['support']),a,int(z['seed'])
            best=min(bykey[int(r['mask']),r['letter']],key=key)
            assert all(r[k]==v for k,v in best.items())
    assert seeds==12*(768+55*26)
    print(seeds,'seed optimizations, checked bounds, inactivity, dense winners and seed labels')
    sim('check','replay',data=''.join(make_record(r['mask'],r) for r in allr))
    back=rows('check_poses.csv')
    assert len(back)==len(allr)
    for r,z in zip(allr,back):
        valid(r)
        assert all(r[k]==v for k,v in z.items())
        assert int(r['mask'])&int(r['source_mask'])==int(r['source_mask'])
        assert math.isclose(float(r['worst_mm_eq']),max(float(r['spatial_mm']),15*float(r['angle_rad']),50*float(r['strain_margin'])),abs_tol=1e-12)
        assert r['raw_pass']==sep.status(sep.passed(r) and r['letter'] not in 'JZ')
    print('All',len(back),'letter poses reproduced exactly with current mask including signatures and separate margins')
    last=1023
    for n,t in zip(range(10,0,-1),stages):
        opts=[r for r in trials if int(r['stage_n'])==n]
        assert {int(r['mask']) for r in opts}==({1023} if n==10 else set(children(last)))
        assert [r for r in opts if r['selected']=='1']==[t]
        def cmp(r):
            return (int(r['unique_shape24']),int(r['raw_shape24']),tuple(map(int,r['best_nested_raw_counts'].split())),
                   -float(r['max_negative_bend_magnitude_rad']),int(r['passing_support_cells']),
                   -float(r['peak_passing_input']),-float(r['total_passing_input']),-int(r['mask']))
        assert max(opts,key=cmp)==t
        last=int(t['mask'])
        assert int(t['raw_shape24'])==min(2,n) and int(t['unique_shape24'])==len(t['unique_pass_AZ'])
        assert t['raw_pass_AZ']==('BF' if n>=2 else 'B')
        for k in ['raw','unique']:
            assert t[k+'_fail_AZ']==''.join(l for l in AZ if l not in t[k+'_pass_AZ'])
            assert t[k+'_pass_AZ']==''.join(r['letter'] for r in winners if int(r['stage_n'])==n and r[k+'_pass']=='PASS')
        assert float(t['max_negative_bend_magnitude_rad'])==0
        for o in opts:
            rr=[r for r in allr if r['mask']==o['mask']]
            assert ''.join(r['letter'] for r in rr)==AZ
            for r in rr:
                d=min(math.dist(sep.signature(r),sep.signature(x))/math.sqrt(5) for x in rr if x!=r)
                assert abs(d-float(r['nearest_mm']))<1e-10
                assert r['unique_pass']==sep.status(r['raw_pass']=='PASS' and not r['other_static_rules'] and d>5)
    print('Nested rankings verified, all 55 candidates, R10 distances and directed exclusivity checked')
    out=[]
    for r in winners:
        note='SIMULATION ONLY | NO HARDWARE REPLAY | uncalibrated | '
        if r['raw_pass']=='FAIL':note+='infeasible search result | '
        if r['letter'] in 'JZ':note+='start pose only | path unavailable | '
        if r['letter'] in 'GHPQ':note+='orientation unavailable | '
        note+=r['limiting_rule']+' | spatial_mm='+r['spatial_mm']+' | bend_deg='+r['bend_margin_deg']+' | worst_mm_eq='+r['worst_mm_eq']
        a={k:r[k] for k in ('stage_n','active_ids','letter','raw_pass','unique_pass')}
        for i in IDS:
            k='u'+str(i);a[k]=repr(float(r[k]))
        a['notes']=note;out.append(a)
    file=Path('hw10_commands_AZ.csv')
    tmp=file.with_suffix('.partial')
    sep.write(tmp,out)
    check=rows(tmp)
    assert len(check)==260 and list(check[0])=='stage_n active_ids letter raw_pass unique_pass u1 u3 u4 u5 u6 u7 u8 u9 u10 u11 notes'.split()
    for a,r in zip(check,winners):
        assert [float(a['u'+str(i)]) for i in IDS]==[float(r['u'+str(i)]) for i in IDS]
        assert 'NO HARDWARE REPLAY' in a['notes']
    tmp.replace(file)
    sep.write('hw10_failures.csv',[r for r in winners if r['raw_pass']=='FAIL' or r['unique_pass']=='FAIL'])
    print('Verified 260 model vectors with 10 coefficient columns.',sum(r['unique_pass']=='PASS' for r in winners),'unique stage-letter successes')
    print('SHA256',sha(file))
if __name__=='__main__':main()
