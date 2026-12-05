from pathlib import Path
import json,re
P=Path(__file__).resolve().parent;D=P.parents[1]/'deliveries/hide-excitement-full-hd-v1'
T=json.loads((P/'turns.json').read_text());A=json.loads((P/'checks/alignment.json').read_text())
def stamp(t):
 ms=round(t*1000);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000);return f'{h:02}:{m:02}:{s:02},{ms:03}'
def semantic(text,lang):
 text=text.strip();limit=62 if lang=='en' else 72
 if len(text)<=limit:return [text]
 # Prefer punctuation and meaningful subordinate clauses; no fixed word chunks.
 joins=[', ',': ',' while ',' even though ',' before ',' unless ',' without ',' whether ',' rather than ',' và những ',' còn quyền ',' khi ',' hay nỗi ',' để ',' có thể ',' that helps ',' from an ',' and make ',' and feedback ']
 choices=[]
 for sep in joins:
  start=0
  while True:
   i=text.find(sep,start)
   if i<0:break
   cut=i+len(sep) if sep.strip() in [',',':'] else i+1
   if cut>12 and len(text)-cut>12:choices.append(cut)
   start=i+len(sep)
 if choices:
  cut=min(choices,key=lambda x:abs(x-len(text)/2));return semantic(text[:cut],lang)+semantic(text[cut:],lang)
 # A few long complete thoughts fit one readable 1080p sidecar line.
 return [text]
EN=[];VI=[]
for ch,t in enumerate(T):
 ens=[x.strip() for x in re.findall(r'[^.!?]+[.!?]?',t['text'])];vis=[x.strip() for x in re.findall(r'[^.!?]+[.!?]?',t['vi'])]
 if ch==3:vis=vis[:5]+['Nó gợi ra một câu hỏi:',vis[5].split(': ',1)[1]]
 if ch==4:vis=vis[:3]+['Nhưng điều kỳ lạ là:',vis[3].split(': ',1)[1]]+vis[4:]
 assert len(ens)==len(vis),(ch,len(ens),len(vis));words=A['utterances'][ch]['words'];cursor=0
 for en,vi in zip(ens,vis):
  count=len(en.split());ww=words[cursor:cursor+count];cursor+=count;start=ww[0]['start'];end=ww[-1]['end']+.09
  for lang,text,out in [('en',en,EN),('vi',vi,VI)]:
   chunks=semantic(text,lang)
   if lang=='en':
    c=0
    for x in chunks:
     n=len(x.split());part=ww[c:c+n];c+=n;out.append({'start':part[0]['start'],'end':min(end,part[-1]['end']+.08),'text':x})
    assert c==count
   else:
    weights=[len(x.split()) for x in chunks];pos=start
    for j,(x,w) in enumerate(zip(chunks,weights)):
     stop=end if j==len(chunks)-1 else pos+(end-start)*w/sum(weights);out.append({'start':pos,'end':stop,'text':x});pos=stop
 assert cursor==len(words)
for lang,cues in [('en',EN),('vi',VI)]:
 for i,x in enumerate(cues):
  if i+1<len(cues):x['end']=min(x['end'],cues[i+1]['start']-.015)
  assert x['end']>x['start'],(lang,x)
 (D/f'captions-{lang}.srt').write_text('\n'.join(f"{i+1}\n{stamp(x['start'])} --> {stamp(x['end'])}\n{x['text']}\n" for i,x in enumerate(cues)))
 (P/f'assets/captions-{lang}.json').write_text(json.dumps(cues,ensure_ascii=False,indent=2))
(P/'checks/captions.json').write_text(json.dumps({'en_cues':len(EN),'vi_cues':len(VI),'english_all_words':len(' '.join(x['text'] for x in EN).split())==len(' '.join(x['text'] for x in T).split()),'timing':'English: local ASR exact-script alignment. Vietnamese: translation by corresponding sentence, subclause times interpolated within that English sentence.','embedded_in_main':False,'overlap':False},indent=2))
print('Caption cues EN/VI:',len(EN),len(VI))
