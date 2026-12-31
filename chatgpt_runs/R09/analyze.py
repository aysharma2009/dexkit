"""R09 scoring, mount assumptions, frozen command selection and frontier."""
import argparse
import csv
import gzip
import itertools
import math
from pathlib import Path
from string import ascii_uppercase as AZ

TOLERANCES = (0.5, 1.0, 2.0, 5.0)
ORIENTATIONS = {'G':(0, -90), 'H':(0, -90), 'P':(180, 0), 'Q':(180, 0)}
PATHS = {'J': ((0,0),(-30,0),(-40,10),(-30,24)),
         'Z': ((0,0),(0,32),(-30,0),(-30,32))}
STATIC = ''.join(l for l in AZ if l not in PATHS)
MATERIALS = list(itertools.product((.52,.8,1.,1.25,1.92),(.7,1.,1.4)))
OLD_LIMITS = dict(A=8.,E=7.,F=5.,W=5.,D=.5,O=.5)
UNIT_COST = 1.0  # placeholder in arbitrary cost units. Override with --unit-cost.
METRICS = ('shape24','fixed26','full26_with_mount')
SCOPES = ('shape','fixed','full')

def save(path, rows):
    with open(path, 'w', newline='') as f:
        writer=csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)

def yes(value):
    return 'PASS' if value else 'FAIL'

def ids(row):
    return row['config'],row['letter'],int(row['seed'])

def motion_model():
    rows=[]
    # R08 necessary longitudinal displacement condition plus ideal planar stage.
    for letter in AZ:
        pitch,yaw=ORIENTATIONS.get(letter,(0,0))
        for index,(x,z) in enumerate(PATHS.get(letter,((0,0),))):
            # Fixed wrist roll preserves the forearm coordinate exactly.
            rows.append(dict(letter=letter,waypoint=index,pitch_target_deg=pitch,yaw_target_deg=yaw,
                 x_target_mm=x,z_target_mm=z,fixed_orientation_error_deg=abs(pitch)+abs(yaw),
                 fixed_longitudinal_error_lower_bound_mm=abs(x),
                 ideal_pitch_deg=pitch,ideal_yaw_deg=yaw,ideal_x_mm=x,ideal_z_mm=z,
                 ideal_axis_error_deg=0,ideal_path_error_mm=0))
    save('r09_mount.csv',rows)

class Cell:
    def __init__(self, row):
        self.E=float(row['E'])
        self.palm=float(row['palm'])
        self.spatial=float(row['noncontact_worst_mm'])
        self.angle=float(row['angle_margin_rad'])
        self.strain=float(row['strain_margin'])
        self.contact=float(row['contact_abs_mm'])
        self.base=max(self.spatial,15*self.angle,50*self.strain)
        self.row=row
        assert abs(self.margin(.5)-float(row['worst_strict_mm_eq']))<1e-10

    def margin(self, tol):
        return max(self.base,self.contact-tol) if self.contact>=0 else self.base

    def mm_only(self,tol):
        return max(self.spatial,self.contact-tol) if self.contact>=0 else self.spatial

    def binding(self,tol):
        m=self.margin(tol)
        if self.contact>=0 and m==self.contact-tol:
            return 'contact_'+self.row['contact_digit']
        if m==self.angle*15:
            return 'bend_'+self.row['angle_digit']
        if m==self.strain*50:
            return 'strain'
        return self.row['spatial_rule']

def select(starts):
    # A fixed command per letter, identical across all scored thresholds and grid cells.
    def key(seed):
        cells=starts[seed]
        nominal=cells[7].margin(.5)
        support=sum(c.margin(.5)<=0 for c in cells)
        return (max(0,nominal),-support,nominal,seed)
    return min(starts,key=key)

