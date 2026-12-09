"""Compose exact native compact captures at integer pixel scaling."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'media'
font=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',18)
canvas=Image.new('RGB',(1080,930),'#171b22');d=ImageDraw.Draw(canvas)
for col,(target,label) in enumerate((('diorite','PEBBLE 2'),('flint','PEBBLE 2 DUO'),('basalt','TIME / TIME STEEL'))):
 d.text((col*360+180,24),label,fill='white',font=font,anchor='mt')
 for row,(mode,title) in enumerate((('quarters','FOUR QUARTERS'),('hockey','HOCKEY'))):
  im=Image.open(ROOT/f'.tmp/native/{target}-{mode}.png').convert('RGB')
  assert im.size==(144,168)
  im=im.resize((288,336),Image.Resampling.NEAREST)
  y=100+row*420
  d.text((col*360+180,y-30),title,fill='#b9c1cf',font=font,anchor='mt')
  canvas.paste(im,(col*360+36,y))
  d.text((col*360+180,y+348),'144 × 168 · 2×',fill='#b9c1cf',font=font,anchor='mt')
canvas.save(OUT/'native-compact-modes.png')
