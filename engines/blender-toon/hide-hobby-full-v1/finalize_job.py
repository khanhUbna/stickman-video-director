from pathlib import Path
import subprocess,os,json,time
P=Path(__file__).resolve().parent;R=P.parents[2];log=Path('/workspace/scratch/hobby-full-render.log');status=P/'reports/finalize-status.json'
def state(s):status.write_text(json.dumps({'phase':s,'utc_epoch':time.time()}));print(s,flush=True)
state('awaiting_main_render')
while 'render_seconds' not in log.read_text():
 if 'Traceback' in log.read_text():raise RuntimeError('Main render failed')
 time.sleep(2)
state('repairing_opening_bus_kitchen_and_ending')
with open('/workspace/scratch/hobby-full-repair.log','w') as f:subprocess.run(['python3',str(P/'render_workers.py')],env=dict(os.environ,HOBBY_REPAIR='1'),stdout=f,stderr=subprocess.STDOUT,check=True)
state('encoding_and_verifying_both_versions')
with open('/workspace/scratch/hobby-full-finish.log','w') as f:subprocess.run(['python3',str(P/'finish.py')],stdout=f,stderr=subprocess.STDOUT,check=True)
state('complete')
