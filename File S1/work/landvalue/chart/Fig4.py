"""Four-panel results figure. Run with Fig4.csv beside this file.
The output folder defaults to this script's folder. Use --out to change it.
"""
from pathlib import Path
import argparse,csv,os
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt, font_manager as fm
from matplotlib.patches import Patch
from PIL import Image
p=argparse.ArgumentParser()
base=Path(__file__).resolve().parent
p.add_argument('--audit-dir',type=Path,help='Optional directory for local layout diagnostics')
p.add_argument('--out',type=Path,default=base)
a=p.parse_args()
out=a.out
out.mkdir(exist_ok=True,parents=True)
with (base/'Fig4.csv').open(encoding='utf-8-sig') as f:
    rows=list(csv.DictReader(f))
for name in ['times.ttf','timesbd.ttf']:
    path=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/name
    if path.exists():
        fm.fontManager.addfont(str(path))
fm.findfont('Times New Roman',fallback_to_default=False)
ink='#132E41'
navy='#184660'
blue='#89BFC8'
rust='#C04C28'
teal='#008874'
mpl.rcParams.update({
    'font.family':'Times New Roman','font.size':8.5,'font.weight':'normal',
    'text.color':ink,'axes.edgecolor':ink,'axes.labelcolor':ink,
    'xtick.color':ink,'ytick.color':ink,'axes.labelsize':9,'axes.labelpad':3.0,
    'legend.fontsize':8.5,'xtick.labelsize':8.3,'ytick.labelsize':8.3,
    'axes.linewidth':.6,'axes.spines.top':False,'axes.spines.right':False,
    'axes.axisbelow':True,'axes.unicode_minus':True,'axes.formatter.use_mathtext':False,
    'legend.frameon':False,'svg.fonttype':'none','pdf.fonttype':42,'svg.hashsalt':'landfig04',
    'figure.facecolor':'white','savefig.facecolor':'white','savefig.transparent':False,
    'xtick.major.pad':3.1,'ytick.major.pad':3.1,'xtick.major.size':2.6,
    'ytick.major.size':2.6,'xtick.major.width':.55,'ytick.major.width':.55,
})
width,height=137,118
fig,axes=plt.subplots(2,2,figsize=(width/25.4,height/25.4),dpi=600)
fig.subplots_adjust(left=14.5/width,right=1-2.5/width,top=1-8/height,bottom=10/height,
    wspace=20/50,hspace=21/39.5)
aa,bb,cc,dd=axes.ravel()
header=1.115
def settings(ax,k,ylabel,ticks,lim):
    ax.set_ylim(*lim)
    ax.set_yticks(ticks)
    ax.set_ylabel(ylabel)
    ax.yaxis.set_label_coords(-.185,.5)
    ax.text(-.21,header,k,weight='bold',size=10.5,transform=ax.transAxes,
            ha='center',va='center')
    for val in ticks:
        if k=='b' and val==1:
            # Leave the second farmland label clear of the 1% rule.
            ax.hlines([val,val],[-.52,.98],[.69,1.52],color='#D7E2E4',lw=.42,zorder=0)
        elif val!=0:
            ax.axhline(val,color='#D7E2E4',lw=.42,zorder=0)
def legend(ax,items):
    ax.legend(handles=items,loc='center',bbox_to_anchor=(.5,header),ncol=len(items),
              handlelength=1.28,handletextpad=.48,columnspacing=1.7,
              borderaxespad=0,borderpad=0,fancybox=False)
def collect(k,group=None):
    return [v for v in rows if v['panel']==k and (group is None or v['group']==group)]
def vals(k,g):
    return np.asarray([float(v['value']) for v in collect(k,g)])
# Candidate area in each 25-year window. The two segments exhaust the national area.
years=np.asarray([int(v['last_year']) for v in collect('a','North')])
assert np.array_equal(years,np.arange(1975,2026))
north=vals('a','North')
south=vals('a','South')
settings(aa,'a','Candidate area (10³ km²)',[0,25,50,75,100],(0,110))
aa.bar(years,north,width=.86,color=blue,linewidth=0,zorder=2)
aa.bar(years,south,bottom=north,width=.86,color=navy,linewidth=0,zorder=2)
aa.set_xlim(1973.8,2026.2)
aa.set_xticks([1975,1985,1995,2005,2015,2025])
aa.set_xlabel('Final year of 25-year window')
legend(aa,[Patch(fc=blue,label='North'),Patch(fc=navy,label='South')])
# The agricultural base remains fixed. Years refer to climate windows only.
windows=['1976–2000','2001–2025']
xx=np.arange(2)
def windows_axis(ax):
    ax.set_xticks(xx,windows)
    ax.tick_params(axis='x',length=0,pad=5.7)
    ax.set_xlim(-.52,1.52)
def period_values(panel,key):
    assert [r['comparison'] for r in collect(panel,key)]==windows
    return vals(panel,key)

