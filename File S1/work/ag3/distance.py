from pathlib import Path
import sys
W=Path(__file__).resolve().parent
sys.path.insert(0,str(W.parent))
if (W.parent/'aus.py').exists():import aus
import numpy as np,shapely
from scipy.spatial import cKDTree
coast=shapely.from_geojson((W.parent/'land/grid30/aus_outline.geojson').read_text('utf8')).boundary
# Short geodesic distances via 3D unit vectors to densely sampled exterior coastlines.
pts=shapely.get_coordinates(shapely.segmentize(coast,0.004))
def xyz(lon,lat):
 x=np.radians(lon);y=np.radians(lat)
 return np.column_stack((np.cos(y)*np.cos(x),np.cos(y)*np.sin(x),np.sin(y)))
def dist(pts):
 tr=cKDTree(xyz(*pts.T))
 a,b=np.meshgrid(112+(np.arange(1260)+.5)/30,-10-(np.arange(1020)+.5)/30)
 d=tr.query(xyz(a.ravel(),b.ravel()),workers=6)[0]
 return (2*6371.0088*np.arcsin(d/2)).reshape(1020,1260)
d=dist(pts);print(len(pts),d.max())
np.save(W/'dist.npy',d)
g=np.load(W.parent/'ag/climate.npz')
ids=g['ids'];a=g['area'].astype(float);f=d.ravel()[ids]
for gg in g['grade']>0:
 print('total',a[gg].sum(),'coastal pct',[(k,round(100*a[gg&(f<k)].sum()/a[gg].sum(),3)) for k in [25,50,100,150,250,500]],'furthest',f[gg].max())