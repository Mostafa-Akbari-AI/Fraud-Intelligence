"""Publication and application figures from verified WP3.1 artifacts."""
from pathlib import Path
import json,csv,shutil
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,FancyArrowPatch
W=Path(__file__).resolve().parents[1];R=W.parent;D=W/'documentation';F=D/'figures';F.mkdir(parents=True,exist_ok=True);G=D/'diagrams';G.mkdir(exist_ok=True);A=W/'application';P=W/'research';data=json.loads((P/'publication_data.json').read_text(encoding='utf8'));test=json.loads((P/'historical_test_evaluation.json').read_text(encoding='utf8'));sel=json.loads((P/'final_selection.json').read_text(encoding='utf8'));cfg=json.loads((W/'feature_groups.json').read_text(encoding='utf8'));inventory=[]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.titlecolor':'#163656','svg.fonttype':'none'})
def save(name,title,fig,source='WP3.1 saved outputs',directory=F):
 fig.tight_layout()
 for ext in ['png','svg','pdf']:fig.savefig(directory/(name+'.'+ext),dpi=300,bbox_inches='tight')
 plt.close(fig);inventory.append({'id':name,'title':title,'png':(directory/(name+'.png')).relative_to(D).as_posix(),'svg':(directory/(name+'.svg')).relative_to(D).as_posix(),'pdf':(directory/(name+'.pdf')).relative_to(D).as_posix(),'source':source,'dpi':300})
for name,x,y,xlab,ylab in [('historical_test_pr','recall','precision','Recall','Precision'),('historical_test_roc','fpr','tpr','False positive rate','True positive rate')]:
 fig,ax=plt.subplots(figsize=(7,4.7));ax.plot(data[x],data[y],color='#416da8');ax.set(xlabel=xlab,ylabel=ylab,title=data['model']+' | historically observed Test',xlim=(-.02,1.02),ylim=(-.02,1.02));save(name,ylab+' curve',fig)
fig,ax=plt.subplots(figsize=(6,4.8));m=test['metrics'];cm=np.array([[m['TN'],m['FP']],[m['FN'],m['TP']]]);ax.imshow(np.log1p(cm),cmap='Blues');ax.set_xticks([0,1],['Legitimate','Fraud']);ax.set_yticks([0,1],['Legitimate','Fraud']);ax.set(xlabel='Predicted class at frozen threshold',ylabel='Benchmark label',title='Frozen NoGeo policy | Test confusion')
for i in range(2):
 for j in range(2):ax.text(j,i,f'{cm[i,j]:,}',ha='center',va='center',color='white' if cm[i,j]>50000 else '#163656',fontsize=17,fontweight='bold')
ax.text(.5,-.17,'Color uses log(1 + count); labels are actual counts.',transform=ax.transAxes,ha='center',fontsize=9);save('historical_test_confusion','Historical Test confusion matrix',fig)
fig,ax=plt.subplots(figsize=(7,4.7))
for r,color in zip(data['reliability'],['#8d9eb7','#416da8']):ax.plot(r['mean'],r['fraction'],'o-',label=r['name'],color=color,ms=4)
ax.plot([0,1],[0,1],ls='--',color='#6b7280');ax.legend(frameon=False);ax.set(xlabel='Mean predicted probability',ylabel='Observed positive fraction',title='Frozen NoGeo | Test calibration');save('historical_test_calibration','Test reliability',fig)
curve=pd.read_csv(P/f"{sel['selected']}_threshold_curve.csv");fig,ax=plt.subplots(figsize=(7,4.7));ax.plot(curve.threshold,curve.Cost,color='#416da8');ax.axvline(data['threshold'],color='#a45769',label='Frozen threshold');ax.legend(frameon=False);ax.set(xlabel='Calibrated probability threshold',ylabel='Hypothetical cost 8 FN + FP',title='Development threshold selection');save('cost_threshold','Development cost threshold curve',fig)
for name,file,key,title in [('ablation_comparison','ablation_results.csv','model','Corrected R07 | final Validation third'),('innovation_comparison','innovation_results.csv','state','Corrected R06 | final Validation third')]:
 z=pd.read_csv(P/file);fig,axs=plt.subplots(1,2,figsize=(9.2,4.1));labels=z[key].tolist()[::-1];axs[0].barh(labels,z.AP.tolist()[::-1],color='#416da8');axs[0].set(xlabel='Average precision',xlim=(0,1));axs[1].barh(labels,z.Cost.tolist()[::-1],color='#7b99bd');axs[1].set(xlabel='Hypothetical cost 8 FN + FP');fig.suptitle(title,color='#163656',fontweight='bold');save(name,title,fig,'Corrected saved R06/R07 output tables; raw-score policies')
