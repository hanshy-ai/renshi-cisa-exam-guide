import os,glob,collections,fitz,math
from pypdf import PdfReader
from PIL import Image
folder='tmp/pdfs/landscape/qa';os.makedirs(folder,exist_ok=True)
paths=['output/pdf/CISA-Exam-Cram.pdf']+sorted(glob.glob('output/pdf/Renshi*.pdf'))
expected={'CISA-Exam-Cram.pdf':26,'Renshi-CISA-Practice-Bank.pdf':540,'Renshi-CISA-Mock-Exams.pdf':450,'Renshi-CISA-Mock-Solutions.pdf':0,'Renshi-CISA-Readiness-Workbook.pdf':30}
for f in paths:
 name=os.path.basename(f);tag=name[:-4];d=fitz.open(f);r=PdfReader(f);fields=r.get_fields() or {}
 print(name,'pages',len(d),'fields',len(fields),'size',os.stat(f).st_size,flush=True)
 assert len(fields)==expected[name]
 assert all(len(x.get('/Kids',[]))==4 for x in fields.values())
 issues=[];ann=collections.Counter()
 for i,(pg,pypg) in enumerate(zip(d,r.pages)):
  assert pg.rect.width>pg.rect.height
  for a in pypg.get('/Annots',[]):
   ob=a.get_object();typ=str(ob['/Subtype']);ann[typ]+=1
   if typ=='/Link' and '/Dest' in ob:
    pn=r.get_page_number(ob['/Dest'][0].get_object())
    if not 0<=pn<len(d):issues.append(('Invalid link',i+1,pn))
  spans=[s for b in pg.get_text('dict')['blocks'] if 'lines' in b for l in b['lines'] for s in l['spans']]
  for j,s in enumerate(spans):
   if '\ufffd' in s['text']:issues.append(('Bad glyph',i+1,s['text']))
   if not s['text'].strip():continue
   x1,y1,x2,y2=s['bbox']
   if x1<7 or y1<7 or x2>pg.rect.width-7 or y2>pg.rect.height-5:issues.append(('Out-of-bounds',i+1,s['text'],s['bbox']))
   for t in spans[j+1:]:
    if not t['text'].strip():continue
    rect=fitz.Rect(s['bbox'])&fitz.Rect(t['bbox'])
    if rect.width>1.8 and rect.height>min(s['size'],t['size'])*.40:
     issues.append(('Overlap',i+1,s['text'][:52],t['text'][:52],tuple(rect)))
  # render every page as a thumbnail; sheets of 30 for overview
  if i%30==0:
   montage=Image.new('RGB',(5*216,6*154),'#DBDBDB')
  pix=pg.get_pixmap(matrix=fitz.Matrix(.25,.25))
  im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
  montage.paste(im,((i%30%5)*216,(i%30//5)*154))
  if i%30==29 or i==len(d)-1:montage.save(f'{folder}/{tag}-sheet-{i//30:02}.png')
 print('Annotations',ann,'Issues',len(issues),flush=True)
 for item in issues[:75]:print(item,flush=True)
 if len(issues)>75:print('MORE',len(issues)-75)
 # sample pages full size including five task/coverage pages and visuals
 samples={0,1,2,len(d)//2,len(d)-1}
 if name=='CISA-Exam-Cram.pdf':samples|={4,5,10,12,13,14,18,20,28,33,35,37,40,46,48,52,58,62,64,65,68,69,74,75,76,77,78,79,80,81,83,84,85,86,87,88}
 if 'Practice-Bank' in name:samples|={8,12,16,100,140,141,200,274,277}
 if 'Mock-Exams' in name:samples|={3,37,40,41,42,78,80,120}
 if 'Mock-Solutions' in name:samples|={3,4,37,40,41,42,79,80,120}
 if 'Workbook' in name:samples|={3,9,10,15,18,19,20,30,31}
 for i in sorted(samples):
  if i<len(d):d[i].get_pixmap(matrix=fitz.Matrix(1.3,1.3)).save(f'{folder}/{tag}-p{i+1:03}.png')
 with open(f'{folder}/{tag}-issues.txt','w') as out:out.write('\n'.join(str(q) for q in issues))
