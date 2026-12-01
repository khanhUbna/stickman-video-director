from pathlib import Path
import subprocess,os,json,time
P=Path(__file__).resolve().parent;children=[];start=time.time()
for i in range(3):
 log=open(P/f'reports/worker-{i}.log','w');env=dict(os.environ,LIBGL_ALWAYS_SOFTWARE='1',LP_NUM_THREADS='1',HOBBY_WORKER=str(i),HOBBY_WORKERS='3',MESA_SHADER_CACHE_DIR=str(P/'reports/mesa-cache'))
 children.append(subprocess.Popen(['blender','--background','--threads','1','--python',str(P/'scene.py')],stdout=log,stderr=subprocess.STDOUT,env=env))
while any(p.poll() is None for p in children):
 time.sleep(5)
 if any(p.poll() not in [None,0] for p in children):
  for p in children:
   if p.poll() is None:p.terminate()
  raise RuntimeError('Worker failed; inspect logs')
print(json.dumps({'render_seconds':time.time()-start,'frames':len(list((P/'frames').glob('*.jpg'))),'workers':[p.returncode for p in children]}),flush=True)
