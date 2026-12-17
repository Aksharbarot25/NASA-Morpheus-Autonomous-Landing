from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent;R=ROOT/'results'
D=json.loads((R/'experiment.json').read_text())
names=list(D['metrics']);labels=['PID (hazard-aware)','Shaped RL','Naive RL','Fixed target RL'];colors=['#3c76a8','#087f78','#d18a32','#9758a9']
plt.rcParams.update({'font.size':10,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#26394e','xtick.color':'#26394e','ytick.color':'#26394e','figure.facecolor':'white','axes.facecolor':'white'})
groups=['nominal','mass variation','wind','combined']
fig,ax=plt.subplots(figsize=(8.5,3.4),layout='constrained')
x=np.arange(4);width=.19
for i,(n,l,c) in enumerate(zip(names,labels,colors)):
 v=[D['metrics'][n][g]['success_rate']*100 for g in groups]
 b=ax.bar(x+(i-1.5)*width,v,width,label=l,color=c);ax.bar_label(b,fmt='%.0f%%',padding=2,fontsize=8)
ax.set(xticks=x,xticklabels=['Nominal','Mass variation','Wind','Combined'],ylabel='Safe landings (%)',ylim=(0,116));ax.set_yticks([0,25,50,75,100]);ax.grid(axis='y',alpha=.18);ax.set_axisbelow(True);ax.legend(loc='upper center',bbox_to_anchor=(.5,1.09),ncols=4,frameon=False,fontsize=9)
fig.savefig(R/'scenario_success.png',dpi=190);plt.close(fig)
fig,ax=plt.subplots(1,2,figsize=(8.5,3.1),layout='constrained')
for i,key in enumerate(['shaped','naive']):
 h=D['history'][key];ax[i].plot([a['iteration'] for a in h],[a['dev_reward'] for a in h],color=colors[i+1],lw=2.5)
 ax[i].set(title=['Shaped objective','Naive bonus objective'][i],xlabel='CEM iteration',ylabel='Best mean development return');ax[i].grid(alpha=.2)
fig.savefig(R/'training_curves.png',dpi=190);plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(8.5,3.8),layout='constrained')
for i,(n,l,c) in enumerate(zip(names,labels,colors)):
 demo=D['demos']['combined'][n];tr=np.array(demo['trace']);t=np.arange(len(tr))*demo['dt']
 axes[0].plot(tr[:,0],tr[:,1],color=c,lw=2,label=l);axes[0].scatter(tr[-1,0],tr[-1,1],color=c,s=20)
 axes[1].plot(t,tr[:,1],color=c,lw=2,label=l)
safe=D['demos']['combined']['RL shaped']['safe']
for site,ok in zip([-2,0,2],safe):
 axes[0].plot([site-.48,site+.48],[0,0],color='#087f78' if ok else '#bb553d',lw=5,solid_capstyle='butt')
 axes[0].text(site,-.23,'SAFE' if ok else 'HAZARD',ha='center',fontsize=8,color='#087f78' if ok else '#a83e2d')
axes[0].set(xlim=(-2.7,2.7),ylim=(-.4,None),xlabel='Horizontal position (model units)',ylabel='Altitude (model units)',title='Terrain-aware flight path')
axes[1].set(xlabel='Model time',ylabel='Altitude (model units)',title='Altitude over time')
for ax in axes:ax.grid(alpha=.2)
axes[1].legend(loc='upper right',frameon=False,fontsize=8)
fig.savefig(R/'combined_trajectory.png',dpi=190);plt.close(fig)
