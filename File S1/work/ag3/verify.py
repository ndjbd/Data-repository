from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd().parents[1]))
import numpy as np,rasterio as rio,pyproj
ag=Path('../../ag');ei=Path('../../ei');wd=ag.resolve().parent
fig=Path('../../../outputs/Ag/Figures')
data=wd.parent/'data'
D=ei/'data'
import csv
def rows(n):
 with open(n+'.csv',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
full=rows('HistoricalByDistance')
changes=rows('ChangeByDistance');components=rows('CandidateComponents')
for name in ('original','natural','expanded'):
 x=np.load(name+'.npz')
 f=np.flatnonzero(x['grade'][1]>0)
 print(name,'ids',len(x['ids']),'stage max grade',int(x['grade'].max()),'domain area',x['area'].sum(dtype='d'))
 assert np.all(x['area']>0)
 assert np.array_equal(x['area'],x['eco']+x['sparse'] if name=='expanded' else x['eco'])
 if name=='original':
  src=np.load(ag/'climate.npz')
  for k in ('ids','area','month','grade'):assert np.array_equal(x[k],src[k])
 for t in ['1951-1975','1976-2000','2001-2025']:
  a=[z for z in full if z['run']==name and z['period']==t]
  assert len(a)==4
  for k in ('domain_km2','candidate_km2','percent_of_all_candidate_km2','candidate_eco_km2','candidate_sparse_km2'):
   assert abs(float(a[0][k])-sum(float(z[k]) for z in a[1:]))<.001
  for z in a:
   assert abs(float(z['candidate_eco_km2'])+float(z['candidate_sparse_km2'])-float(z['candidate_km2']))<.1
 for z in changes:
  if z['run']==name:
   assert abs(float(z['exit_km2'])+float(z['retained_km2'])-float(z['mid_km2']))<.001
   assert abs(float(z['entry_km2'])+float(z['retained_km2'])-float(z['recent_km2']))<.001
for z in components:
 compare=[x for x in full if x['run']=='natural' and x['period']==z['period'] and x['distance_km']==z['distance_km']][0]
 assert abs(float(compare['candidate_km2'])-float(z['natural_original_only_km2'])-float(z['natural_retained_km2']))<.001
 assert abs(float(z['expanded_candidate_km2'])-sum(float(z[k]) for k in ('natural_retained_km2','natural_new_on_common_cells_km2','natural_newly_eligible_km2','added_sparse_km2')))<.001
print('Verified domain, original data, coastal sums, transition components and paired decomposition.')
