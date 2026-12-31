from pathlib import Path
import csv,hashlib,json,ast,collections
p=Path.home()/'.gemini/antigravity';docs=p/'scratch/dexkit-docs';bench=p/'scratch/dexkit-bench'
src=[docs/f for f in ['DexKit_1.1_Hand_Fab.pdf','DexKit_1.4_Inner_Forearm.pdf','DexKit_1.3_Motor_IDs.pdf','Hand_Front.png','Hand_Back.png','inventory.csv','DexKit_Purchasing.xlsx']]
src+=[bench/'verified_motor_map.json',bench/'results/TRUE_MAP_ablation_10to1.csv',bench/'SESSION_SAVE_2026_12_26.md',p/'brain/ee642f1c-8343-42f1-87d1-fc6425008a2a/redesigned_12_tendon_map.png',next(Path('../R07/inputs').glob('*.step')),next(Path('../R07/inputs').glob('Inner*.3mf')),Path('../R09/r09.cpp'),Path('../R10/separation.py')]
json.dump({f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in src},open('audit/source_hashes.json','w'),indent=2)
assert all(hashlib.md5(f.read_bytes()).hexdigest()==x for f,x in zip(src,['e4acf5d7025d55bb8f3123709ba0d401','8c0a9a01e96004a683dd130819385b49']))
records=list(csv.DictReader(src[8].open()))
out=[]
for l in 'BDFIOVS':
 z=[x for x in records if x['letter']==l]
 ids=[ast.literal_eval(x['cmd_offsets']) for x in z]
 out.append(dict(letter=l,trials=len(z),status_OK=sum(x['status']=='OK' for x in z),drift_over_50=sum(int(x['max_drift'])>50 for x in z),max_drift_ticks=max(int(x['max_drift']) for x in z),**{'id%d_commands'%i:sum(i in w for w in ids) for i in range(12)},same_at_6_and_5=ids[4]==ids[5]))
with open('audit/run4_summary.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
print('Drive MD5 matches and input files hashed.',len(records),'rows.',sum(i['drift_over_50'] for i in out),'over 50 ticks.')