bud=pd.read_csv(P/'alert_budget_results.csv');fig,ax=plt.subplots(figsize=(7,4.7));ax.plot(100*bud.budget,bud.recall,'o-',color='#416da8');ax.set(xlabel='Inspected population (%)',ylabel='Captured fraud-label fraction',title='Development candidate-selection review budgets');save('alert_budget','Development review budgets',fig)
sh=data['shap'];names=np.array(sh['names']);imp=np.array(sh['weighted_importance']);vals=np.array(sh['contributions']);order=np.argsort(imp)[-10:];fig,ax=plt.subplots(figsize=(7.1,3.8));ax.barh(names[order],imp[order],color='#416da8');ax.set_xlabel('Population-weighted mean absolute raw-margin contribution');save('shap_importance','Selected NoGeo global TreeSHAP',fig,'Genuine 120-row outcome-stratified sample; population weights')
fig,ax=plt.subplots(figsize=(7.1,3.8));rng=np.random.default_rng(42)
for j,k in enumerate(order):ax.scatter(vals[:,k],j+rng.uniform(-.2,.2,len(vals)),s=7,alpha=.55,color='#416da8')
ax.set_yticks(range(len(order)),names[order]);ax.set_xlabel('Signed raw-margin contribution; unweighted sample points');ax.axvline(0,color='#cccccc',lw=.8);save('shap_beeswarm','Selected NoGeo TreeSHAP sample',fig)
for loc in sh['locals']:
 values=np.array(loc['contributions']);ix=np.argsort(-abs(values))[:10];values=np.r_[values[ix],values.sum()-values[ix].sum()];labels=list(names[ix])+['All remaining features'];starts=loc['base']+np.r_[0,np.cumsum(values)[:-1]];fig,ax=plt.subplots(figsize=(7.5,4));ax.barh(labels,values,left=starts,color=np.where(values>0,'#b25165','#416da8'));ax.axvline(loc['base'],ls='--',color='#8a9db7',label='Base margin');ax.axvline(loc['margin'],ls=':',color='#163656',label='Final raw margin');ax.set_xlabel('Cumulative raw XGBoost margin');ax.legend(frameon=False,fontsize=9);save('waterfall_'+loc['outcome'],'Genuine '+loc['outcome']+' explanation',fig)
comparison=pd.read_csv(P/'operational_candidate_comparison.csv');fig,axs=plt.subplots(1,2,figsize=(9.2,4.1));axs[0].barh(comparison.model[::-1],comparison.Recall[::-1],color='#416da8');axs[0].axvline(.9,ls='--',color='#a45769',label='Target');axs[0].set(xlabel='Recall on candidate selection',xlim=(0,1));axs[0].legend(frameon=False);axs[1].barh(comparison.model[::-1],comparison.Cost[::-1],color='#7b99bd');axs[1].set_xlabel('Hypothetical cost');fig.suptitle('Operational candidate selection | identical development population',color='#163656',fontweight='bold');save('operational_comparison','Operational candidate comparison',fig)
# Preserve valid descriptive WP1 assets; these do not contain obsolete model comparisons.
for name in ['eda_class_distribution','eda_amount_distribution','eda_hourly_fraud','eda_category_fraud','eda_behavior_geography','dataset_split']:
 for ext in ['png','svg','pdf']:shutil.copyfile(R/f'Fraud_Intelligence_Final_Documentation/figures/{name}.{ext}',F/(name+'.'+ext))
 inventory.append({'id':name,'title':name.replace('_',' '),'png':'figures/'+name+'.png','svg':'figures/'+name+'.svg','pdf':'figures/'+name+'.pdf','source':'Previously verified canonical WP1 descriptive aggregation; unchanged','dpi':300})

