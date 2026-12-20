"""Reproduce the agricultural accounts, subsequent exposure and scenario summaries."""
import sys, csv, io, os
from pathlib import Path
base=Path(__file__).resolve().parent
src=base.parents[1]
dest=src/'outputs/Land Value/Results'
dest.mkdir(exist_ok=True,parents=True)
if (base.parent/'aus.py').is_file():
 sys.path.insert(0,str(base.parent));import aus
import numpy as np
from scipy.spatial.distance import cdist
def read(f):
 with (src/f).open(encoding='utf-8-sig') as fp:return list(csv.DictReader(fp))
def write(name,L):
 with (dest/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as fp:
  c=csv.DictWriter(fp,list(L[0].keys()));c.writeheader();c.writerows(L)
def z(name):return np.load(src/('work/'+name+'.npz'),allow_pickle=False)
c=z('ag/climate');ids=c['ids'];events=c['events'][50:];initial=c['grade'][1]>0;recent=c['grade'][2]>0
assert np.array_equal(c['transition'],2*initial.astype(int)+recent)
w=z('ag/weights');stock=w['stock']
reg=z('ag/survey/grid')['sa2'].ravel()[ids]
area7=z('ag/land/grid30')['area'][:7].reshape(7,-1)[:,ids]
built=z('ag3/surface')['built'].ravel()[ids]>0
rows=read('outputs/Ag/Analysis/Economy/RegionalProduction.csv')
vintages=read('outputs/Ag/Analysis/Economy/CensusComparisons.csv')
coeff={(int(s['code']),s['commodity']):float(s['published_sum_AUD'])/float(s['eligible_km2']) for s in rows if s['geography']=='sa2' and float(s['eligible_km2'])>0}
codes,m=np.unique(reg,return_inverse=True);m=m.ravel()
q7=np.empty_like(area7)
for name,index in [('crop',[2,3,5,6]),('grazing',[0,1,4])]:
 q7[index]=area7[index]*np.array([coeff.get((int(h),name),0) for h in codes])[m]
assert np.allclose(q7.sum(0),w['flow'],rtol=1e-8,atol=.001),np.max(abs(q7.sum(0)-w['flow']))
Q=q7.sum(0);area=area7.sum(0)
C=q7[[2,3,5,6]].sum(0);L=q7[[0,1,4]].sum(0)
assert np.allclose(C+L,Q)
assert events.shape==(25,len(ids)) and np.all(np.isin(events,[0,1]))
assert abs(Q.sum()-53516167051.11)<.1
assert abs(Q[recent].sum()-1125144265.665)<.1
assert abs(Q[initial].sum()-2668615037.053)<.1
# Sector mix standardisation at screen-wide rates. Every rate is in AUD per hectare.
ac=area7[[2,3,5,6]].sum(0)*100
ag=area7[[0,1,4]].sum(0)*100
assert np.allclose(ac+ag,area*100)
rc=C.sum()/ac.sum();rg=L.sum()/ag.sum();mean=Q.sum()/(area.sum()*100)
acc=[]
for label,mask in [('All',ids>=0),('Earlier',initial),('Recent',recent),('Exit',initial&~recent),('Entry',~initial&recent),('Retained',initial&recent)]:
 A=area[mask].sum();q=Q[mask].sum();qp=100*q/Q.sum();ap=100*A/area.sum()
 acc.append(dict(group=label,farm_km2=A,farm_pct=ap,gross_AUD=q,output_pct=qp,relative_output_density=qp/ap,gross_per_farm_ha=q/(A*100),crop_AUD=C[mask].sum(),livestock_AUD=L[mask].sum(),livestock_pct=100*L[mask].sum()/q,asset_pct=100*stock[mask].sum()/stock.sum()))
 u=ac[mask].sum()/(A*100);v=C[mask].sum()/ac[mask].sum();y=L[mask].sum()/ag[mask].sum()
 std=u*rc+(1-u)*rg
 mix=std-mean;cloc=u*(v-rc);gloc=(1-u)*(y-rg)
 assert np.isclose(mean+mix+cloc+gloc,q/(A*100))
 acc[-1].update(crop_land_pct=100*u,crop_rate=v,grazing_rate=y,common_rates_per_ha=std,mix_per_ha=mix,crop_region_per_ha=cloc,grazing_region_per_ha=gloc)
 print(label,*[round(x,4) for x in [A,ap,q/1e8,qp,qp/ap,q/(A*100),100*L[mask].sum()/q,100*stock[mask].sum()/stock.sum()]])
write('fixed_footprint',acc)
checks=[]
for t in vintages:
 def item(k):return float(t[k])
 def total(grp,key):return item(grp+'_'+key)+item('Retained_'+key)
 prev,now=total('Exit','flow'),total('Entry','flow')
 ta=sum(item(a+'_area') for a in ('Entry','Exit','Neither','Retained'));tq=item('in_domain')
 va=total('Exit','area');vb=total('Entry','area')
 x=dict(land_use=t['cover'],census=t['year'],allocation=t['regional_unit'],earlier_share_pct=100*prev/tq,recent_share_pct=100*now/tq,change_pp=100*(now-prev)/tq,earlier_density=(prev/tq)/(va/ta),recent_density=(now/tq)/(vb/ta),earlier_livestock_pct=100*total('Exit','animals')/prev,recent_livestock_pct=100*total('Entry','animals')/now,livestock_gap_share_pct=100*(item('Exit_animals')-item('Entry_animals'))/(prev-now))
 checks.append(x)
write('alternative_accounts',checks)
print('range',[(j,round(min(a[j] for a in checks),3),round(max(a[j] for a in checks),3))for j in list(x)[3:]])
lat,lon=np.deg2rad([-10-(ids//1260+.5)/30,112+(ids%1260+.5)/30])
xyz=np.column_stack([np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)])
inc=np.flatnonzero((reg>0)&(initial)&(area>0))
by=np.unique(reg[inc])
select=np.flatnonzero(np.isin(reg,by)&(area>0)&(reg>0))
ix=select[np.argsort(reg[select],kind='stable')]
part=np.split(ix,np.flatnonzero(np.diff(reg[ix]))+1)
f=events.astype('d')
draw={}
for b in [1,3,5]:
 rng=np.random.default_rng(20261220)
 draw[b]=(rng.integers(0,25,(10000,(25+b-1)//b,1))+np.arange(b)).reshape(10000,-1)[:,:25]%25
summary=[];annual=[]
def compare(name,vecs,km=0,nourban=False):
 m=vecs if vecs.ndim==2 else vecs[None,:]
 T=np.zeros(len(ids));B=np.zeros(len(ids));count=0;nreg=0
 for arr in part:
  if nourban:arr=arr[~built[arr]]
  j=arr[initial[arr]];k=arr[~initial[arr]]
  if len(j)*len(k)==0: continue
  if km:
   dist=cdist(xyz[j],xyz[k])
   allow=dist<=2*np.sin(km/(2*6371.0088))
  valid=False
  for x in m:
   t=x[j];u=x[k]
   if not (t.sum()>0 and u.sum()>0): continue
   if km:
    weights=allow*u
    tot=weights.sum(1)
    if not np.any((tot>0)&(t>0)):continue
    T[j]+=t*(tot>0);B[k]+=(weights*np.divide(t,tot,out=np.zeros_like(t),where=tot>0)[:,None]).sum(0)
   else:T[j]+=t;B[k]+=u*(t.sum()/u.sum())
   valid=True;count+=1
  nreg+=int(valid)
 assert np.isclose(T.sum(),B.sum()) and T.sum()>0
 assert not (np.any(T[~initial]) or np.any(B[initial]))
 target=f@T/T.sum()*100;other=f@B/B.sum()*100;gap=target-other
 res=dict(account=name,limit_km=km or 'unlimited',no_urban=int(nourban),regions=nreg,strata=count,target_weight=T.sum(),covered_pct=T.sum()/m[:,initial].sum()*100,candidate_pct=target.mean(),other_pct=other.mean(),gap_pp=gap.mean(),negative_years=np.sum(gap<0),min_pp=gap.min(),max_pp=gap.max())
 for b in draw:
  lo,hi=np.percentile(gap[draw[b]].mean(1),[2.5,97.5])
  res['lo'+str(b)]=lo;res['hi'+str(b)]=hi
 for year,a,h in zip(range(2001,2026),target,other):
  annual.append(dict(account=name,limit_km=km or 'unlimited',no_urban=int(nourban),year=year,candidate_pct=a,other_pct=h,gap_pp=a-h))
 summary.append(res)
 print(name,km,nourban,nreg,count,*[round(float(res[a]),4) for a in ['covered_pct','candidate_pct','other_pct','gap_pp','lo3','hi3','negative_years']])
 return res
for k,V in [('gross_SA2',Q),('asset_SA2',stock),('area_SA2',area),('crops_SA2',C),('livestock_SA2',L),('gross_SA2_sector',np.stack([C,L])),('area_SA2_use',area7),('gross_SA2_use',q7)]:
 c0=compare(k,V)
 if k=='gross_SA2':assert abs(c0['gap_pp']-.446840989173)<1e-8
 if k=='asset_SA2':assert abs(c0['gap_pp']+.019365429805)<1e-8
compare('gross_SA2_use',q7,nourban=True)
for km in [25,50]:
 compare('gross_SA2_use',q7,km=km)

# Regional concentration and dependence on areas with no allocated value.
codes,ri=np.unique(reg,return_inverse=True);ri=ri.ravel()
def sumc(x):return np.bincount(ri,x,minlength=len(codes))
regional=sumc(Q*recent)
top=codes[np.argsort(-regional)]
concentration=[];sensitivity=[]
for label,sel in [('Earlier',initial),('Recent',recent)]:
 vals=sumc(Q*sel)
 order=np.argsort(-vals)
 for pos in [1,5,10]:
  a=vals[order[:pos]].sum()
  concentration.append(dict(group=label,top_n=pos,amount=a,share_pct=100*a/vals.sum(),codes='/'.join(map(str,codes[order[:pos]]))))
 for name,keep,ar in [('All',ids>=0,area),('Exclude urban cells',~built,area),('Positive allocation only',ids>=0,(area7*(q7>0)).sum(0)),('Drop largest recent region',reg!=top[0],area),('Drop five largest recent regions',~np.isin(reg,top[:5]),area)]:
  h=keep&sel
  a=100*ar[h].sum()/ar[keep].sum()
  b=100*Q[h].sum()/Q[keep].sum()
  sensitivity.append(dict(group=label,selection=name,farm_share_pct=a,output_share_pct=b,relative_density=b/a,allocation_zero_pct=100*(1-(area7[:,h]*(q7[:,h]>0)).sum()/area[h].sum())))
print('Top one and top five shares',[(r['group'],r['top_n'],round(r['share_pct'],3)) for r in concentration if r['top_n']!=10])
print('Newer',[(r['selection'],round(r['relative_density'],3)) for r in sensitivity if r['group']=='Recent'])
write('sensitivity',sensitivity);write('concentration',concentration)

# Farm hectares and production restricted to the same vegetation footprint.
natural=z('landvalue/overlap')['strict']
frac=np.divide(natural,area7,out=np.zeros_like(area7),where=area7>0)
assert frac.max()<1.000001
Qn=q7*frac
check=[]
def shares(purpose,wgt,ha,selected,valid=None):
 if valid is None:valid=np.ones(len(ids),bool)
 xx=selected&valid
 num=ha[xx].sum();tot=ha[valid].sum();fr=wgt[xx].sum();full=wgt[valid].sum()
 check.append(dict(test=purpose,eligible_farm_km2=tot,candidate_farm_km2=num,reference_AUD=full,candidate_AUD=fr,area_share_pct=100*num/tot,value_share_pct=100*fr/full,concentration=(fr/full)/(num/tot)))
for k,selection in [('Earlier',initial),('Recent',recent)]:
 shares(k+'_overlap',Qn.sum(0),natural.sum(0),selection)
 for v,alt in zip(c['variant'][:6],c['alternatives'][:6]):
  shares(k+'_'+str(v),Q,area,(alt>=2) if k=='Earlier' else (alt%2==1))
 for bw in [25,50,100]:
  h=z('ag3/stages')
  shares(k+'_same_band_'+str(bw),Q,area,h['w'+str(bw)][1 if k=='Earlier' else 2,3].astype(bool),h['support'+str(bw)]>=500)
write('map_checks',check)
print('Extra checks',[(t['test'],*[round(t[g],3) for g in ['value_share_pct','concentration']]) for t in check])
compare('gross_SA2_use_overlap',Qn)
summary[-1]['original_covered_pct']=100*summary[-1]['target_weight']/Q[initial].sum()
for item in summary:item.setdefault('original_covered_pct',item['covered_pct'])
write('exposure_summary',summary);write('paired_years',annual)
ev=c['events'];size=c['area'].astype('d')
r0=[]
for start,stop in [(1951,1975),(1976,2000),(2001,2025)]:
 Z=ev[start-1951:stop-1950]
 out=Z@Q
 r0.append(dict(start=start,end=stop,mean_output_AUD=out.mean(),mean_pct=out.mean()/Q.sum()*100))
write('historical_exposure',r0)
future=[]
for j,sc in enumerate(c['scenario']):
 vals=(c['model_events'][5*j:5*j+5].astype('d')@Q)/25.
 mshare=100*vals/Q.sum()
 row=dict(scenario=str(sc),median_pct=np.median(mshare),min_pct=mshare.min(),max_pct=mshare.max(),median_AUD=np.median(vals))
 for model,share in zip(c['modelnames'],mshare):row[str(model)+'_pct']=share
 future.append(row)
write('scenarios',future)
print('reference',r0)
print('future',[(i['scenario'],round(i['median_pct'],2)) for i in future])
