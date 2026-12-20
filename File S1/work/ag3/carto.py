from pathlib import Path
import sys,csv
W=Path(__file__).resolve().parent
R=W.parents[1];O=R/'outputs/Ag3'
sys.path.insert(0,str(W.parent))
if (W.parent/'aus.py').exists():import aus
import numpy as np
import pyproj,shapely
from shapely.ops import transform
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Rectangle,Patch
from matplotlib.lines import Line2D
from matplotlib import font_manager as fm
from rasterio.transform import from_origin,from_bounds
from rasterio.warp import reproject,Resampling
from matplotlib.colors import ListedColormap
for f in ('times.ttf','timesbd.ttf','timesi.ttf'):
 if (Path('C:/Windows/Fonts')/f).exists():fm.fontManager.addfont(str(Path('C:/Windows/Fonts')/f))
ink='#132e41';paper='#f2f1eb';edge='#929b98';ocean='white'
navy='#184660';rust='#c04c28';teal='#008874';gold='#e2b44c'
mpl.rcParams.update({'font.family':'Times New Roman','font.size':9,'text.color':ink,'pdf.fonttype':42,'legend.frameon':False,'svg.fonttype':'none','figure.facecolor':'white'})
P=pyproj.Transformer.from_crs(4326,3577,always_xy=True)
def proj(lon,lat):
 x,y=P.transform(lon,lat);return np.asarray(x)/1000,np.asarray(y)/1000
