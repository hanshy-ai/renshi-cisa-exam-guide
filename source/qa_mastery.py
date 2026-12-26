import fitz,glob,os,collections
from PIL import Image,ImageDraw
from pypdf import PdfReader
from pathlib import Path
out=Path('tmp/pdfs/mastery-qa');out.mkdir(parents=True,exist_ok=True)
expected={'Renshi-CISA-Mastery-and-Audit-Labs.pdf':60,'Renshi-CISA-Fresh-Assessment.pdf':30,'Renshi-CISA-Fresh-Assessment-Solutions.pdf':0,'Renshi-CISA-Validation-and-Release-Plan.pdf':0}
issues=[]
for f in sorted(glob.glob('output/cisa-mastery/*.pdf')):
 d=fitz.open(f);r=PdfReader(f);name=Path(f).name;tag=name[:-4]
 fields=r.get_fields() or {};assert len(fields)==expected[name],(name,len(fields))
 assert all(len(x.get('/Kids',[]))==4 for x in fields.values())
 print(name,len(d),'landscape pages',len(fields),'radio groups')
 for i,page in enumerate(d):
  assert page.rect.width>page.rect.height
  spans=[s for b in page.get_text('dict')['blocks'] if 'lines' in b for l in b['lines'] for s in l['spans'] if s['text'].strip()]
  for j,s in enumerate(spans):
   x1,y1,x2,y2=s['bbox']
   if '\ufffd' in s['text']:issues.append((name,i+1,'bad glyph',s['text']))
   if x1<7 or y1<7 or x2>page.rect.width-7 or y2>page.rect.height-5:issues.append((name,i+1,'bounds',s['text'],s['bbox']))
   for t in spans[j+1:]:
    rect=fitz.Rect(s['bbox'])&fitz.Rect(t['bbox'])
    if rect.width>1.8 and rect.height>min(s['size'],t['size'])*.4:issues.append((name,i+1,'overlap',s['text'][:50],t['text'][:50],tuple(rect)))
  for li in page.get_links():
   if li['kind']==fitz.LINK_GOTO and not 0<=li['page']<len(d):issues.append((name,i+1,'invalid internal link',li))
  if i%20==0:to=Image.new('RGB',(5*260,4*196),'#d8d8d8');draw=ImageDraw.Draw(to)
  pix=page.get_pixmap(matrix=fitz.Matrix(.29,.29),alpha=False);im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples);x=i%20%5*260;y=i%20//5*196;to.paste(im,(x,y));draw.text((x+8,y+174),str(i+1),fill='black')
  if i%20==19 or i==len(d)-1:to.save(out/(tag+f'-sheet-{i//20:02}.png'))
  sample={0,1,len(d)//2,len(d)-1}
  if 'Mastery-and' in name:sample|={2,10,11,16,17,30,47,49,56,71}
  if i in sample:page.get_pixmap(matrix=fitz.Matrix(1.1,1.1)).save(out/(tag+f'-{i+1:02}.png'))
print('issues',len(issues))
for item in issues:print(item)
assert not issues
