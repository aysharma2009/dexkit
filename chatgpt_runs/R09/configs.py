"""Generate the predeclared candidate pool in controller ID order."""
import csv

# Family, activation order, inward ring and pinky gain, functions of IDs 11 and 9,
# and shared flexors (follower, driver). Sharing ends when the follower is active.
families = [
    ('A', [8,10,4,6,0,2,3,5,11,9,7,1], .16,.48,'cup','inward',{}),
    ('B', [4,8,2,10,0,6,5,3,7,1,9,11], .14,.48,'return','return',{}),
    ('C', [6,8,10,4,0,3,5,2,9,11,1,7], .18,.48,'cup','inward',{2:6}),
    ('D', [2,8,10,4,6,3,5,0,1,7,11,9], .20,.48,'return','return',{0:2}),
    ('E', [10,0,8,4,2,6,3,11,9,5,7,1], .22,.48,'cup','inward',{}),
    ('F', [0,8,10,4,3,5,6,11,7,2,9,1], .16,.48,'cup','return',{6:0,2:0}),
    ('G', [6,8,10,3,4,0,2,5,9,1,11,7], .24,.48,'return','inward',{4:6,2:6,0:6}),
    ('H', [8,10,3,4,6,0,2,5,7,1,11,9], .16,.40,'return','return',{4:8,6:8,2:8,0:8}),
]
with open('configurations.csv','w',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['config','n','active_ids','ring_gain','pinky_gain','id11','id9','thumb_driver','index_driver','middle_driver','ring_driver','pinky_driver'])
    for n in range(12,0,-1):
        for family,order,ring,pinky,fn11,fn9,links in families:
            assert sorted(order)==list(range(12))
            active=set(order[:n])
            drivers=[i if i in active else links.get(i,-1) for i in [8,4,6,2,0]]
            assert set(drivers)-{-1} <= active
            out.writerow([f'{family}{n:02}',n,' '.join(map(str,sorted(active))),ring,pinky,
                          fn11 if 11 in active else 'off',fn9 if 9 in active else 'off',*drivers])
