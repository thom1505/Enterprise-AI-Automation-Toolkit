"""Regenerate manuscript figures from a checked-out Bridgewell repository."""
import argparse,csv,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from matplotlib.patches import Patch
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--out',type=Path,required=True);args=p.parse_args(); root=args.repo; out=args.out;out.mkdir(parents=True,exist_ok=True)
def j(p):return json.loads((root/p).read_text(encoding='utf-8-sig'))
def c(p):return list(csv.DictReader((root/p).open(encoding='utf-8-sig',newline='')))
NAVY='#16354b'; TEAL='#117b80'; GOLD='#c68a32'; BLUE='#5b7f9e'; MUTE='#b5c4ca'; LIGHT='#e8eef0'; DARK='#273d49'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.labelcolor':DARK,'xtick.color':DARK,'ytick.color':DARK,'text.color':DARK,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.axisbelow':True,'figure.facecolor':'white','axes.facecolor':'white'})
def save(fig,name):
    fig.savefig(out/(name+'.png'),dpi=220,bbox_inches='tight',pad_inches=.12);plt.close(fig)
def label_bars(ax,bars,fmt=lambda x:f'{x:,.0f}',pad=2):
    for b in bars: ax.text(b.get_width()+pad,b.get_y()+b.get_height()/2,fmt(b.get_width()),va='center',fontsize=10,fontweight='bold')
ai=j('06_Research_Programme/results_R2c/summary.json')
names=['BM25','BM25 coverage 0.5','Pretrained dense forced','Pretrained dense gated 0.35','Hybrid BM25+dense']
short=['BM25','BM25 coverage 0.5','Dense forced','Dense gated 0.35','BM25 + dense']
ms=[next(i for i in ai['metrics'] if i['method']==k) for k in names]
fig,axs=plt.subplots(1,3,figsize=(10.9,3.25),sharey=True,gridspec_kw={'wspace':.14})
for ax,metric,title in zip(axs,['returned_precision','recall_at_3','unsupported_abstention'],['Returned precision','Recall@3','Unsupported abstention']):
    ys=np.arange(len(ms));v=[m[metric]*100 for m in ms]
    b=ax.barh(ys,v,color=[TEAL if k==3 else BLUE for k in ys],height=.55)
    ax.set_title(title,fontsize=11,fontweight='bold',loc='left');ax.set_xlim(0,115);ax.set_xticks([0,25,50,75,100]);ax.set_xticklabels(['0','25','50','75','100%'],fontsize=8);ax.grid(axis='x',alpha=.2);label_bars(ax,b,lambda x:f'{x:.1f}',1.5)
axs[0].set_yticks(ys,short);axs[0].invert_yaxis();save(fig,'01_retrieval')
incl=c('02_Digital_Inclusion/R4a/data/internet_use_snapshot.csv')
rows=sorted((r for r in incl if int(r['year'])==2024),key=lambda r:float(r['internet_use_pct']),reverse=True)
fig,ax=plt.subplots(figsize=(8.8,4.7));names=[r['country'].replace('Saint Vincent and the Grenadines','St Vincent & Grenadines').replace('Saint Kitts and Nevis','St Kitts & Nevis') for r in rows];v=[float(r['internet_use_pct']) for r in rows]
bars=ax.barh(range(len(rows)),v,color=[TEAL if r['iso3']=='TTO' else BLUE for r in rows],height=.65);ax.set_yticks(range(len(rows)),names,fontsize=10);ax.invert_yaxis();ax.set_xlim(0,103);ax.set_xticks([0,20,40,60,80,100]);ax.xaxis.set_major_formatter(PercentFormatter(100));ax.grid(axis='x',alpha=.22);ax.axvline(sum(v)/len(v),color=GOLD,linestyle='--',lw=1.6,label='Country mean 76.2%');ax.legend(loc='lower right',frameon=False,fontsize=9);label_bars(ax,bars,lambda v:f'{v:.0f}%',1);save(fig,'02_inclusion')
cy=j('03_Cybersecurity/R5d/results/summary.json')
fig,ax=plt.subplots(figsize=(8.3,2.3)); y=[0,1]; a=[cy['list_feasible'],cy['outcomes']['FEASIBLE']]; b=[cy['cases']-a[0],cy['outcomes']['INFEASIBLE']]
ax.barh(y,a,color=TEAL,height=.5,label='Verified feasible');ax.barh(y,b,left=a,color=MUTE,height=.5,label='Other');
for i,(x,z) in enumerate(zip(a,b)):
    ax.text(x/2,i,f'{x:,}',ha='center',va='center',color='white',weight='bold');ax.text(x+z/2,i,f'{z:,}',ha='center',va='center',weight='bold')
