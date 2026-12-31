"""Letter-by-letter nominal and sensitivity map for strict count leaders."""
import csv
from string import ascii_uppercase
import os
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR',str(Path('.mpl').resolve()))
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.colors import LinearSegmentedColormap

with open('r09_winners.csv') as f:
    leaders=[r for r in csv.DictReader(f) if r['tol_mm']=='0.5']
with open('r09_letter_matrix.csv') as f:
    matrix={(r['config'],r['letter']):r for r in csv.DictReader(f) if r['tol_mm']=='0.5'}
ink='#142f42'
teal='#00685f'
rust='#ac4420'
colors=LinearSegmentedColormap.from_list('conditions',['#edf5f1','#8bcec0','#036d63','#064a44'])
fig,ax=plt.subplots(figsize=(16,8))
fig.subplots_adjust(left=.118,right=.965,bottom=.21,top=.76)
ax.set(xlim=(-.5,29.6),ylim=(11.55,-.55))
ax.axis('off')
fig.text(.05,.928,'DEXKIT    /    R09      •      NOMINAL LEADERS AT 0.5 mm',size=11,weight='bold',color=teal)
fig.text(.05,.848,'Which letter targets survive a change in stiffness?',size=24,weight='bold',color=ink)
for j,label in enumerate([*ascii_uppercase,'Static','Fixed','Mount']):
    ax.text(j if j<26 else 26.25+(j-26)*1.38,-.94,label,ha='center',va='center',fontsize=10,weight='bold',color=rust if label in list('GHJPQZ') else ink)
ax.text(-.82,-.94,'Drives / route',ha='right',va='center',size=10,color=ink,weight='bold')
for i,r in enumerate(leaders):
    ax.text(-.82,i,f"{r['n']}    /    {r['config']}",ha='right',va='center',size=11,color=ink,weight='bold')
    for j,l in enumerate(ascii_uppercase):
        cell=matrix[r['config'],l]
        support=int(cell['robust_of_15'])
        hit=cell['pose']=='PASS'
        color=colors(support/15) if hit else '#f6e9e3'
        label=str(support) if hit else ('×' if not support else f'×{support}')
        ax.add_patch(Rectangle((j-.48,i-.47),.96,.94,facecolor=color))
        ax.text(j,i,label,va='center',ha='center',size=10,color=('white' if support>=9 else ink) if hit else rust)
    for j,name in enumerate(['shape24','fixed26','full26_with_mount']):
        ax.text(26.25+j*1.38,i,r[name],ha='center',va='center',size=11,weight='bold',color=teal if j==2 else ink)
fig.text(.05,.142,'Cells give the number of passes across 15 stiffness combinations. A cross marks a nominal failure. A number after a cross counts passes elsewhere.',color=ink,size=11)
fig.text(.05,.094,'Orange headings require extra orientation or path motion. J and Z use their starting poses and ideal stage motion. Static totals exclude J and Z.',color=ink,size=11)
fig.text(.05,.046,'Fixed includes roll. Mount assumes four added axes. Every row uses a single frozen input vector per letter. Simulation only.',color=ink,size=11,weight='bold')
fig.savefig('r09_letter_coverage.png',dpi=200)
fig.savefig('coverage_preview.png',dpi=78)
