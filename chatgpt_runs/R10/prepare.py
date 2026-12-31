"""Extract only local R09 simulation inputs. Run in R10/."""
from pathlib import Path
import csv, hashlib, json, shutil

source = Path('../R09')
finalists = 'B12 B09 C08 D08 A07 C07 F06 C05 F04 H02'.split()
inputs = Path('inputs')
inputs.mkdir(exist_ok=True)
hashes = {}
for name in ['r09.cpp', 'configurations.csv', 'r09_commands.csv', 'r09_overlap.csv',
             'r09_letter_matrix.csv','r09_grid.csv','r09_starts.csv']:
    path = source / name
    hashes[name] = hashlib.file_digest(path.open('rb'), 'sha256').hexdigest()
    if name=='r09.cpp':
        shutil.copyfile(path, inputs/name)
        continue
    if name=='configurations.csv':
        shutil.copyfile(path,name)
        continue
    with path.open() as f, (inputs/name).open('w',newline='') as out:
        reader=csv.reader(f)
        writer=csv.writer(out,lineterminator='\n')
        header=next(reader)
        writer.writerow(header)
        for row in reader:
            if row[0] not in finalists:
                continue
            if name in ('r09_grid.csv','r09_starts.csv') and (row[1] not in 'DO' or row[0] not in ('B12','C08','D08','A07','C07')):
                continue
            if name=='r09_letter_matrix.csv' and row[3]!='0.5':
                continue
            writer.writerow(row)
(inputs/'r09_sha256.json').write_text(json.dumps(hashes,indent=2)+'\n')
