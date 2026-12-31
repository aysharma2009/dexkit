"""Static two-panel figure. Uses only the verified aggregate CSV."""
import csv
import os
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR',str(Path('.mpl').resolve()))
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import MaxNLocator

ink='#122F42'
muted='#445E70'
teal='#006C66'
rust='#B6431F'
blue='#3760A1'
purple='#7553A0'
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':10.8,'text.color':ink,
    'axes.labelcolor':ink,'xtick.color':muted,'ytick.color':muted,'axes.spines.top':False,
    'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#BBCBD2',
    'pdf.fonttype':42,'svg.fonttype':'none','savefig.facecolor':'white'})
with open('r09_winners.csv') as f:
    rows={(int(r['n']),float(r['tol_mm'])):r for r in csv.DictReader(f)}
counts=np.arange(1,13)
def series(column,t=.5):
    return np.array([float(rows[n,t][column]) for n in counts])
hits=series('shape24')
peak=series('shape24_per_n').argmax()+1
cliffs=np.flatnonzero(np.diff(hits)==np.diff(hits).max())+2
cliff=int(cliffs[-1])
jump=round(hits[cliff-1]-hits[cliff-2])
minimum=int(np.argmax(hits==max(hits)))+1
fig,(left,right)=plt.subplots(1,2,figsize=(16,8.6))
fig.subplots_adjust(left=.068,right=.972,top=.70,bottom=.235,wspace=.225)
fig.text(.043,.944,'DEXKIT    /    R09      •      CONTINUOUS FOAM SIMULATION',size=11.2,color=teal,weight='bold')
fig.text(.043,.866,'Handshape coverage and motor efficiency',size=26,weight='bold')
fig.text(.043,.814,'Eight configurations per count, 12 starts per letter and 15 stiffness conditions. Curves show nominal results.',size=12.6,color=muted)
for ax in [left,right]:
    ax.set_xticks(counts)
    ax.set_xlim(.53,12.47)
    ax.tick_params(length=0,pad=8)
    ax.set_xlabel('Hand tendon motors',labelpad=10,weight='bold')
    ax.set_axisbelow(True)
    ax.grid(axis='y',color='#DFE7EB',lw=.9)
    for edge in cliffs:
        ax.axvspan(edge-1,edge,color='#FCEEE6',zorder=0)
left.set_title('Static handshapes by contact tolerance',loc='left',size=15,pad=30,weight='bold')
right.set_title('Letters per actuator at 0.5 mm',loc='left',size=15,pad=30,weight='bold')
left.set_ylabel('Nominal passes out of 24',labelpad=9)
left.set_ylim(-.9,27.5)
left.set_yticks(range(0,25,4))
for i,(tol,col,sym) in enumerate(zip([.5,1.,2.,5.],[teal,blue,purple,rust],['o','s','^','D'])):
    y=series('shape24',tol)
    left.plot(counts+(i-1.5)*.085,y,marker=sym,color=col,ms=5.3,lw=1.55,
              mfc=col,mec='white',mew=.5,label=f'{tol:g} mm',zorder=3)
left.legend(loc='upper left',bbox_to_anchor=(0,1.106),ncol=4,frameon=False,columnspacing=1.1,handletextpad=.4,fontsize=10)
left.text(11.95,25.4,f'{int(max(hits))}/24 first at {minimum} motors',ha='right',weight='bold',color=teal,fontsize=10.5)
left.annotate(f'+{jump} shapes\n{cliff-1} to {cliff} motors',
              xy=(cliff-.5,(hits[cliff-2]+hits[cliff-1])/2),xytext=(cliff+.6,6.1),
              color=rust,weight='bold',arrowprops={'arrowstyle':'->','color':rust},fontsize=10.5)
left.annotate('+6 shapes\n1 to 2 motors',xy=(1.5,4),xytext=(1,12),color=rust,weight='bold',
              arrowprops={'arrowstyle':'->','color':rust},fontsize=10.5)
right.set_ylabel('Passes per counted actuator',labelpad=9)
curves=[('shape24_per_n','Static / hand',teal,'o'),('fixed26_per_n','Fixed / hand',blue,'s'),
        ('fixed26_per_n_plus_roll','Fixed / (hand + roll)',purple,'^'),
        ('full26_per_total_dofs','Mounted / all',rust,'D')]
for key,label,col,marker in curves:
    right.plot(counts,series(key),lw=2.2,ms=5,marker=marker,color=col,label=label,mec='white',mew=.5)
ymax=series('shape24_per_n').max()
right.set_ylim(-.09,ymax*1.17)
right.yaxis.set_major_locator(MaxNLocator(nbins=7))
right.legend(loc='upper left',bbox_to_anchor=(-.015,1.11),frameon=False,ncol=2,fontsize=9.5,
             columnspacing=1.4,handlelength=1.8,handletextpad=.4)
right.annotate(f'{ymax:.2f} at {peak} motors',xy=(peak,ymax),xytext=(peak+1.3,ymax*1.07),
               color=teal,weight='bold',arrowprops={'arrowstyle':'->','color':teal},fontsize=11)
fig.add_artist(mpl.lines.Line2D([.042,.97],[.145,.145],transform=fig.transFigure,color='#CFDBDF',linewidth=1))
fig.text(.043,.105,'Left   •   Leaders ranked separately at each tolerance. Symbols are offset horizontally so coincident counts stay visible.',size=10.6,color=muted)
fig.text(.043,.068,'Right   •   Mounted counts include roll, pitch, yaw and two translations. Motion credit assumes exact tracking. Shading marks the two steepest gains.',size=10.6,color=muted)
fig.text(.043,.03,'All scores are model criteria. Physical accuracy and tactile recognition are unmeasured.',size=10.6,color=ink,weight='bold')
for ext in ('png','pdf'):
    fig.savefig('r09_ratio_curves.'+ext,dpi=235)
fig.savefig('preview.png',dpi=88)
