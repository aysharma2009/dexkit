from pathlib import Path
s=Path('report.py').read_text()
s=s[:s.index('rows=list')]+"""rows=list(csv.DictReader(open('final.csv')))
assert len(rows)==1872
"""+s[s.index('best={}'):];s=s.replace('range(1,13)','[7,8]').replace("open(name+'.csv'","open('final-'+name+'.csv'")
exec(s)
exec(Path('dynamic.py').read_text().replace('best.csv','final-best.csv').replace('motion.csv','final-motion.csv'))
