"""Original locally synthesized demo Foley; no samples, TTS or paid services."""
from pathlib import Path
import numpy as np,wave
P=Path(__file__).resolve().parent;rate=48000;a=np.zeros(rate*20);rng=np.random.default_rng(61)
for t in [1,1.6,2.2,2.8,3.4,4,4.6,5.5,6.1]:
 n=5000;x=np.arange(n)/rate;v=.035*rng.normal(size=n)*np.exp(-x*40)+.04*np.sin(2*np.pi*95*x)*np.exp(-x*32);i=int(t*rate);a[i:i+n]+=v
for t in [7.2,10.7,11.2]:
 n=16000;x=np.arange(n)/rate;v=.012*rng.normal(size=n)*np.sin(np.pi*x/(n/rate))**2;i=int(t*rate);a[i:i+n]+=v
for t,hz in [(14.1,440),(14.35,554),(16.3,659)]:
 n=18000;x=np.arange(n)/rate;v=.018*np.sin(2*np.pi*hz*x)*np.exp(-x*10);i=int(t*rate);a[i:i+n]+=v
with wave.open(str(P/'foley.wav'),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate);f.writeframes((a.clip(-1,1)*32767).astype('<i2').tobytes())