def letter_record(config,letter,seed,starts,tol):
    cells=starts[seed]
    c=cells[7]
    margin=c.margin(tol)
    pose_ok=margin<=0
    n=int(config[1:])
    dynamic=letter in PATHS
    orientation=letter in ORIENTATIONS
    eligible=not (dynamic or orientation)
    pitch,yaw=ORIENTATIONS.get(letter,(0,0))
    axis=abs(pitch)+abs(yaw)
    path_error=max(abs(x) for x,z in PATHS[letter]) if dynamic else 0
    fixed_rule='stationary_axis' if orientation else 'axial_path' if dynamic else c.binding(tol)
    support=sum(g.margin(tol)<=0 for g in cells)
    closest=min(starts,key=lambda s:(starts[s][7].margin(tol),s))
    best=starts[closest][7]
    record=dict(config=config,n=n,letter=letter,tol_mm=tol,seed=seed,
        pose=yes(pose_ok),static='NA' if dynamic else yes(pose_ok),
        fixed26=yes(eligible and pose_ok),full26_with_mount=yes(pose_ok),
        robust_of_15=support,robust_fixed_of_15=support if eligible else 0,
        robust_full_of_15=support,limiting_rule=c.binding(tol),
        signed_worst_mm_eq=margin,signed_spatial_mm=c.mm_only(tol),
        angular_margin_deg=math.degrees(c.angle),strain_margin=c.strain,
        fixed_extra_rule=fixed_rule if not eligible else '',
        fixed_orientation_margin_deg=axis-10 if orientation else '',
        fixed_path_margin_mm=path_error-5 if dynamic else '',
        fixed_signed_spatial_mm=max(c.mm_only(tol),path_error-5) if dynamic else c.mm_only(tol),
        fixed_worst_mm_eq=max(margin,15*math.radians(axis-10) if orientation else -math.inf,
                              path_error-5 if dynamic else -math.inf),
        contact_abs_mm=c.contact if c.contact>=0 else '',
        signed_contact_margin_mm=c.contact-tol if c.contact>=0 else '',
        min_distal_mm=c.row['min_distal_mm'],closest_pair=c.row['pair'],
        nominal_passing_starts_of_12=sum(v[7].margin(tol)<=0 for v in starts.values()),
        closest_seed_at_band=closest,closest_signed_worst_mm_eq=best.margin(tol),
        closest_spatial_mm=best.mm_only(tol),closest_angle_deg=math.degrees(best.angle),
        closest_strain_margin=best.strain,closest_rule=best.binding(tol),
        original_R08_limits=yes(c.margin(OLD_LIMITS.get(letter,.5))<=0))
    for digit in 'IMRP':
        record['thumb_gap_'+digit+'_mm']=c.row['gap_'+digit]
    return record

def process():
    with open('r09_starts.csv') as f:
        controls={ids(r):r for r in csv.DictReader(f)}
    assert len(controls)==96*26*12
    matrix=[]
    chosen=[]
    with open('r09_grid.csv') as f, gzip.open('r09_replays.csv.gz','wt',newline='',compresslevel=4) as g:
        replay=csv.writer(g)
        replay.writerow(['config','letter','seed','selected','E','palm','tol_mm','signed_worst_mm_eq',
                         'pose','fixed26','full26_with_mount'])
        rows=csv.DictReader(f)
        for (config,letter),group in itertools.groupby(rows,lambda r:(r['config'],r['letter'])):
            starts={}
            for row in group:
                starts.setdefault(int(row['seed']),[]).append(Cell(row))
            assert sorted(starts)==list(range(101,113))
            for cells in starts.values():
                assert [(c.E,c.palm) for c in cells]==MATERIALS
            winner=select(starts)
            chosen.append(controls[config,letter,winner])
            for tol in TOLERANCES:
                matrix.append(letter_record(config,letter,winner,starts,tol))
            fixed=letter not in PATHS and letter not in ORIENTATIONS
            for seed,cells in starts.items():
                for cell in cells:
                    for tol in TOLERANCES:
                        margin=cell.margin(tol)
                        success=margin<=0
                        replay.writerow([config,letter,seed,int(seed==winner),cell.E,cell.palm,tol,
                                         margin,yes(success),yes(success and fixed),yes(success)])
    assert len(matrix)==96*26*4
    save('r09_letter_matrix.csv',matrix)
    save('r09_commands.csv',chosen)
    save('r09_failures.csv',[r for r in matrix if r['fixed26']=='FAIL'])
    return matrix

