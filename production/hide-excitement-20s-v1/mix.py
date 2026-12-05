"""Original quiet effects and native Algieba narration; no paid generation."""
from pathlib import Path
import json
import numpy as np
import soundfile as sf
P=Path(__file__).resolve().parent
def main():
    voice,sr=sf.read(P/'assets/narration.flac'); assert sr==24000
    if voice.ndim>1:voice=voice.mean(axis=1)
    voice=voice/(max(abs(voice))+.00001)*.73
    mix=np.zeros(20*sr); mix[:len(voice)]+=voice
    rng=np.random.default_rng(12)
    def tap(t,length=.045,level=.025,f=950):
        n=int(length*sr);x=np.arange(n)/sr
        s=(np.sin(2*np.pi*f*x)*.6+rng.normal(size=n)*.4)*np.exp(-x*95)*level
        i=int(t*sr);mix[i:i+n]+=s
    for t in [.35,.52,.69,.86,1.03,1.2,1.37]:tap(t)
    tap(3.1,.08,.038,370)
    # Soft paper movement: low level, deterministic, locally synthesized.
    for t in [10.05,10.65]:
        n=int(.38*sr);x=np.arange(n)/sr
        noise=rng.normal(size=n);noise=np.convolve(noise,np.ones(7)/7,'same')
        i=int(t*sr);mix[i:i+n]+=noise*np.sin(np.pi*x/.38)**2*.012
    sf.write(P/'assets/mix-raw.wav',mix,sr,subtype='PCM_24')
    (P/'checks/audio-mix.json').write_text(json.dumps({'native_speech_speed_preserved':True,'narration_source':'assets/narration.flac','tts_calls':1,'music':'none','effects':'original deterministic local synthesis','raw_peak':float(max(abs(mix))),'duration':20,'sample_rate':sr},indent=2))
if __name__=='__main__':main()