ax.set_yticks(y,['List heuristic','R5d bounded planner']);ax.invert_yaxis();ax.set_xlim(0,1500);ax.set_xticks([0,500,1000,1500]);ax.set_xlabel('Synthetic cases (same 1,500 cases)');ax.grid(axis='x',alpha=.18);save(fig,'03_cyber')
gii=c('04_Innovation_Ecosystems/R6a/data/gii2026.csv')
fig,ax=plt.subplots(figsize=(8.6,2.65));ys=np.arange(len(gii))
for i,r in enumerate(gii):
    x=int(r['input']);v=int(r['output']);ax.plot([x,v],[i,i],lw=2,color=MUTE,zorder=1)
    ax.scatter(x,i,color=NAVY,s=65,zorder=2);ax.scatter(v,i,color=GOLD,s=65,zorder=2)
    ax.text(x,i-.18,str(x),ha='center',va='bottom',fontsize=9);ax.text(v,i+.18,str(v),ha='center',va='top',fontsize=9)
ax.set_yticks(ys,[r['economy'] for r in gii]);ax.set_ylim(3.5,-.6);ax.set_xlim(75,130);ax.set_xticks([80,90,100,110,120,130]);ax.grid(axis='x',alpha=.22);ax.set_xlabel('Rank among 139 economies (lower rank number is better)');ax.legend(handles=[plt.Line2D([],[],marker='o',ls='',color=NAVY,label='Input'),plt.Line2D([],[],marker='o',ls='',color=GOLD,label='Output')],loc='upper right',frameon=False,ncol=2,fontsize=9);save(fig,'04_innovation_ranks')
s=j('04_Innovation_Ecosystems/R6a/results/summary.json')['statistics'];fig,ax=plt.subplots(figsize=(8.3,2.35))
vals=[s['greedy_feasible'],s['exact_feasible']];bars=ax.barh([0,1],vals,color=[BLUE,TEAL],height=.53);ax.set_yticks([0,1],['Sequential greedy','Exact enumeration']);ax.invert_yaxis();ax.set_xlim(0,1050);ax.set_xticks([0,250,500,750,1000]);ax.set_xlabel('Feasible fictional scenarios (out of 1,000)');ax.grid(axis='x',alpha=.2);label_bars(ax,bars,lambda v:f'{v:.0f}',12);save(fig,'05_portfolio')
m=j('05_Shared_Infrastructure/R7a/results/summary.json');labels={'SCOPE':'Scope & permissions','AI_BASE':'Retrieval evaluation','CYBER_E':'Cyber evidence design','STAKE':'Stakeholder recruitment','AI_QA':'Retrieval review','DATA':'Data integrity','STAKE_P':'Interview / profile plan','CYBER_P':'Cyber scenario planning','INCL':'Inclusion baseline','INNOV':'Investment options','DRAFT':'Integrated draft','REVIEW':'Independent review slot','REVISE':'Revise draft','HANDOVER':'Conditional handover'};kind={t['id']:t['workstream'] for t in m['mission_tasks']};colors={'shared':NAVY,'ai':TEAL,'cyber':BLUE,'inclusion':GOLD,'innovation':'#795c9c'}
fig,ax=plt.subplots(figsize=(9.7,4.5));assign=m['mission_schedule']['assignments'];y=np.arange(len(assign))
for i,r in enumerate(assign):ax.barh(i,r['finish']-r['start']+1,left=r['start'],height=.66,color=colors[kind[r['id']]])
ax.set_yticks(y,[labels[r['id']] for r in assign],fontsize=9.5);ax.invert_yaxis();ax.set_xlim(0,25);ax.set_xticks([0,4,9,14,19,24],['1','5','10','15','20','25']);ax.set_xlabel('Business day (proposed 25-day horizon)');ax.axvline(21,color=TEAL,lw=1.4,ls='--');ax.grid(axis='x',alpha=.2);ax.legend(handles=[Patch(color=v,label=k.capitalize()) for k,v in colors.items()],loc='lower right',bbox_to_anchor=(1,-.24),ncol=5,frameon=False,fontsize=8);save(fig,'06_calendar')
fig,ax=plt.subplots(figsize=(9,1.7))
for start,end,col,lab in [(2003,2018,BLUE,'Train / fit'),(2019,2021,GOLD,'Validation'),(2022,2024,TEAL,'Final test')]:
 ax.barh(0,end-start+1,left=start,height=.48,color=col);ax.text((start+end+1)/2,0,lab,ha='center',va='center',color='white',weight='bold',fontsize=10)
ax.set_yticks([]);ax.set_xlim(2002.8,2025.2);ax.set_xticks([2003,2008,2013,2019,2022,2025],['2003','2008','2013','2019','2022','end 2024']);ax.set_xlabel('Target observation year (design only; no scores)');save(fig,'07_pycaret_design')
