"""Original restrained music and causal Foley under native-speed Algieba speech."""
from pathlib import Path
import json
import numpy as np
import soundfile as sf
P=Path(__file__).resolve().parent
def main():
    sr=24000;t=json.loads((P/'timeline.json').read_text());dur=t['duration'];n=round(dur*sr)
    voice,rate=sf.read(P/'assets/narration.flac');assert rate==sr
    speech=np.zeros(n);speech[:len(voice)]=voice
    # Match active speech level between independently recorded chapters.
    a=json.loads((P/'checks/alignment.json').read_text());stats=[]
    for ch in a['chapters']:
        i=round(ch['start']*sr);j=min(n,round((ch['start']+ch['native_duration'])*sr));v=speech[i:j]
        active=v[np.abs(v)>.012];rms=float(np.sqrt(np.mean(active**2)));gain=min(2.4,max(.45,.12/max(rms,.0001)))
        speech[i:j]*=gain;stats.append({'chapter':ch['chapter'],'active_rms_before':rms,'level_gain':gain})
    bed=np.zeros(n);fx=np.zeros(n);rng=np.random.default_rng(24)
    def note(start,hz,length=4.,level=.007):
        size=min(round(length*sr),n-round(start*sr));x=np.arange(size)/sr
        env=(1-np.exp(-x*24))*np.exp(-x*.85)*(np.minimum(1,(length-x)*2))
        wave=(np.sin(2*np.pi*hz*x)+.22*np.sin(2*np.pi*hz*2*x)+.065*np.sin(2*np.pi*hz*3*x))*env*level
        i=round(start*sr);bed[i:i+size]+=wave
    # Original sparse phrases. New chord voicings follow the story sections.
    chords=[[261.63,329.63,392.],[220.,293.66,349.23],[196.,246.94,293.66],[261.63,329.63,440.]]
    for k,start in enumerate(np.arange(0,dur-2,7.4)):
        chord=chords[(k//2)%4]
        if start>180:chord=[261.63,329.63,392.]
        for j,hz in enumerate(chord):note(float(start+j*.42),hz,5.2,.0065)
        if k%3==1:note(float(start+3.1),chord[1]*2,3.0,.004)
    def tap(start,kind='click',level=.035):
        length=.055 if kind=='click' else .3;i=round(start*sr);size=min(round(length*sr),n-i)
        if size<1:return
        x=np.arange(size)/sr
        if kind=='paper':w=np.convolve(rng.normal(size=size),np.ones(9)/9,'same')*np.sin(np.pi*x/length)**2*.018
        elif kind=='wood':w=np.sin(2*np.pi*176*x)*np.exp(-x*32)*level
        else:w=(np.sin(2*np.pi*870*x)*.65+rng.normal(size=size)*.35)*np.exp(-x*95)*level
        fx[i:i+size]+=w
    events=[]
    for s in t['shots']:
        x=s['start'];act=s['action'];length=s['end']-x
        if act=='phone_delete':
            for at in np.arange(.3,1.65,.18):tap(x+float(at));events.append({'time':x+float(at),'sound':'typing'})
            tap(x+3.23,level=.04)
        elif act in ['hide_book','drawer_close','reopen_drawer']:
            tap(x+length*.4,'paper');tap(x+length*.78,'wood',.047);events.append({'time':x+length*.78,'sound':'drawer/book contact'})
        elif act in ['draw_tree','draw_bird','draw_free','erase']:
            for at in [.4,.9,1.4]:
                if at<length:tap(x+at,'paper')
        elif act=='phone_down':tap(x+min(1.2,length*.7),'wood',.055)
        elif act=='phone_send':tap(x+min(3.05,length*.8),level=.025)
        elif act=='timer':tap(x+min(1.,length*.7),level=.025)
    fade=np.minimum(1,np.arange(n)/sr/1.2)*np.minimum(1,(n-np.arange(n))/sr/2.5);bed*=fade
    raw=speech+bed+fx;peak=float(max(abs(raw)))
    if peak>.94:raw*=.94/peak
    sf.write(P/'assets/mix-raw.wav',raw,sr,subtype='PCM_24')
    report={'duration':dur,'native_speech_rate_preserved':True,'level_changes_only':stats,'new_tts_calls':7,'reused_opening':True,'estimated_new_voice_usd':.048541,'music':'Original locally synthesized sparse instrumental, no external recordings or paid generation.','foley':'Original deterministic local synthesis, keyed to actual shots/actions.','events':events,'raw_peak':peak,'paid_music_or_effects_calls':0}
    (P/'checks/audio-mix.json').write_text(json.dumps(report,indent=2));print('Mixed',dur,'seconds')
if __name__=='__main__':main()
