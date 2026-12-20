from pathlib import Path
import sys,csv
W=Path(__file__).resolve().parent
sys.path.insert(0,str(W.parent))
if (W.parent/'aus.py').exists():import aus
import numpy as np
O=W.parents[1]/'outputs/Ag3/Analysis';O.mkdir(parents=True,exist_ok=True)
def save(n,rs):
 with (O/(n+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  q=csv.DictWriter(f,list(rs[0]));q.writeheader();q.writerows(rs)
def val(x):return x.sum(dtype='d')
D=np.load(W/'dist.npy').ravel();cl=np.load(W.parent/'ag/climate.npz')
ids=cl['ids'];a=cl['area'].astype('d');d=D[ids];G=cl['grade']>0
fields=['land','territory','eco','sparse','bare','crop','built']
loc=W/'surface.npz'
if not loc.exists():
 z=np.load(W.parent/'land/australia30.npz')
 np.savez_compressed(loc,**{k:z[k] for k in fields})
land={k:v.ravel() for k,v in np.load(loc).items()}
bins=[(0,1e4,'All'),(0,25,'0-25'),(25,50,'25-50'),(50,100,'50-100'),(100,250,'100-250'),(250,500,'250-500'),(500,1e4,'500+'),(0,100,'0-100'),(100,1e4,'100+'),(250,1e4,'250+')]
period=['1951-1975','1976-2000','2001-2025']
if __name__=='__main__':
 rows=[]
 for lo,hi,name in bins:
  z=(D>=lo)&(D<hi); el=z[ids]
  ij={k+'_km2':val(v[z]) for k,v in land.items()}
  row=dict(distance_km=name,**ij,eligible_km2=val(a[el]),eligible_cells=el.sum(),any_km2=val(a[el&cl['eligible'].any(0)]))
  for i,g in enumerate(G):
   count=val(a[el&g])
   row.update({period[i]+'_'+k:v for k,v in dict(km2=count,eligible_pct=count/val(a[el])*100,share_pct=count/val(a[g])*100,cell_count=(el&g).sum(),national_pct=count/7688287*100).items()})
  rows.append(row)
  print(name,*[round(row[k],2) for k in ['land_km2','sparse_km2','eligible_km2','any_km2','1951-1975_km2','1976-2000_km2','2001-2025_km2','2001-2025_eligible_pct','2001-2025_share_pct']])
 save('CoastAreas',rows)
 windows=[]
 for k,gg in enumerate(cl['eligible']):
  windows.append(dict(first=1951+k,last=1975+k,**{name:val(a[(d>=lo)&(d<hi)&gg]) for lo,hi,name in bins}))
 save('InlandWindows',windows)
 for n in ['250+','500+']:
  print('most',n,max(windows,key=lambda r:r[n]))
 for i,g in enumerate(G):
  print(period[i],val(a[g])/7688287*100,val(a[g])/val(a)*100, d[g].max())
 print('All screen',val(a)/val(land['land'])*100)
