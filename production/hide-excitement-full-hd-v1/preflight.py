from pathlib import Path
import json
import film
P=Path(__file__).resolve().parent
fails=[];n=0
for si,s in enumerate(film.SHOTS):
 dur=s['end']-s['start']
 for j in range(16):
  t=s['start']+min(dur-.001,dur*j/16)
  try:
   im,actors,e=film.frame(t);n+=1
   if j==8:im.resize((480,270)).save(P/'checks'/f'shot-{si:02d}.jpg')
  except Exception as ex:fails.append({'shot':si,'action':s['action'],'time':t,'error':str(ex)})
print('Samples',n,'failures',len(fails));print(json.dumps(fails[:12],indent=2));(P/'checks/preflight.json').write_text(json.dumps({'samples':n,'failures':fails},indent=2))
