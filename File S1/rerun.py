from pathlib import Path
import sys,subprocess,os
root=Path(__file__).resolve().parent
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',MPLCONFIGDIR=str(root/'work/mpl'))
def run(f,*args):
 print(f,flush=True)
 subprocess.run([sys.executable,'-B','-X','utf8',str(root/f),*args],cwd=root,check=True,env=env)

(root/'outputs/Ag3/Analysis').mkdir(exist_ok=True,parents=True)
import shutil
def coast():
 for nm in ['distance','extent','diagnostics','layers']:
  run('work/ag3/'+nm+'.py')
 sparse=root/'work/ag3/sparse'
 for name in ('tables','verify'):
  subprocess.run([sys.executable,'-B','-X','utf8',name+'.py'],cwd=sparse,check=True,env=env)
 for p in sparse.glob('*.csv'):shutil.copyfile(p,root/'outputs/Ag3/Analysis'/('Sparse'+p.name))
coast()
for f in ['exposure','yields/yields','results_tables']:
 run('work/landvalue/'+f+'.py')
run('work/landvalue/chart/extract.py',str(root))
if '--figures' in sys.argv:
 run('work/ag3/carto.py')
 run('work/landvalue/chart/Fig4.py','--out',str(root/'outputs/Land Value/Figures'))
for k in range(1,7):assert (root/'outputs/Land Value/Analysis/Manuscript tables'/('Table'+str(k)+'.csv')).exists()
print('All checks passed.')