def aggregate(config,band,letters,cost):
    n=int(config['n'])
    r=dict(config=config['config'],n=n,tol_mm=band,active_ids=config['active_ids'])
    assert ''.join(letters)==AZ
    for scope,metric,status,alphabet in zip(SCOPES,METRICS,['static','fixed26','full26_with_mount'],
                                            [STATIC,AZ,AZ]):
        hits=''.join(l for l in alphabet if letters[l][status]=='PASS')
        r[metric]=len(hits)
        r[scope+'_kept']=hits
        r[scope+'_lost']=''.join(l for l in alphabet if l not in hits)
    r.update(fixed_total_dofs=n+1,total_dofs=n+5,
             shape24_per_n=r['shape24']/n,fixed26_per_n=r['fixed26']/n,
             fixed26_per_n_plus_roll=r['fixed26']/(n+1),full26_per_total_dofs=r['full26_with_mount']/(n+5))
    support=sum(row['robust_full_of_15'] for row in letters.values())
    r.update(robust_cells=support,robust_cells_per_n=support/n,
             robust_static_of_360=sum(letters[l]['robust_of_15'] for l in STATIC),
             robust_fixed_of_390=sum(x['robust_fixed_of_15'] for x in letters.values()),
             robust_full_of_390=support,
             D_of_15=letters['D']['robust_of_15'],O_of_15=letters['O']['robust_of_15'],
             UNIT_COST=cost,estimated_motor_cost=n*cost,
             original_R08_shape24=sum(letters[l]['original_R08_limits']=='PASS' for l in STATIC),
             original_R08_full26=sum(x['original_R08_limits']=='PASS' for x in letters.values()))
    for k,v in config.items():
        if k not in r:r[k]=v
    return r

def rank_key(r):
    return (-r['shape24'],-r['full26_with_mount'],-r['fixed26'],-r['robust_cells'],
            -r['robust_fixed_of_390'],r['config'])

def dominates(p,q):
    criteria=(*METRICS,'robust_cells')
    return (p['n']<=q['n'] and all(p[k]>=q[k] for k in criteria) and
            (p['n']<q['n'] or any(p[k]>q[k] for k in criteria)))

def summarize(matrix,cost):
    with open('configurations.csv') as f:
        configs=list(csv.DictReader(f))
    grouped={}
    for row in matrix:
        grouped.setdefault((row['config'],row['tol_mm']),{})[row['letter']]=row
    summary=[]
    for tol in TOLERANCES:
        rows=[aggregate(c,tol,grouped[c['config'],tol],cost) for c in configs]
        previous=None
        for n in range(1,13):
            level=sorted((r for r in rows if r['n']==n),key=rank_key)
            assert len(level)==8
            for rank,r in enumerate(level,1):
                r.update(rank=rank,pareto=int(not any(dominates(x,r) for x in rows)),
                    pareto_within_n=int(not any(dominates(x,r) for x in level)),
                    comparison_n_minus_1=previous['config'] if previous else '')
                for scope,metric in zip(SCOPES,METRICS):
                    r['gain_'+scope]=r[metric]-previous[metric] if previous else ''
                    new=set(r[scope+'_kept'])
                    old=set(previous[scope+'_kept']) if previous else set()
                    r['added_'+scope]=''.join(sorted(new-old)) if previous else ''
                    r['dropped_'+scope]=''.join(sorted(old-new)) if previous else ''
            previous=level[0]
        summary.extend(rows)
    summary.sort(key=lambda r:(-r['n'],r['tol_mm'],r['rank']))
    save('r09_summary.csv',summary)
    save('r09_leaders.csv',[r for r in summary if r['rank']<=3 or r['pareto'] or r['pareto_within_n']])
    save('r09_frontier.csv',[r for r in summary if r['pareto']])
    save('r09_winners.csv',[r for r in summary if r['rank']==1])
    survival=[]
    for c in configs:
        r={key:c[key] for key in ('config','n','active_ids')}
        for l in 'DO':
            for tol in TOLERANCES:
                x=grouped[c['config'],tol][l]
                r[f'{l}_{tol}_of_15']=x['robust_of_15']
                r[f'{l}_{tol}_margin_mm_eq']=x['signed_worst_mm_eq']
        survival.append(r)
    save('r09_DO.csv',survival)
    for r in summary:
        if r['rank']==1 and r['tol_mm']==.5:
            print(r['config'],r['shape24'],r['fixed26'],r['full26_with_mount'],
                  r['robust_cells'],r['D_of_15'],r['O_of_15'],r['full_lost'])

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--unit-cost',type=float,default=UNIT_COST)
    args=parser.parse_args()
    motion_model()
    summarize(process(),args.unit_cost)
