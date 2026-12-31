"""Generate standalone R10 figures from verified, machine-readable results."""
import os
from pathlib import Path
os.environ['MPLCONFIGDIR']=str(Path('.mpl').resolve())
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.patches import Patch
from matplotlib.ticker import MultipleLocator
import numpy as np
from separation import read, CONFIGS, RETUNE, BANDS

ink='#122f43'
slate='#445e70'
teal='#00736a'
blue='#91aec4'
gold='#b44a22'
grid='#dce6eb'
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':ink,
    'axes.labelcolor':ink,'xtick.color':slate,'ytick.color':ink,'axes.spines.top':False,
    'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':grid,
    'pdf.fonttype':42,'savefig.facecolor':'white'})

def save(fig,name):
    for ext in ('png','pdf'):
        fig.savefig(name+'.'+ext,dpi=220)
    fig.savefig('proofs/'+name+'.png',dpi=85)
    plt.close(fig)

def heading(fig,number,title,subtitle):
    fig.text(.055,.944,'DEXKIT    /    R10      •      SIMULATION                                            '+number,
             size=11.3,weight='bold',color=teal)
    fig.text(.053,.87,title,size=25,weight='bold')
    fig.text(.055,.817,subtitle,size=12.4,color=slate)

def footer(fig,a,b):
    fig.add_artist(mpl.lines.Line2D([.055,.947],[.117,.117],transform=fig.transFigure,color=grid))
    fig.text(.055,.074,a,color=slate,size=10.8)
    fig.text(.055,.034,b,color=ink,size=10.8,weight='bold')

def coverage():
    data=list(read('r10_distinguishability.csv'))
    fig,ax=plt.subplots(figsize=(15,8.7))
    heading(fig,'01   /   LETTER SEPARATION','How many static targets remain distinct?',
        'The same frozen poses face two additional checks at nominal stiffness. Each row represents one routing.')
    fig.subplots_adjust(left=.155,right=.815,bottom=.187,top=.715)
    ax.set_xlim(0,25.8)
    ax.set_ylim(9.6,-.63)
    ax.set_yticks(range(10),[r['config']+'    /    '+r['n'].rjust(2) for r in data])
    ax.set_xticks(range(0,25,3))
    ax.tick_params(length=0,pad=8)
    ax.set_axisbelow(True)
    ax.grid(axis='x',color=grid)
    ax.set_xlabel('Static targets out of 24',weight='bold',labelpad=9)
    for i,row in enumerate(data):
        raw=int(row['raw_shape24'])
        unique=int(row['unique_shape24'])
        ax.barh(i,raw,color='#d8e5ed',height=.68)
        ax.barh(i,unique,color=teal,height=.68)
        ax.text(unique-.28,i,str(unique),ha='right',va='center',color='white',weight='bold')
        ax.text(raw+.24,i,str(raw),ha='left',va='center',color=ink,weight='bold')
        ax.text(27.9,i,f"{row['unique_fixed26']} / 26",ha='center',va='center',color=ink,weight='bold')
    ax.text(27.9,-1.04,'Unique fixed',ha='center',weight='bold')
    ax.text(-.32,-1.04,'Route / motors',ha='right',weight='bold')
    ax.legend(handles=[Patch(color=teal,label='Unique static'),Patch(color='#d8e5ed',label='Raw static')],
              loc='lower left',bbox_to_anchor=(0,1.003),borderaxespad=0,frameon=False,ncol=2)
    footer(fig,'Unique requires an exclusive static rule pass and more than 5 mm RMS separation from every other A–Z pad signature, including J and Z starts.',
           'The 5 mm separation cutoff is exploratory. These are geometric tests, and human recognition is unmeasured.')
    save(fig,'r10_raw_vs_unique')

def do_figure():
    data={(r['config'],r['letter'],float(r['tol_mm'])):r for r in read('r10_DO_survival.csv')}
    fig,axes=plt.subplots(1,2,figsize=(15.8,9.6))
    heading(fig,'02   /   CALIBRATION','Retuning recovers contact more often than a distinct O',
            'At the strict 0.5 mm pad-gap tolerance, each bar counts successful conditions on the same 5 × 3 stiffness grid.')
    fig.subplots_adjust(left=.08,right=.96,bottom=.37,top=.683,wspace=.14)
    keys=['frozen_of_15','calibrated_of_15','calibrated_unique_of_15']
    colors=[blue,teal,gold]
    labels=['Frozen command','Retuned for each condition','Retuned and unique']
    fig.legend(handles=[Patch(color=c,label=l) for c,l in zip(colors,labels)],frameon=False,ncol=3,
               loc='center',bbox_to_anchor=(.5,.766),columnspacing=3,fontsize=11.5)
    for ax,letter in zip(axes,'DO'):
        ax.set_title('Letter '+letter,weight='bold',loc='left',size=16,pad=11)
        ax.set_ylim(0,15.4)
        ax.set_xlim(-.53,4.53)
        ax.yaxis.set_major_locator(MultipleLocator(3))
        ax.set_xticks(range(5),RETUNE,weight='bold')
        ax.set_axisbelow(True)
        ax.grid(axis='y',color=grid)
        ax.tick_params(length=0,pad=6)
        if letter=='D':
            ax.set_ylabel('Passes out of 15',weight='bold',labelpad=10)
        for offset,key,color in zip([-.25,0,.25],keys,colors):
            values=[int(data[c,letter,.5][key]) for c in RETUNE]
            bars=ax.bar(np.arange(5)+offset,values,width=.218,color=color)
            ax.bar_label(bars,padding=3,weight='bold',fontsize=10)
        for k,tol in enumerate(BANDS):
            y=-.175-.11*k
            ax.text(-.018,y,f'{tol:g} mm',ha='right',va='center',transform=ax.transAxes,
                    color=ink,weight='bold',fontsize=10.5)
            for i,c in enumerate(RETUNE):
                row=data[c,letter,tol]
                ax.text(i,y,f"{row['frozen_of_15']} → {row['calibrated_of_15']}",
                        ha='center',va='center',transform=ax.get_xaxis_transform(),color=teal,weight='bold')
    fig.text(.52,.162,'Rows show frozen → retuned mechanical passes out of 15 for each pad-gap tolerance.',ha='center',size=11.7)
    footer(fig,'Orange bars apply the same 5 mm RMS separation and exclusive-rule checks to the retuned poses. The other 24 letters use frozen inputs.',
           'Each condition received 12 searches. No tested D or O command passed at the highest modeled stiffness (E = 1.92).')
    save(fig,'r10_DO_comparison')
if __name__=='__main__':
    Path('proofs').mkdir(exist_ok=True)
    coverage()
    do_figure()
