from pathlib import Path
import json,re,math
P=Path(__file__).resolve().parent
A=json.loads((P/'checks/alignment.json').read_text());S=json.loads((P/'assets/speech.json').read_text());T=json.loads((P/'turns.json').read_text())
def norm(s):return re.sub('[^a-z0-9]','',s.lower())
plans=[
[('You type','phone_delete','studio','insert'),('A minute ago','proud_hold','studio','medium'),('Now someone','inspect_art','studio','face'),('You hide','hide_book','studio','medium'),("Nobody's criticized",'relief','studio','medium'),('So why','phone_empty','studio','insert')],
[("Let's stay",'walk_in','studio','wide'),('You spent','draw_tree','studio','medium'),('One bird','bird_detail','studio','insert'),("You don't care",'enjoy_hold','studio','medium'),('Then you photograph','phone_photo','studio','insert'),('Before you even','inspect_art','studio','medium'),('You start looking','inspect_art','studio','face'),('The audience','judge_self','studio','wide')],
[('Maybe you remember','friend_show','living','wide'),('They meant','friend_kind','living','medium'),('You smiled','enjoy_hold','living','face'),('Later','shop','studio','desk'),('You had wanted','draw_tree','studio','medium'),('Somehow','deadline','studio','desk'),('Your friend','shop_close','studio','medium'),('You had heard','thoughtful','studio','face'),('Soon','drawer_close','studio','medium'),('A pleasant','deadline','studio','desk')],
[('That can','inspect_art','studio','medium'),('An activity','judge_self','studio','wide'),('Research','choice','studio','medium'),('Pressure','deadline','studio','desk'),('while meaningful','draw_free','studio','medium'),("That doesn't prove",'thoughtful','studio','face'),('It gives','phone_empty','studio','insert'),('When you imagine','judge_self','studio','medium')],
[('A better','deadline','studio','desk'),('A finished','shop','studio','medium'),("But here's",'drawer_close','studio','medium'),('and the pressure','walk_away','living','wide'),("Now you won't",'hesitate','studio','medium'),('You erase','erase','studio','desk'),('You practice','inspect_art','studio','face'),('Nobody entered','empty_room','studio','wide'),('Yet you','judge_self','studio','medium')],
[('This is where','boundary','living','medium'),('You can keep','draw_free','studio','medium'),("You don't owe",'phone_empty','studio','insert'),('The problem','thoughtful','studio','face'),("It's that",'judge_self','studio','wide'),('Posting everything','comments','studio','insert'),('You could carry','judge_self','living','wide'),('Of course','boundary','living','medium'),('Sometimes','enjoy_hold','studio','wide'),('The useful question','choice','studio','medium'),('or whether','hesitate','studio','face')],
[('So you try','walk_in','studio','wide'),('You open','reopen_drawer','studio','medium'),('Set a timer','timer','studio','insert'),('Draw one','draw_bird','studio','medium'),('No photograph','draw_free','studio','desk'),('Just ten','draw_free','studio','medium'),('Then','friend_kind','living','wide'),('Not','thoughtful','studio','face'),('More like','invite_detail','studio','insert'),('Sharing can','friend_show','living','medium')],
[('You open','phone_photo','studio','insert'),('Your thumb','phone_send','studio','insert'),('Nothing spectacular','relief','studio','wide'),('Your hand','phone_tremble','studio','medium'),('But this time','phone_down','studio','medium'),('and pick up','pencil_pickup','studio','medium'),('The next page','blank_payoff','studio','insert')]
]
shots=[]
for ch,items in enumerate(plans):
 words=A['utterances'][ch]['words'];tokens=[norm(w['word']) for w in words]
 for anchor,act,setname,cam in items:
  needle=[norm(w) for w in anchor.split()];inds=[i for i in range(len(tokens)-len(needle)+1) if tokens[i:i+len(needle)]==needle]
  assert inds,(ch,anchor)
  start=words[inds[0]]['start']-.06
  shots.append({'start':round(max(0,start),5),'action':act,'set':setname,'camera':cam,'chapter':ch,'anchor':anchor})
shots[0]['start']=0
# Final reaction finishes the story without manufacturing a four-minute voice stretch.
duration=math.ceil((S['duration']+2.35)*30)/30
for i,s in enumerate(shots):s['end']=shots[i+1]['start'] if i+1<len(shots) else duration;assert s['end']>s['start']
(P/'timeline.json').write_text(json.dumps({'duration':duration,'fps':30,'dimensions':[1920,1080],'native_audio_preserved':True,'shots':shots},indent=2))
print('Duration',duration,'shots',len(shots),'longest',max(s['end']-s['start'] for s in shots))
