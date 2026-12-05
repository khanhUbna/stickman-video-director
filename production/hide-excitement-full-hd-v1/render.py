"""Local native-1080 render. Every encoded frame passes the physical rig checks."""
from pathlib import Path
import concurrent.futures,json,math,subprocess,time
import numpy as np
P=Path(__file__).resolve().parent
def worker(spec):
    import film
    i,start,end=spec;out=P/'output';out.mkdir(exist_ok=True)
    proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','pipe:0','-an','-c:v','libx264','-preset','fast','-crf','18','-threads','2','-pix_fmt','yuv420p',str(out/f'part-{i}.mp4')],stdin=subprocess.PIPE)
    report={'worker':i,'frames':0,'max_bone_error':0.,'max_prop_grip_error':0.,'max_stance_drift_world_px':0.,'max_same_shot_joint_step_px':0.,'actions':{},'phone_send_seen':False,'last_time':0};previous={};lastshot=None;lastarms={};started=time.time()
    try:
        for f in range(start,end):
            im,rows,event=film.frame(f/30)
            assert im.size==(1920,1080)
            shot=event['shot'];report['actions'][event['action']]=report['actions'].get(event['action'],0)+1
            report['phone_send_seen']|=bool(event.get('sent'))
            if shot!=lastshot:previous={};lastarms={}
            current={};arms={}
            for a in rows:
                assert np.isfinite(a['hip']).all()
                report['max_bone_error']=max(report['max_bone_error'],a['bone_error'])
                report['max_prop_grip_error']=max([report['max_prop_grip_error']]+list(a['contacts'].values()))
                for side,leg in a['legs'].items():
                    key=(a['who'],side);wp=np.array(a['world_feet'][side]);planted=leg['planted'];current[key]=(wp,planted)
                    if key in previous and planted and previous[key][1]:report['max_stance_drift_world_px']=max(report['max_stance_drift_world_px'],float(np.linalg.norm(wp-previous[key][0])))
                for side,joints in a['arms'].items():
                    key=(a['who'],side);arms[key]=np.array(joints)
                    if key in lastarms:report['max_same_shot_joint_step_px']=max(report['max_same_shot_joint_step_px'],float(np.max(np.linalg.norm(arms[key]-lastarms[key],axis=1))))
            previous=current;lastarms=arms;lastshot=shot
            proc.stdin.write(im.tobytes());report['frames']+=1;report['last_time']=f/30
            if (f-start)%300==0:
                (out/f'progress-{i}.json').write_text(json.dumps({'frame':f,'done':f-start,'total':end-start,'seconds':round(time.time()-started,1)}))
    except Exception:
        proc.stdin.close();proc.wait();raise
    proc.stdin.close();assert proc.wait()==0
    assert report['max_bone_error']<1e-8 and report['max_prop_grip_error']<1e-6
    assert report['max_stance_drift_world_px']<1e-6,report
    (P/f'checks/render-worker-{i}.json').write_text(json.dumps(report,indent=2));return report
def main():
    t=json.loads((P/'timeline.json').read_text());n=round(t['duration']*30);workers=3
    splits=[(i,n*i//workers,n*(i+1)//workers) for i in range(workers)]
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:reports=list(pool.map(worker,splits))
    lst=P/'output/concat.txt';lst.write_text(''.join(f"file 'part-{i}.mp4'\n" for i in range(workers)))
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(lst),'-c','copy','-movflags','+faststart',str(P/'output/silent.mp4')],check=True)
    r={'frames':sum(x['frames'] for x in reports),'fps':30,'duration':t['duration'],'dimensions':[1920,1080],'worker_reports':reports,'speech_speed_change':False,'resolution_note':'Native 1920x1080 composition/actor/props, generated background plates1672x941 kept1:1 with new output-sized architectural surround; no upscale of the720p preview.','not_claimed':'Not strict installed B6 V44/35-check equivalence or human continuous-playback approval.'}
    assert r['frames']==n
    (P/'checks/render.json').write_text(json.dumps(r,indent=2));print(json.dumps({'frames':n,'duration':t['duration'],'complete':True}),flush=True)
if __name__=='__main__':main()
