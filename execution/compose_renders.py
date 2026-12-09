"""Compose unmodified native emulator pixels for comparison."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'media'
font=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',18)
def compose(name,columns):
 canvas=Image.new('RGB',(len(columns)*560,1300),'#171b22');d=ImageDraw.Draw(canvas)
 for i,(label,stem) in enumerate(columns):
  d.text((i*560+280,20),label,font=font,fill='white',anchor='mt')
  for row,(target,model) in enumerate((('emery','TIME 2 · 200 × 228'),('gabbro','ROUND 2 · 260 × 260'))):
   im=Image.open(ROOT/f'.tmp/native/{target}-{stem}.png').convert('RGB')
   scale=2
   if scale==2:im=im.resize((im.width*2,im.height*2),Image.Resampling.NEAREST)
   # Integer nearest-neighbor enlargement preserves native pixels.
   y=90+row*590
   canvas.paste(im,(i*560+(560-im.width)//2,y))
   d.text((i*560+280,y+im.height+15),model,font=font,fill='#b9c1cf',anchor='mt')
 canvas.save(OUT/name)
compose('native-modes.png',[('FOUR QUARTERS','quarters'),('HOCKEY · THREE PERIODS','hockey')])
compose('native-colors.png',[(v,f'palette-{i}') for i,v in enumerate(('AMBER','ICE WHITE','ELECTRIC BLUE','MINT','RED','ORCHID'))])