def diagram(name,labels):
 fig,ax=plt.subplots(figsize=(10,2.7));ax.set_xlim(0,10);ax.set_ylim(0,2.5);ax.axis('off');pos=[];slots=[0,1,2,5,4,3]
 for i,label in enumerate(labels):
  row,col=divmod(slots[i],3);x=.2+col*3.3;y=1.38-row*1.14;pos.append((x,y));ax.add_patch(FancyBboxPatch((x,y),2.95,.76,boxstyle='round,pad=.02,rounding_size=.07',edgecolor='#38639b',facecolor='#f0f5fb'));ax.text(x+1.475,y+.38,label,ha='center',va='center',fontsize=12,color='#163656')
 for (x,y),(xx,yy) in zip(pos,pos[1:]):
  if yy==y:start,end=((x+2.99,y+.38),(xx-.04,yy+.38)) if xx>x else ((x-.04,y+.38),(xx+2.99,yy+.38))
  else:start,end=(x+1.475,y-.03),(xx+1.475,yy+.79)
  ax.add_patch(FancyArrowPatch(start,end,arrowstyle='-|>',mutation_scale=12,color='#57718d',lw=1.1))
 save(name,name.replace('_',' '),fig,'Verified WP3.1 implementation and chronological protocol',G)
diagram('overall_architecture',['Preserved web UI\nand Streamlit','FastAPI and shared\ntransaction service','WP1 causal pipeline\n31 engineered inputs','Select 22 NoGeo inputs\nand saved preprocessing','Frozen NoGeo booster\nPlatt and decision policy','SQLite assessment and\nexact TreeSHAP evidence'])
diagram('offline_research',['Train population\nfit only affected model','Validation first third\nshared early stopping','Next chronological block\nfit calibration candidates','Next block select\nminimum Brier method','Next block select\nrecall constrained cost','Final block select model\nthen freeze before Test'])
diagram('live_inference',['Validate 17 raw fields\npreserve identifier digits','Use strictly earlier\nprovided or local context','Derive 31 WP1 features\nreport missing context','Select 22 fitted inputs\napply saved preprocessing','NoGeo raw score\nthen saved Platt once','Backend threshold and\nrisk band returned to UI'])
diagram('calibration_policy',['Raw probability p\nfrom frozen NoGeo','Clip then logit\nuse fitted coefficients','Platt calibrated q\nno online fitting','q >= frozen threshold\n'+format(data['threshold'],'.17g'),'Risk band uses q\nscore is 100 q','Review recommendation\nnot confirmed fraud'])
diagram('database_history',['Canonical input ID\nand validated content','Check identity and\nmodel version on retry','Strict chronology and\ncausal context filtering','Compute and store\nactual feature snapshot','Commit successful row\npartial batch errors explicit','History filters and export\nno automatic deletion'])
diagram('explainability_flow',['Stored engineered\n31-feature snapshot','Select actual fitted\n22 NoGeo feature inputs','Saved sparse transform\nand exact booster TreeSHAP','Aggregate one-hot columns\nto actual input features','Verify additive sum\nin raw-margin space','Original explanation dialog\nno probability decomposition'])
diagram('frontend_backend',['Original seven-view\nfrontend and wordmark','Shared API metadata\nand backend decisions','Selected model and\nversioned risk policy','SQLite results and\nhistory-context warnings','Saved corrected science\nand actual chart assets','Streamlit companion\nuses the same backend'])
with (D/'FIGURE_INVENTORY.csv').open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=inventory[0]);w.writeheader();w.writerows(inventory)
for p in F.glob('*.png'):shutil.copyfile(p,A/'frontend/figures'/p.name)
print('Prepared',len(inventory),'genuine publication-quality figure sets')
