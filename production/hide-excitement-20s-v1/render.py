"""Render the approved-scope 20-second local animation; no network calls."""
from pathlib import Path
import json, subprocess, time
import numpy as np
import film

P=Path(__file__).resolve().parent
OUT=P/'output'; OUT.mkdir(exist_ok=True)
def main():
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-vcodec','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','pipe:0','-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(OUT/'silent.mp4')]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    records=[]; maxbone=0.; maxcontact=0.; maxfoot=0.; previous=None; maxstep=0.; started=time.time()
    try:
        for f in range(600):
            t=f/30; im,actors,event=film.frame(t)
            for a in actors:
                maxbone=max(maxbone,a['bone_error'])
                maxcontact=max([maxcontact]+list(a['contacts'].values()))
                for side,x in [('left',555),('right',608)]:
                    maxfoot=max(maxfoot,float(np.linalg.norm(np.array(a['legs'][side]['joints'][-1])-[x,590])))
                if previous and previous[0]==event['shot']:
                    for side in ['left','right']:
                        maxstep=max(maxstep,float(np.max(np.linalg.norm(np.array(a['arms'][side])-np.array(previous[1]['arms'][side]),axis=1))))
                previous=(event['shot'],a)
            if not actors: previous=None
            assert all(np.isfinite(np.array(a['hip'])).all() for a in actors)
            proc.stdin.write(im.tobytes())
            records.append({'frame':f,'time':round(t,5),'event':event,'actors':actors})
            if f%150==0: print(f'{f}/600 frames; {time.time()-started:.1f}s',flush=True)
    finally:
        proc.stdin.close()
    assert proc.wait()==0
    assert maxfoot<1e-8 and maxbone<1e-8 and maxcontact<1e-6
    shots=[]
    for r in records:
        if not shots or shots[-1]['shot']!=r['event']['shot']:shots.append({'time':r['time'],'shot':r['event']['shot']})
    report={'frames':600,'fps':30,'duration_seconds':20,'dimensions':[1280,720],'max_bone_error_px':maxbone,'max_prop_contact_error_px':maxcontact,'max_planted_foot_drift_px':maxfoot,'max_same_shot_arm_joint_step_px':maxstep,'shots':shots,'draft_ever_sent':any(r['event'].get('draft_sent') for r in records),'human_playback_approval':'pending creator preview','limitations':['Local rig geometric assertions do not constitute a universal animation acceptance suite.','720p painted source; deliberate detail camera crops are resampled.','No claims of clinical causation; scene is illustrative fiction.']}
    (P/'checks/motion.json').write_text(json.dumps(report,indent=2))
    (P/'checks/frame-events.json').write_text(json.dumps(records))
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
