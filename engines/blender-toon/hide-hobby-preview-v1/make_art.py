from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent/'assets';font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
f=ImageFont.truetype(font,26);big=ImageFont.truetype(font,40)
for stage in range(4):
 im=Image.new('RGB',(1024,768),'#eee8df');d=ImageDraw.Draw(im);d.rectangle((0,0,1024,75),fill='#2a4554');d.text((32,17),'SKETCHBOOK / HAND STUDY',font=f,fill='white');d.rounded_rectangle((944,14,1005,63),12,fill='#e9a78d');d.text((961,16),'×',font=big,fill='#223644')
 d.rounded_rectangle((94,100,934,730),20,fill='#fffdf3');d.text((128,119),'Practice 01',font=f,fill='#9b998e')
 if stage<3:
  ink='#35515d';d.rounded_rectangle((355,335,665,580),70,outline=ink,width=13);d.line((420,580,420,675),fill=ink,width=13);d.line((595,580,595,675),fill=ink,width=13)
  for i,(x,top) in enumerate([(365,255),(424,195),(483,167),(542,190),(601,240)]):
   if i<=stage+2:d.rounded_rectangle((x,top,x+54,410),24,fill='#fffdf3',outline=ink,width=12)
  d.rounded_rectangle((642,420,750,489),30,fill='#fffdf3',outline=ink,width=12)
  if stage==2:d.text((755,264),'6?',font=big,fill='#cb745e')
 else:
  d.text((170,220),'NOTES',font=big,fill='#35515d')
  for j,text in enumerate(['Buy milk','Reply to Sam','Water the plant']):
   d.ellipse((175,324+j*75,193,342+j*75),outline='#a1a89d',width=3);d.text((215,309+j*75),text,font=f,fill='#64777a')
 for i,c in enumerate(['#344e58','#789b83','#dca56c','#c4786b','#7998aa']):d.ellipse((18,135+i*85,64,181+i*85),fill=c)
 im.save(P/f'drawing-{stage}.png')
