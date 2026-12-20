from pathlib import Path
import csv
w=Path(__file__).resolve().parent
root=w/'base' if (w/'base').is_dir() else w.parents[1]
a=root/'outputs/Land Value'
def fmt(x,f=2):
 return f'{float(x):,.{f}f}'.replace('-','−')
def read(n):
 with (a/'Results'/(n+'.csv')).open(encoding='utf-8-sig') as fin:return list(csv.DictReader(fin))
def build():
 out={}
 records=list(csv.DictReader((root/'outputs/Ag3/Analysis/ScreenStages.csv').open(encoding='utf-8-sig')))
 stages={(x['distance_km'],x['period']):x for x in records}
 tab=[['Distance\n(km)','Screened','1951–1975\nFinal','1976–2000\nFinal','2001–2025\nCool','2001–2025\nBoth','2001–2025\nFinal']]
 for key,lab in zip(['0-25','25-50','50-100','100-250','250-500','500+','All'],['0–<25','25–<50','50–<100','100–<250','250–<500','≥500','All']):
  aa,bb,cc=[stages[key,p] for p in ('1951-1975','1976-2000','2001-2025')]
  tab.append([lab]+[fmt(n,0) for n in [cc['screened'],aa['candidate'],bb['candidate'],cc['cool'],cc['joint'],cc['candidate']]])

 out[1]=('Natural vegetation by distance to the coast and stage of the climate screen (km²).',[18,21,20,20,20,20,18],tab,1,'Screened denotes eligible natural vegetation. Cool and Both refer to the temperature test and the joint temperature and moisture tests. Final adds limits on local heat and compound hot and dry years. Area totals use unrounded values.')
 groups=['All','Earlier','Recent','Exit','Entry']
 f={i['group']:i for i in read('fixed_footprint')}
 tab=[['Measure']+groups]
 for term,key,d,q in [('Farm area (km²)','farm_km2',0,1),('Farm share (%)','farm_pct',2,1),('Crop land share (%)','crop_land_pct',2,1),('Crops (AUD m)','crop_AUD',2,1e6),('Livestock (AUD m)','livestock_AUD',2,1e6),('Gross output (AUD m)','gross_AUD',2,1e6),('Output share (%)','output_pct',2,1),('Crop rate (AUD/ha)','crop_rate',0,1),('Grazing rate (AUD/ha)','grazing_rate',0,1),('At common rates¹','common_rates_per_ha',0,1),('Output per ha (AUD)','gross_per_farm_ha',0,1),('Concentration ratio','relative_output_density',2,1),('Asset share (%)','asset_pct',2,1),('Livestock mix (%)','livestock_pct',2,1)]:
  tab.append([term]+[fmt(float(f[g][key])/q,d) for g in groups])
 out[2]=('Farmland and reference agricultural production under two climate classifications.',[39,23,20,19,19,18],tab,1,'All covers screened farmland. Earlier and Recent refer to 1976–2000 and 2001–2025. Exit and Entry qualify only in the earlier or recent period, respectively. Production is valued in millions of 2020–2021 Australian dollars (AUD m). Livestock mix is the percentage of each column’s gross output attributed to livestock. Asset shares use separate farmland valuation weights. ¹ Gross output per farm hectare (AUD) with the area mix in each column and the two sector rates in All. Crop land includes horticulture.')
 tab=[['Selection','Farm share (%)','Output share (%)','Ratio']]
 for i in read('sensitivity'):
  if i['group']=='Recent':tab.append([i['selection']]+[fmt(i[j]) for j in ['farm_share_pct','output_share_pct','relative_density']])
 for i in read('map_checks'):
  k=i['test']
  if k=='Recent_overlap' or k.startswith('Recent_same_band_'):
   tab.append(['Vegetation overlap' if k.endswith('overlap') else 'Same coastal band, '+k.split('_')[-1]+' km']+[fmt(i[j]) for j in ['area_share_pct','value_share_pct','concentration']])
 out[3]=('Concentration of production in recent candidate cells under alternative spatial restrictions.',[61,29,31,16],tab,1,'Shares use the farmland and output eligible for each comparison. Regions are ranked by their contribution to recent candidate output. The overlap test keeps only agricultural pixels centred on mapped natural vegetation. Coastal bands limit climate comparisons to neighbours in the same distance band. Ratios use unrounded shares.')
 ex={(i['account'],i['limit_km'],i['no_urban']):i for i in read('exposure_summary')}
 tab=[['Comparison','Coverage\n(%)','Earlier\n(%)','Other\n(%)','Gap\n(pp)','95% interval\n(pp)']]
 for lab,k,lim,urban in [('SA2','gross_SA2','unlimited',0),('SA2 and sector','gross_SA2_sector','unlimited',0),('SA2 and use','gross_SA2_use','unlimited',0),('Within 50 km','gross_SA2_use','50',0),('Within 25 km','gross_SA2_use','25',0),('Exclude urban cells','gross_SA2_use','unlimited',1),('Vegetation overlap','gross_SA2_use_overlap','unlimited',0),('SA2, asset weights','asset_SA2','unlimited',0)]:
  i=ex[k,lim,str(urban)]
  tab.append([lab]+[fmt(i[j]) for j in ('original_covered_pct','candidate_pct','other_pct','gap_pp')]+[fmt(i['lo3'])+' to '+fmt(i['hi3'])])
 out[4]=('Mean annual exposure to compound heat and drought during 2001–2025.',[37,21,16,15,15,33],tab,1,'Coverage is the percentage of the original 1976–2000 candidate weight retained. Earlier and Other are exposure rates on candidate and comparison land. Each of the four restrictions below SA2 and use applies separately to that comparison. Weights are reference output except in the final row. Gaps in percentage points (pp) subtract Other from Earlier before rounding. Intervals use 10,000 three-year block resamples.')
 tab=[['Model or exposure','Slope (t/ha)','95% interval (t/ha)','Within R²']]
 label={'Primary':'Joint exposure','State trends':'State trends','Area WLS':'Area weights','MayOct':'May–October','AprSep':'April–September','Quartiles':'25th and 75th percentiles','15 and 85':'15th and 85th percentiles','D':'Dry alone','H':'Hot alone','D+H':'Dry, controlling for heat','X+D':'Joint, controlling for dryness','X+D+H':'Joint, both controls'}
 with (root/'work/landvalue/yields/YieldModels.csv').open(encoding='utf-8-sig') as fin:
  models={i['spec']:i for i in csv.DictReader(fin)}
 for k,lab in label.items():
  i=models[k]
  tab.append([lab,fmt(i['slope10'],3),fmt(i['slope10_lo'],3)+' to '+fmt(i['slope10_hi'],3),fmt(i['within_R2'],5)])
 out[5]=('Wheat yield and growing-season exposure across five states, 2001–2021.',[52,23,40,22],tab,1,'Slopes are tonnes per hectare for a ten percentage point increase in the indicated exposure. Each model includes state and year effects. The final model controls separately for dry and hot shares. Intervals use standard errors clustered by year. Within R² measures fit after removing fixed effects.')
 tab=[['Period','Pathway','Median (%)','Range (%)','Median (AUD bn)']]
 for i in read('scenarios'):
  k,period=i['scenario'].split('_')
  tab.append([period.replace('-','–'),'SSP'+k[3]+'-'+k[4]+'.'+k[5],fmt(i['median_pct']),fmt(i['min_pct'])+'–'+fmt(i['max_pct']),fmt(float(i['median_AUD'])/1e9)])
 out[6]=('Annual exposure of reference gross production to hot and dry seasons under five climate models.',[27,24,23,30,33],tab,1,'For each model, we averaged the share of reference output in event cells over the perturbed sequence. The table reports the median and full range across models. The last column values the median share in billions of 2020–2021 Australian dollars at fixed production weights.')
 dest=a/'Analysis/Manuscript tables';dest.mkdir(parents=True,exist_ok=True)
 notes=[]
 for k,(title,widths,rows,nleft,note) in out.items():
  notes.append('## Table '+str(k)+'. '+title+'\n\n'+note)
  with (dest/f'Table{k}.csv').open('w',encoding='utf-8-sig',newline='') as fp:
   wr=csv.writer(fp)
   for row in rows:
    assert len(row)==len(widths)
    wr.writerow([v.replace('\n',' ') for v in row])
 (dest/'Table notes.md').write_text('\n\n'.join(notes)+'\n','utf8')
 return out
if __name__=='__main__':build()