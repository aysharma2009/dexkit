"""A-Z separation and directed rule overlap from the R09 frozen commands."""
import csv
import itertools
import math
from collections import defaultdict
from string import ascii_uppercase as AZ

CONFIGS = 'B12 B09 C08 D08 A07 C07 F06 C05 F04 H02'.split()
RETUNE = 'B12 C08 D08 A07 C07'.split()
STATIC = ''.join(l for l in AZ if l not in 'JZ')
FIXED = ''.join(l for l in STATIC if l not in 'GHPQ')
CELLS = list(itertools.product((.52,.8,1.,1.25,1.92),(.7,1.,1.4)))
SEPARATION_MM = 5.
BANDS = (.5,1.,2.,5.)
THRESHOLDS = (0.,1.,2.,3.,5.,7.5,10.,15.)
EXTRA = {'GQ':'orientation','HU':'orientation','KP':'orientation','IJ':'motion'}
PAD_KEYS = [d+'_'+axis for d in 'TIMRP' for axis in 'xyz']

def read(path):
    with open(path,newline='') as stream:
        yield from csv.DictReader(stream)

def write(path, rows):
    with open(path,'w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def signature(row):
    return tuple(float(row[k]) for k in PAD_KEYS)

def rms(a,b):
    """Root mean square of five corresponding pad-center distances."""
    return math.sqrt(math.fsum((x-y)**2 for x,y in zip(a,b))/5)

def passed(row):
    return float(row['worst_mm_eq'])<=0

def status(value):
    return 'PASS' if value else 'FAIL'

def measured_policy(rows):
    return {l:signature(row) for l,row in rows.items()}

def group_signatures():
    groups=defaultdict(dict)
    for r in read('r10_signatures.csv'):
        key=r['config'],float(r['E']),float(r['palm'])
        groups[key][r['letter']]=r
    return groups

def paircode(pair):
    return ''.join(sorted(pair))

def make_distances(rows):
    points=measured_policy(rows)
    distances={l:{l:0.} for l in AZ}
    for a,b in itertools.combinations(AZ,2):
        distances[a][b]=distances[b][a]=rms(points[a],points[b])
    return distances

def closest(distances,letter,targets):
    return min((distances[letter][x],x) for x in targets if x!=letter)

def summarize(config,e,palm,rows,distances,threshold):
    raw=''.join(l for l in STATIC if passed(rows[l]))
    raw_fixed=''.join(l for l in raw if l in FIXED)
    exclusive=''.join(l for l in raw if not rows[l]['other_static_rules'])
    separated=''.join(l for l in raw if closest(distances,l,AZ)[0]>threshold)
    unique=''.join(l for l in exclusive if l in separated)
    unique_fixed=''.join(l for l in unique if l in FIXED)
    all_pairs=[(distances[a][b],a+b) for a,b in itertools.combinations(AZ,2)]
    raw_pairs=[(distances[a][b],a+b) for a,b in itertools.combinations(raw,2)]
    other_pairs=[(v,p) for v,p in raw_pairs if p not in EXTRA]
    def minima(pairs):
        if not pairs:
            return '', ''
        low=min(pairs)[0]
        return ' '.join(p for v,p in pairs if v==low),low
    pairs,low=minima(all_pairs)
    matched_pairs,matched_low=minima(raw_pairs)
    other,other_low=minima(other_pairs)
    directed=[l+'>'+b for l in raw for b in rows[l]['other_static_rules']]
    return dict(config=config,n=int(config[1:]),E=e,palm=palm,separation_mm=threshold,
        raw_shape24=len(raw),unique_shape24=len(unique),raw_fixed26=len(raw_fixed),
        unique_fixed26=len(unique_fixed),exclusive_rule24=len(exclusive),
        rms_separated24=len(separated),
        unique_vs_static_only24=sum(closest(distances,l,STATIC)[0]>threshold for l in exclusive),
        unique_vs_fixed_only26=sum(closest(distances,l,FIXED)[0]>threshold for l in exclusive if l in FIXED),
        raw_static_letters=raw,unique_static_letters=unique,unique_fixed_letters=unique_fixed,
        lost_rule_overlap=''.join(l for l in raw if l not in exclusive),
        lost_distance_only=''.join(l for l in exclusive if l not in separated),
        overlap_count=len(directed),overlapping_poses=len(raw)-len(exclusive),
        overlap_pairs_undirected=len({paircode((x[0],x[2])) for x in directed}),
        directed_overlaps=' '.join(directed),near_pairs_AZ=sum(d<=threshold for d,_ in all_pairs),
        worst_confusable_pair=pairs,worst_pair_mm=low,
        closest_raw_static_pairs=matched_pairs,closest_raw_static_mm=matched_low,
        closest_raw_nonstructural_pairs=other,closest_raw_nonstructural_mm=other_low)

def main():
    groups=group_signatures()
    nominal=[]
    matrix=[]
    details=[]
    all_scores=[]
    sensitivity=[]
    neighbor_scope=[]
    flags=[]
    for config in CONFIGS:
        for e,palm in CELLS:
            rows=groups[config,e,palm]
            assert set(rows)==set(AZ)
            dist=make_distances(rows)
            info=summarize(config,e,palm,rows,dist,SEPARATION_MM)
            all_scores.append(info)
            if e==palm==1:
                nominal.append(info.copy())
                achieved=[l for l in AZ if passed(rows[l])]
                retained=''.join(l for l in info['raw_static_letters']
                                 if not rows[l]['other_static_rules'] and
                                 all(dist[l][q]>SEPARATION_MM for q in achieved if q!=l))
                neighbor_scope.append(dict(config=config,all_26_neighbors=info['unique_shape24'],
                                           passing_neighbors_only=len(retained),passing_neighbor_letters=retained))
                sensitivity.extend(summarize(config,e,palm,rows,dist,tol) for tol in THRESHOLDS)
            for a in AZ:
                row=rows[a]
                matrix.append(dict(config=config,E_scale=e,palm=palm,letter=a,**{l:dist[a][l] for l in AZ}))
                nearest,neighbor=closest(dist,a,AZ)
                nearest_set=''.join(l for l in AZ if l!=a and dist[a][l]==nearest)
                exclusive=passed(row) and not row['other_static_rules']
                distinct=exclusive and nearest>SEPARATION_MM
                details.append(dict(config=config,E=e,palm=palm,letter=a,
                    target=status(passed(row)),other_static_rules=row['other_static_rules'],
                    exclusive_rule=status(exclusive),nearest_neighbor=nearest_set,nearest_mm=nearest,
                    separation_margin_mm=SEPARATION_MM-nearest,
                    separation=status(nearest>SEPARATION_MM),
                    within_5mm=''.join(l for l in AZ if l!=a and dist[a][l]<=SEPARATION_MM),
                    unique_static=status(distinct) if a in STATIC else 'NA',
                    unique_fixed=status(distinct and a in FIXED),
                    raw_worst_mm_eq=row['worst_mm_eq'],signed_spatial_mm=row['spatial_mm'],
                    bend_margin_deg=math.degrees(float(row['angle_rad'])),strain_margin=row['strain_margin'],
                    fixed_missing='orientation' if a in 'GHPQ' else 'motion' if a in 'JZ' else '',
                    missing_axis_margin_deg=80 if a in 'GH' else 170 if a in 'PQ' else '',
                    path_margin_mm=35 if a=='J' else 25 if a=='Z' else ''))
            for pair,cue in EXTRA.items():
                a,b=pair
                flags.append(dict(config=config,E=e,palm=palm,pair=pair,missing_cue=cue,
                    first_pose=status(passed(rows[a])),second_pose=status(passed(rows[b])),
                    both_shapes_pass=int(passed(rows[a]) and passed(rows[b])),distance_mm=dist[a][b],
                    same_signature=int(dist[a][b]==0),missing_cue_only_for_pair=int(
                         passed(rows[a]) and passed(rows[b]) and dist[a][b]==0)))
    for row in nominal:
        subset=[r for r in all_scores if r['config']==row['config']]
        for key in ['unique_shape24','unique_fixed26']:
            row[key+'_cells']=sum(r[key] for r in subset)
            row[key+'_min']=min(r[key] for r in subset)
            row[key+'_max']=max(r[key] for r in subset)
    write('r10_distinguishability.csv',nominal)
    write('r10_scores_by_stiffness.csv',all_scores)
    write('r10_rms_matrix.csv',matrix)
    write('r10_rms_nominal.csv',[r for r in matrix if r['E_scale']==r['palm']==1])
    write('r10_nearest.csv',details)
    write('r10_neighbor_scope.csv',neighbor_scope)
    write('r10_missing_cues.csv',flags)
    write('r10_separation_sensitivity.csv',sensitivity)
    for r in nominal:
        print(*(r[k] for k in ['config','raw_shape24','unique_shape24','unique_fixed26',
            'unique_static_letters','unique_shape24_cells','worst_confusable_pair',
            'closest_raw_nonstructural_pairs','closest_raw_nonstructural_mm']))
if __name__=='__main__':
    main()
