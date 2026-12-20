from extent import *
m=dict(np.load(W/'stages.npz'))
s=m['standard']
assert np.array_equal(s[:,3],G)
names=['cool','joint','joint_hot','candidate','candidate_d05','candidate_d15','caps','wet','joint_compound']
rows=[]
for i,b in enumerate(s):
 for lo,hi,name in bins:
  ok=(d>=lo)&(d<hi)
  vals={k:val(a[ok&z]) for k,z in zip(names,b)}
  rows.append(dict(period=period[i],distance_km=name,screened=val(a[ok]),**vals))
  if i==2:print(name,*[round(x,1) for x in [val(a[ok]),*vals.values()]])
save('ScreenStages',rows)
sc=[]
for bw in (0,25,50,100):
 ok=m['support'+str(bw)]>=500 if bw else np.ones_like(d,bool)
 sets=[('standard',G)]
 if bw:sets.append(('same_band',m['w'+str(bw)][:,3]))
 for typ,g in sets:
  for i,b in enumerate(g):
   mark=ok&b;old=ok&G[i]
   r0=dict(width_km=bw,comparator=typ,period=period[i],screened_km2=val(a[ok]),supported_pct=100*val(a[ok])/val(a),candidates_km2=val(a[mark]),coast_km2=val(a[mark&(d<100)]),coast_pct=val(a[mark&(d<100)])/val(a[mark])*100,inland250_km2=val(a[mark&(d>=250)]),inland500_km2=val(a[mark&(d>=500)]),overlap_km2=val(a[mark&old]),pct_original_retained=100*val(a[mark&old])/val(a[old]),jaccard=val(a[mark&old])/val(a[mark|old]))
   sc.append(r0)
   if i==2:print(bw,typ,*[round(x,3) for x in list(r0.values())[3:]])
save('MatchedComparison',sc)

