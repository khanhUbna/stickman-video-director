from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent/'assets';f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',32)
for name in ['portrait','dragon-fun','dragon-sale','cat','color','notes']:
 im=Image.new('RGB',(1024,768),'#fff9e9');d=ImageDraw.Draw(im);d.rectangle((0,0,1024,80),fill='#247b94');d.text((35,20),'MY SKETCHBOOK',font=f,fill='white')
 if name.startswith('dragon'):
  d.ellipse((330,320,650,600),fill='#4fc5a5',outline='#22536b',width=9);d.ellipse((350,160,650,420),fill='#4fc5a5',outline='#22536b',width=9);d.polygon([(350,370),(200,245),(280,490)],fill='#f5a1b3',outline='#22536b');d.polygon([(650,370),(810,245),(720,490)],fill='#f5a1b3',outline='#22536b')
  for x in [425,555]:d.ellipse((x-30,245,x+30,320),fill='white');d.ellipse((x-8,270,x+12,302),fill='#25395c')
  for x in [355,550]:
   if name=='dragon-fun':d.rounded_rectangle((x-70,580,x+140,690),45,fill='#ffbb52',outline='#285f80',width=9)
   else:d.line((x,540,x,650),fill='#22536b',width=14)
  d.arc((430,300,580,375),0,180,fill='#22536b',width=9)
 elif name=='cat':
  d.ellipse((220,250,790,600),fill='#e9bd70',outline='#7b4e46',width=10);d.polygon([(280,310),(290,170),(400,280)],fill='#e9bd70',outline='#7b4e46');d.polygon([(610,275),(750,165),(745,340)],fill='#e9bd70',outline='#7b4e46')
  for x in [390,610]:d.ellipse((x,355,x+25,385),fill='#303444')
  d.text((300,645),'POTATO CAT',font=f,fill='#aa6e75')
 elif name=='portrait':
  d.ellipse((340,160,670,610),outline='#573d86',width=10);d.arc((390,280,470,340),180,360,fill='#573d86',width=8);d.arc((540,280,620,340),180,360,fill='#573d86',width=8);d.arc((430,420,590,530),0,180,fill='#573d86',width=8)
 elif name=='color':
  for i,c in enumerate(['#f99e96','#5fcdb8','#a398e9','#ffcc67','#64bcf0']):d.ellipse((100+i*160,220,340+i*160,550),fill=c)
 else:d.text((200,250),'For fun?\nFor sale?\nWhat do I want?',font=f,fill='#536389',spacing=45)
 im.save(P/f'{name}.png')