settings(bb,'b','Share of screened total (%)',np.arange(0,6),(0,5.78))
windows_axis(bb)
for off,key,col in [(-.168,'Farmland',rust),(.168,'Gross value',teal)]:
    amounts=period_values('b',key)
    assert amounts.max()<bb.get_ylim()[1]-.5
    bb.bar(xx+off,amounts,width=.295,color=col,linewidth=0,zorder=2)
    for pos,val in zip(xx+off,amounts):
        bb.annotate(f'{val:.2f}',(pos,val),xytext=(0,3.1),textcoords='offset points',
                    ha='center',va='bottom',fontsize=8.5)
legend(bb,[Patch(fc=rust,label='Farmland'),Patch(fc=teal,label='Gross value')])

# Crop and livestock components are mutually exclusive amounts.
settings(cc,'c','Gross value (AUD billion)',np.arange(0,3.1,.5),(0,3.1))
windows_axis(cc)
crop_color='#006B5D'
herd_color='#ADDACC'
crop=period_values('c','Crops')
herd=period_values('c','Livestock')
assert (crop+herd).max()<cc.get_ylim()[1]
for base_values,amounts,col in [(np.zeros(2),crop,crop_color),(crop,herd,herd_color)]:
    cc.bar(xx,amounts,bottom=base_values,width=.59,color=col,linewidth=0,zorder=2)
for pos,first,second in zip(xx,crop,herd):
    cc.annotate(f'{first+second:.2f}',(pos,first+second),xytext=(0,3.0),
                textcoords='offset points',ha='center',va='bottom',fontsize=8.5)
legend(cc,[Patch(fc=crop_color,label='Crops'),Patch(fc=herd_color,label='Livestock')])

# The reported difference and resampling limits are calculated from paired annual shares.
diff=collect('d')
assert [r['comparison'] for r in diff]==['SA2 only','SA2 + use','≤50 km','≤25 km','No urban cells']
assert all(int(r['block_years'])==3 and int(r['draws'])==10000 for r in diff)
yy=np.arange(5)[::-1]
mid,lo,hi=[np.array([float(r[q]) for r in diff]) for q in ('value','lower_95','upper_95')]
dd.set_ylim(-.55,4.55)
dd.set_xlim(-.79,1.57)
assert min(lo)>dd.get_xlim()[0] and max(hi)<dd.get_xlim()[1]
dd.spines['left'].set_visible(False)
dd.set_xticks([-.5,0,.5,1.,1.5],['−0.5','0','0.5','1.0','1.5'])
dd.set_xlabel('Exposure difference (pp)')
dd.set_yticks(yy,[r['comparison'] for r in diff])
dd.tick_params(axis='y',length=0,pad=2.8)
dd.text(-.21,header,'d',weight='bold',size=10.5,transform=dd.transAxes,
        ha='center',va='center')
for k in yy:
    dd.axhline(k,color='#D7E2E4',lw=.42,zorder=0)
dd.axvline(0,color='#486274',lw=.82,ls=(0,(3,2)),zorder=1)
err=dd.errorbar(mid,yy,xerr=np.vstack([mid-lo,hi-mid]),color=teal,
    marker='o',markersize=5.5,markerfacecolor=teal,markeredgecolor='white',
    markeredgewidth=.6,ecolor=teal,elinewidth=1.22,linestyle='none',capsize=3.5,
    capthick=1.1,zorder=3,label='Estimate and 95% interval')
for cap in err[1]:
    cap.set_markeredgecolor(teal)
    cap.set_markeredgewidth(1.1)
legend(dd,[err])
fig.canvas.draw()
for top,bot in ((aa,cc),(bb,dd)):
    assert np.allclose(top.get_position().intervalx,bot.get_position().intervalx)
for left,right in ((aa,bb),(cc,dd)):
    assert np.allclose(left.get_position().intervaly,right.get_position().intervaly)
if a.audit_dir is not None:
    from audit_panel_alignment import require_matplotlib_panel_alignment
    path=a.audit_dir
    path.mkdir(parents=True,exist_ok=True)
    require_matplotlib_panel_alignment(fig,json_out=str(path/'Fig4.alignment.json'),
        overlay_svg=str(path/'Fig4.alignment.svg'),tolerance_pt=1.5,
        gutter_tolerance_pt=1.5,strict=True)
meta={key:None for key in ['Creator','Producer','CreationDate','ModDate','Author','Keywords','Subject','Title']}
fig.savefig(out/'Fig4.pdf',metadata=meta)
fig.savefig(out/'Fig4.png',dpi=600,metadata={'Software':None})
with Image.open(out/'Fig4.png') as img:
    assert img.convert('RGBA').getchannel('A').getextrema()==(255,255)
    rgb=img.convert('RGB')
rgb.info.clear()
rgb.save(out/'Fig4.png',dpi=(600,600))
plt.close(fig)

