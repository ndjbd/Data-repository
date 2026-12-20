from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd().parents[1]))
import numpy as np,rasterio as rio,pyproj
ag=Path('../../ag');ei=Path('../../ei');wd=ag.resolve().parent
fig=Path('../../../outputs/Ag/Figures')
data=wd.parent/'data'
D=ei/'data'
import csv
distance=np.load('../dist.npy').ravel()
assert distance.size==1020*1260 and np.isfinite(distance).all()
def bands(d):
 return {'All':d>=0,'<100':d<100,'100-<250':(d>=100)&(d<250),'>=250':d>=250}
def table(name,rows):
 with open(name+'.csv','w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,list(rows[0]))
  w.writeheader();w.writerows(rows)
periods=['1951-1975','1976-2000','2001-2025']
L=np.load('../surface.npz');r=[]
for label,m in bands(distance).items():
 r.append(dict(distance_km=label,**{k+'_km2':L[k].ravel()[m].sum(dtype=float) for k in ('land','eco','sparse','bare','crop','built')}))
table('CoverByDistance',r)
r=[];changes=[]
modes=['original','natural','expanded']
def read(mode):
 v=dict(np.load(mode+'.npz'));i=v['ids']
 assert len(np.unique(i))==len(i)
 return v,i,v['area'].astype(float),distance[i],v['grade']>0
for mode in modes:
 v,i,a,d,G=read(mode)
 print(mode,len(i),a.sum())
 for p,g in zip(periods,G):
  total=a[g].sum()
  for label,m in bands(d).items():
   b=m&g
   ci=a[b].sum()
   r.append(dict(run=mode,period=p,distance_km=label,
    domain_cells=int(m.sum()),domain_km2=a[m].sum(),candidate_cells=int(b.sum()),candidate_km2=ci,
    candidate_eco_km2=v['eco'][b].sum(dtype=float),
    candidate_sparse_km2=v['sparse'][b].sum(dtype=float) if mode=='expanded' else 0.,
    candidate_percent_of_domain=100*ci/a[m].sum(),percent_of_all_candidate_km2=100*ci/total))
   print(p,label,round(a[m].sum(),1),round(ci,2),round(100*ci/total,4),int(b.sum()))
 for label,m in bands(d).items():
  old,new=G[1],G[2]
  changes.append(dict(run=mode,distance_km=label,mid_km2=a[m&old].sum(),recent_km2=a[m&new].sum(),
               exit_km2=a[m&old&~new].sum(),entry_km2=a[m&~old&new].sum(),retained_km2=a[m&old&new].sum()))
table('HistoricalByDistance',r)
table('ChangeByDistance',changes)
# Separate the effect of changing the regional reference from area added through the new mask.
v,i,a,d,G=read('natural');z,j,b,h,U=read('expanded')
look=np.full(len(distance),-1,int);look[j]=np.arange(len(j))
assert (look[i]>=0).all()
assert np.array_equal(v['month'],z['month'][look[i]])
assert np.array_equal(v['eco'],z['eco'][look[i]])
common=np.zeros(len(j),bool);common[look[i]]=True
out=[]
for p,g,u in zip(periods,G,U):
 g1=u[look[i]]
 for label,m in bands(d).items():
  n=bands(h)[label]&u
  retained=a[m&g&g1].sum();new=a[m&~g&g1].sum();lost=a[m&g&~g1].sum()
  more=z['eco'][n&~common].sum(dtype=float)
  sparse=z['sparse'][n].sum(dtype=float)
  assert abs(retained+new+more+sparse-b[n].sum())<.1
  out.append(dict(period=p,distance_km=label,natural_original_only_km2=lost,natural_retained_km2=retained,
                  natural_new_on_common_cells_km2=new,natural_newly_eligible_km2=more,
                  added_sparse_km2=sparse,expanded_candidate_km2=b[n].sum()))
table('CandidateComponents',out)