def point(ids):return proj(112+(ids%1260+.5)/30,-10-(ids//1260+.5)/30)
a=W.parent/'ag'
cl=np.load(a/'climate.npz');ids=cl['ids'];status=cl['transition'];grades=cl['grade']>0
geo=shapely.from_geojson((R/'work/land/grid30/aus_outline.geojson').read_text('utf8'))
outline=shapely.transform(geo,proj,interleaved=False) if hasattr(shapely,'transform') and tuple(map(int,shapely.__version__.split('.')[:2]))>=(2,1) else transform(proj,geo)
land=[p for p in outline.geoms if p.area>3]
land.sort(key=lambda p:-p.area)
wh=np.load(W.parent/'landvalue/yields/WheatMap.npz')
national=(-2110,2320,-4910,-925)
def base(h):
 global fig,H
 H=h;fig=plt.figure(figsize=(180/25.4,H/25.4),dpi=220)
def lab(x,y,t,fs=10,wt='normal',ha='left',style='normal'):
 return fig.text(x/180,1-y/H,t,ha=ha,va='center',fontsize=fs,weight=wt,style=style)
def mapax(x,y,w,h,extent=national,frame=False,local=False):
 ax=fig.add_axes((x/180,1-(y+h)/H,w/180,h/H))
 ax.set_aspect('equal');ax.set_xticks([]);ax.set_yticks([])
 ax.set_xlim(extent[:2]);ax.set_ylim(extent[2:])
 for b in ax.spines.values():
  b.set_visible(frame);b.set_linewidth(.45);b.set_edgecolor('#8d9d9f')
 limit=3 if local else 80
 for p in land:
  if p.area<limit:break
  if p.bounds[0]>extent[1] or p.bounds[2]<extent[0] or p.bounds[1]>extent[3] or p.bounds[3]<extent[2]:continue
  xx,yy=p.simplify(.4 if local else 1.6).exterior.xy
  ax.fill(xx,yy,color=paper,edgecolor=None,lw=0,zorder=0)
  ax.plot(xx,yy,lw=.32 if local else .26,color=edge,zorder=2)
 return ax
def legend(y,items,x=90,fs=8.8,gap=1.5):
 fig.legend(handles=[Patch(facecolor=c,label=t) for c,t in items],loc='center',bbox_to_anchor=(x/180,1-y/H),ncol=len(items),borderpad=0,handletextpad=.45,handlelength=1.32,columnspacing=gap,borderaxespad=0,fontsize=fs)
def scale(ax,km=1000,f=.055,g=.065,fs=8):
 a,b=ax.get_xlim();c,d=ax.get_ylim();x=a+(b-a)*f;y=c+(d-c)*g
 ax.plot([x,x+km],[y,y],lw=1.0,c=ink,zorder=9)
 for xx in [x,x+km]:ax.plot([xx,xx],[y,y+(d-c)*.019],c=ink,lw=.65,zorder=9)
 ax.text(x+km*.5,y+(d-c)*.029,f'{km:,} km',size=fs,va='bottom',ha='center',color=ink,zorder=9)
def done(k):
 (W/'qa').mkdir(exist_ok=True);target=R/'outputs/Land Value/Figures';target.mkdir(exist_ok=True,parents=True)
 fig.savefig(W/f'qa/map{k}.png',dpi=144,metadata={'Software':None})
 if '--quick' not in sys.argv:
  fig.savefig(target/f'Fig{k}.pdf',dpi=600,metadata={k:None for k in ['Creator','Producer','CreationDate','ModDate','Title','Author','Subject','Keywords']})
  fig.savefig(target/f'Fig{k}.png',dpi=600,metadata={'Software':None})
  fig.savefig(target/f'Fig{k}.svg',metadata={'Creator':None,'Date':None,'Title':'','Description':''})
 plt.close(fig)
 print('Fig',k,flush=True)
def raster(ax,z,pal,res):
 e=(*ax.get_xlim(),*ax.get_ylim())
 w=int(round((e[1]-e[0])/res));h=int(round((e[3]-e[2])/res))
 dst=np.zeros((h,w),'u1')
 reproject(z.reshape(1020,1260),dst,src_crs=4326,dst_crs=3577,src_transform=from_origin(112,-10,1/30,1/30),dst_transform=from_bounds(e[0]*1000,e[2]*1000,e[1]*1000,e[3]*1000,w,h),resampling=Resampling.nearest)
 ax.imshow(dst,cmap=ListedColormap(['#FFFFFF00',*pal]),vmin=-.5,vmax=len(pal)+.5,extent=e,origin='upper',interpolation='none',zorder=1)
def rmap(pos,v):
 z=np.zeros(1260*1020,dtype='u1');z[pos]=v;return z
def one():
 global paper
 orig=paper;paper='#f1e6cf';shade='#c7dfd5'
 backdrop=rmap(ids,np.ones(len(ids),'u1'))
 base(153)
 n=cl['eligible'].sum(0);colors=['#af9194','#5aa6a4','#117879','#243858']
 for j,name in enumerate(['1951–1975','1976–2000','2001–2025','Qualifying windows']):
  x=2+(j%2)*90;y=1+(j//2)*73
  lab(x,y+3,'abcd'[j],11,'bold');lab(x+42,y+3,name,9.7,'bold','center')
  ax=mapax(x+2,y+6,81,65)
  raster(ax,backdrop,[shade],1.2)
  if j<3:ax.scatter(*point(ids[grades[j]]),s=.68,color=navy,linewidth=0,rasterized=True,zorder=3)
  else:
   for l,h,col in zip([1,6,16,26],[5,15,25,51],colors):
    m=(n>=l)&(n<=h)
    ax.scatter(*point(ids[m]),s=.72,color=col,linewidth=0,rasterized=True,zorder=3)
  if j==0:scale(ax,1000,.045,.05)
 legend(149,[(paper,'Excluded'),(shade,'Screened'),(navy,'Candidate')],45,8.2,.87)
 legend(149,list(zip(colors,['1–5','6–15','16–25','26–51'])),135,8.6,1.0)
 done(1)
 paper=orig
def two():
 base(141)
 zones=[(-1920,-1020,-3610,-2980),(0,900,-4020,-3390),(1410,2310,-2670,-2040)]
 farm=np.load(a/'land/grid30.npz')['area'][:7].reshape(7,-1).sum(0)
 codes=np.where(farm>0,1,0);codes[ids]=np.where((status>0)&(farm[ids]>0),status+1,codes[ids])
 colors=['#d6dfd5',teal,rust,navy]
 ax=mapax(0,14,110,104);lab(2,12,'a',11,'bold')
 raster(ax,codes.astype('u1'),colors,1.65)
 for i in [2,1,3]:
  m=(status==i)&(farm[ids]>0)
  ax.scatter(*point(ids[m]),s=.74,color=colors[i],linewidth=0,rasterized=True,zorder=3)
 scale(ax,1000,.045,.046)
 for j,r in enumerate(zones):
  x1,x2,y1,y2=r
  label='bcd'[j]
  ax.add_patch(Rectangle((x1,y1),x2-x1,y2-y1,facecolor='none',edgecolor=ink,lw=.73,zorder=6))
  ax.text([x1-78,x1+34,x2-85][j],y2+55,label,fontsize=10,fontweight='bold',zorder=7,ha='left',bbox=dict(fc='white',ec='none',pad=.6))
  y=1+43.2*j;sub=mapax(116,y,62,40.5,r,True,True)
  lab(111,y+3,label,10.6,'bold')
  raster(sub,codes.astype('u1'),colors,.55)
  scale(sub,200,.055 if j!=2 else .68,.05 if j!=2 else .80,7.6)
 legend(136,[(rust,'Exit'),(teal,'Entry'),(navy,'Retained'),('#d6dfd5','Other farmland')],90,9.1)
 done(2)
def three():
 base(147)
 areas=[(-1870,-1040,-4030,-3090),(65,895,-4190,-3250)]
 colors=['#d1e4e3','#86c5ba','#268f8d','#efb353','#db6b34','#903530']
 for k,txt in enumerate(['Western Australia','Spencer Gulf region']):
  lab(60+80*k,4,txt,9.5,'bold','center')
 for j,f in enumerate(['ref','recent']):
  for k,b in enumerate(areas):
   x=18+k*80;y=8+j*62
   lab(x+13,y+3,'abcd'[2*j+k],11,'bold')
   if k==0:lab(3,y+31,['1976–2000','2001–2021'][j],9,'bold')
   ax=mapax(x+6,y,72,59,b,True,True)
   freq=np.digitize(wh[f],[.1,.2,.3,.4,.5])+1
   v=np.where(wh['weight']>0,freq,0)
   raster(ax,rmap(wh['ids'],v),colors,.46)
   if j==1:scale(ax,200,.065,.045,7.6)
 legend(139,list(zip(colors,['<10%','10–<20%','20–<30%','30–<40%','40–<50%','≥50%'])),90,8.9,1.4)
 done(3)
one();two();three()