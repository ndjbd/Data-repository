from extent import *
import rasterio as rio
from rasterio.transform import from_origin
F=O/'GIS';F.mkdir(exist_ok=True)
m=dict(np.load(W/'stages.npz'))
def write(n,data,typ='uint8',na=255):
 ct=dict(driver='GTiff',crs='EPSG:4326',width=1260,height=1020,count=len(data),dtype=typ,nodata=na,transform=from_origin(112,-10,1/30,1/30),compress='deflate',tiled=True)
 with rio.open(F/(n+'.tif'),'w',**ct) as dst:
  for i,(k,z) in enumerate(data.items(),1):
   assert np.count_nonzero(z!=na)
   dst.write(z.reshape(1020,1260).astype(typ),i);dst.set_band_description(i,k)
 with rio.open(F/(n+'.tif')) as src:
  assert all(np.array_equal(src.read(i).ravel(),z.astype(typ)) for i,z in enumerate(data.values(),1))
def layer(x):
 z=np.full(D.shape,255,'uint8');z[land['land']>0]=0;z[ids]=x;return z
write('CoastalDistance',{'km_to_mapped_coast':np.where(land['land']>0,D,-9999)},'float32',-9999)
write('Screen',dict(**{n:layer(1+g.astype('u1')) for n,g in zip(period,G)},qualifying_windows_plus_one=layer(cl['eligible'].sum(0)+1)))
write('RecentCriteria',{'last_stage_passed':layer(1+m['standard'][2,:4].sum(0))})
write('RecentSameBand',{f'{k}_km':layer(np.where(m['support'+str(k)]>=500,1+G[2].astype(int)+2*m['w'+str(k)][2,3],5)) for k in (25,50,100)})
(F/'Legend.md').write_text("""# Coast and screening layers

Every raster is a 1/30° grid in EPSG:4326. The upper left outer corner is 112°E, 10°S. Colours in Figure 1 refer to the classification of cells. Areas use only the relevant vegetation fraction within each cell. Do not multiply counts of cells by a constant cell area.

- CoastalDistance records approximate distance in kilometres from the cell centre to the mapped coast. No data is −9999. Other files use 255 as no data and zero for land outside the main screen.
- Screen bands 1–3 are ordered 1951–1975, 1976–2000 and 2001–2025. One means screened and unsuccessful, two means candidate. Band 4 stores one plus the number of qualifying 25-year windows. Subtract one only for screened cells.
- RecentCriteria covers 2001–2025. One means initially eligible but failed cooling, two passed cooling only, three passed joint cooling and rainfall, four also passed the hot-year cap and five passed all tests. This order is a bookkeeping convention.
- RecentSameBand uses 25, 50 and 100 km bands. One means neither classification, two means the original only, three means the matched classification only and four means both. Five means the distance-matched neighbourhood contained less than 500 km² and the cell is excluded from paired comparisons.

The surface is a screening tool for seasonal climate. Small wet habitats or biologically verified refuges cannot be inferred from individual pixels.
""",encoding='utf8')
print('GIS layers verified')
