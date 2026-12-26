import os,math,json,re,random,collections
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4,landscape
from reportlab.lib.colors import HexColor,white
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from PIL import Image
for weight,n in [(400,'I'),(500,'M'),(600,'S')]:pm.registerFont(TTFont(n,f'tmp/pdfs/landscape/Inter-{weight}.ttf'))
W,H=landscape(A4)
L=32;R=W-32;CW=R-L;G=16;COL=(CW-G)/2; HALF=COL;BOT=552
INK='#171717';SECOND='#525252';MUTE='#F1F1F1';SURF='#FAFAFA';LINE='#D9D9D9';WHITE='#FFFFFF';VIOLET='#7C3AED';MAG='#C51BC5';PINK='#D61F7A';DARK='#1A1A1A';LINK='#6D28D9';GREEN='#176B37';WARN='#8A5000';RED='#B52323'
CHART=['#7C3AED','#16803D','#B45309','#1769B1','#D61F7A']
DOM=['Foundations','Information systems auditing','Governance and management of IT','Acquisition, development and implementation','Operations and business resilience','Protection of information assets']
WEIGHTS=[0,18,18,12,26,26]
COUNT=[0,27,27,18,39,39]
XRIGHT=L+COL+G
DIR='output/pdf'
os.makedirs(DIR,exist_ok=True)
data=json.load(open('tmp/pdfs/landscape/items.json'))
bank=data['bank'];mocks=data['mocks'];diag=data['diagnostic'];groups=data['groups']
def read(path):
 return [l.strip().split('|') for l in open(path) if l.strip() and not l.startswith('#')]
cov=read('coverage.txt');titles={r[0]:r[1] for r in cov}
tasks=read('tasks.txt')
lessons={}
for entry in open('lessons.txt').read().strip().split('\n\n'):
 a=entry.splitlines();d,k,t,lead=a[0].split('|')
 lessons[k]=(d,t,lead,a[1].split('|'),[z.split('|') for z in a[2:7]],a[7].split('|')[1],a[8].split('|')[1])
notes=[]
for a in open('notes').read().strip().split('\n\n'):
 ls=a.splitlines();n,t,s=ls[0].split('|')
 notes.append((int(n),t,s,ls[1],[r.split('|') for r in ls[2:-4]],ls[-4].split('|'),ls[-3],ls[-2].split('|'),ls[-1].split('|')))
# Normalise typography for print and PDF text extraction.
def norm(s):
 return str(s).replace('\u2011','-').replace('\u2013','-').replace('\u2014','-').replace('\u00a0',' ').replace('\u2212','-')
def sp(s,w,f,sz):
 return [line for p in norm(s).split('\n') for line in (simpleSplit(p,f,sz,w) or [''])]
def th(s,w,f,sz,lh=None):return len(sp(s,w,f,sz))*(lh or sz*1.27)
def color(s):return HexColor(s)
def cap(s):
 return s[:1].upper()+s[1:]
class Doc:
 def __init__(self,name,section,total):
  self.path=f'{DIR}/{name}.pdf';self.section=section;self.total=total;self.p=0
  self.c=canvas.Canvas(self.path,pagesize=(W,H),pageCompression=1)
  self.c.setTitle('Renshi Learning | '+section);self.c.setAuthor('Renshi');self.c.setSubject('Independent CISA exam preparation; December 2026')
  self.nav=[('Contents','contents')]
 def tx(self,x,y,s,f='I',sz=11,co=INK,align='l',limit=None):
  s=norm(s)
  if limit and pm.stringWidth(s,f,sz)>limit:sz=limit/pm.stringWidth(s,f,1)
  self.c.setFont(f,sz);self.c.setFillColor(color(co))
  {'l':self.c.drawString,'r':self.c.drawRightString,'c':self.c.drawCentredString}[align](x,H-y,s)
 def ptext(self,x,y,s,w,f='I',sz=11.4,lh=None,co=INK):
  lh=lh or sz*1.27
  lines=sp(s,w,f,sz)
  for i,line in enumerate(lines):self.tx(x,y+sz+i*lh,line,f,sz,co)
  return y+len(lines)*lh
 def box(self,x,y,w,h,fill=WHITE,stroke=LINE,r=12):
  self.c.setFillColor(color(fill));self.c.setStrokeColor(color(stroke or fill));self.c.setLineWidth(.7)
  self.c.roundRect(x,H-y-h,w,h,r,fill=1,stroke=bool(stroke))
 def rect(self,x,y,w,h,fill):
  self.c.setFillColor(color(fill));self.c.rect(x,H-y-h,w,h,stroke=0,fill=1)
 def line(self,x,y,x2,y2,co=LINE,sw=.75):
  self.c.setStrokeColor(color(co));self.c.setLineWidth(sw);self.c.line(x,H-y,x2,H-y2)
 def dot(self,x,y,r,fill,stroke=None):
  self.c.setFillColor(color(fill));self.c.setStrokeColor(color(stroke or fill));self.c.setLineWidth(.8);self.c.circle(x,H-y,r,stroke=bool(stroke),fill=1)
 def arrow(self,x,y,x2,y2,co=VIOLET):
  self.line(x,y,x2,y2,co,1.3);a=math.atan2(y2-y,x2-x)
  self.line(x2,y2,x2-6*math.cos(a-.5),y2-6*math.sin(a-.5),co,1.3);self.line(x2,y2,x2-6*math.cos(a+.5),y2-6*math.sin(a+.5),co,1.3)
 def label(self,x,y,s,fill=MUTE,co=SECOND):
  sz=9.5;w=pm.stringWidth(norm(s),'M',sz)+20;self.box(x,y,w,20,fill,None,10);self.tx(x+w/2,y+13.8,s,'M',sz,co,'c');return w
 def link(self,x,y,w,h,key):
  self.c.linkRect('',str(key),(x,H-y-h,x+w,H-y),relative=0,thickness=0)
 def ext(self,x,y,w,h,u):self.c.linkURL(u,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
 def bookmark(self,k,title=None,level=0):
  self.c.bookmarkPage(str(k))
  if title:self.c.addOutlineEntry(norm(title),str(k),level,closed=False)
 def start(self,section='',title=None,right='',key=None,level=0,lead=None):
  self.p+=1
  self.c.drawImage('renshi-icon.png',L,H-34,18,18,mask='auto')
  self.tx(L+25,28,'Renshi Learning  /  '+self.section,'M',10.5,SECOND,limit=CW-240)
  self.tx(R,28,right or section,'M',9.5,SECOND,'r',limit=235)
  self.line(L,42,R,42)
  if key:self.bookmark(key,title or section,level)
  if section and title:self.tx(L,62,section,'M',10,LINK)
  if title:self.tx(L,87 if section else 76,title,'S',25,INK,limit=CW)
  if lead: return self.ptext(L,96 if section else 86,lead,CW,'I',11.2,14.2,SECOND)+10
  return 100 if section else 90
 def finish(self):
  self.line(L,564,R,564)
  self.tx(L,581,'renshi.io  /  Your career. Every stage.','M',9,SECOND)
  x=L+260
  for label,key in self.nav:
   self.tx(x,581,label,'M',9.5,LINK);w=pm.stringWidth(label,'M',9.5)+17;self.link(x-2,568,w,17,key);x+=w
  self.tx(R,581,f'{self.p:03} / {self.total:03}','M',9.5,SECOND,'r')
  self.c.showPage()
 def save(self):
  assert self.p==self.total,(self.path,self.p,self.total);self.c.save()
 def card(self,x,y,w,h,title,body,label=None,accent=False,fs=11.3):
  self.box(x,y,w,h,SURF,LINE)
  yy=y+13
  if label:self.tx(x+14,yy+8,label,'M',9.3,LINK if accent else SECOND);yy+=17
  yy=self.ptext(x+14,yy,title,w-28,'S',14,17,INK)+6
  yy=self.ptext(x+14,yy,body,w-28,'I',fs,fs*1.29,SECOND)
  assert yy<=y+h-5,(title,yy,y+h)
  return yy
 def callout(self,x,y,w,h,title,body,fs=11.3,fill=MUTE,accent=LINK):
  self.box(x,y,w,h,fill,None)
  self.tx(x+14,y+20,title,'S',12.3,accent)
  e=self.ptext(x+14,y+26,body,w-28,'I',fs,fs*1.25,INK)
  assert e<=y+h-4,(title,e,y+h)
 def cover(self,title,subtitle,desc,stats,listitems,key='contents'):
  self.start('','',right='December 2026',key=None)
  self.bookmark(key,'Contents')
  iw=205;ih=iw*Image.open('renshi-logo.png').height/Image.open('renshi-logo.png').width
  self.c.drawImage('renshi-logo.png',L,H-56-ih,iw,ih,mask='auto')
  y=162;self.tx(L,y,title,'S',35,INK,limit=CW);self.tx(L,y+30,subtitle,'S',19,SECOND,limit=CW)
  e=self.ptext(L,y+46,desc,CW*.62,'I',12.6,16.1,SECOND)
  xx=R-248;y2=218
  for i,(a,b) in enumerate(stats):
   self.box(xx,y2+i*74,248,64,SURF,LINE)
   self.tx(xx+16,y2+i*74+30,a,'S',25,LINK);self.tx(xx+112,y2+i*74+35,b,'M',10.2,SECOND,limit=124)
  y=max(e+20,268);self.tx(L,y,'Open a section','S',14,INK);y+=11
  for name,subtitle,dest in listitems:
   self.line(L,y,L+CW*.62,y)
   self.tx(L+3,y+17,name,'S',11.8,LINK,limit=CW*.62-12)
   self.tx(L+3,y+33,subtitle,'I',9.8,SECOND,limit=CW*.62-12)
   self.link(L,y,CW*.62,37,dest);y+=38
  assert y<=552,(title,y)
  self.finish()
 def textrows(self,x,y,w,rows,limit=BOT,fs=11.1,head=True,padding=12):
  # Natural-height rows with two-column labels; headings always distinct; reflow to stay within page.
  def ht(f,hw):
   return [max(th(a,hw-12,'S',f),th(b,w-hw-16,'I',f))+padding for a,b in rows]
  hw=w*.30;f=fs
  while sum(ht(f,hw))>limit-y:
   f-=.15
   if f<9.65:raise ValueError(('Rows too dense',rows[0],w,y,limit))
  for (a,b),h in zip(rows,ht(f,hw)):
   self.line(x,y,x+w,y)
   self.ptext(x+4,y+padding/2,a,hw-10,'S',f,f*1.27,INK)
   self.ptext(x+hw,y+padding/2,b,w-hw-8,'I',f,f*1.27,SECOND)
   y+=h
  self.line(x,y,x+w,y);return y
 def stackrows(self,x,y,w,rows,limit=BOT,fs=11.2):
  f=fs
  def heights(f):
   return [th(a,w-8,'S',f,1.22*f)+th(b,w-8,'I',f,1.22*f)+8 for a,b in rows]
  while sum(heights(f))>limit-y:
   f-=.13
   if f<9.8:raise ValueError(('Stacked rows too dense',rows[0],sum(heights(f)),limit-y))
  hs=heights(f);pad=min(5,(limit-y-sum(hs))/len(hs))
  for (a,b),h in zip(rows,hs):
   self.line(x,y,x+w,y)
   yy=self.ptext(x+4,y+3,a,w-8,'S',f,f*1.22,INK)+1
   self.ptext(x+4,yy,b,w-8,'I',f,f*1.22,SECOND)
   y+=h+pad
  self.line(x,y,x+w,y)
  return y
 def diagram(self,x,y,w,h,items,heading,caption=None):
  self.box(x,y,w,h,SURF,LINE)
  self.tx(x+12,y+22,heading,'S',13)
  n=len(items);gap=12;nx=(w-24-gap*(n-1))/n
  ny=y+37;hh=65 if h>=126 else 45
  for j,entry in enumerate(items):
   a,b=entry if type(entry)==tuple else (entry,'')
   xx=x+12+j*(nx+gap)
   self.box(xx,ny,nx,hh,WHITE,LINE,8)
   fs=10.3
   while th(a,nx-10,'S',fs)>28:fs-=.2
   for k,s in enumerate(sp(a,nx-10,'S',fs)):self.tx(xx+nx/2,ny+13+fs+k*12,s,'S',fs,LINK,'c')
   z=ny+13+th(a,nx-10,'S',fs,12)
   if b:
    e=self.ptext(xx+5,z+1,b,nx-10,'I',9.5,11.5,SECOND);assert e<=ny+hh+1,(heading,a,e,ny+hh)
   if j:self.arrow(xx-gap+2,ny+hh/2,xx-2,ny+hh/2,VIOLET)
  if caption:
   yy=ny+hh+8; e=self.ptext(x+12,yy,caption,w-24,'I',10,12.5,SECOND)
   assert e<y+h-2,(heading,e,y+h)
 def qcard(self,x,y,w,h,q,showtopic=False,linkto=None,interactive=True):
  self.box(x,y,w,h,WHITE,LINE,12)
  self.tx(x+12,y+18,q['id'],'S',10.5,LINK)
  if showtopic:self.tx(x+w-12,y+18,f'Domain {q["code"][0]}  ·  {titles[q["code"]]}','M',9.1,SECOND,'r',limit=w-92)
  elif linkto:self.tx(x+w-12,y+18,'Explanation','M',9.5,LINK,'r');self.link(x+w-96,y+3,84,19,linkto)
  if showtopic and linkto:self.link(x+8,y+4,66,18,linkto)
  f=11.3;of=10.6
  def heights(f,of):
   return th(q['stem'],w-24,'S',f,f*1.25)+sum(th(a,w-55,'I',of,of*1.25)+5.2 for a in q['options'])+38
  while heights(f,of)>h-6:
   f-=.12;of-=.1
   if of<9.55:raise ValueError(('Question too dense',q['id'],heights(f,of),h))
  yy=self.ptext(x+12,y+28,q['stem'],w-24,'S',f,f*1.25)+5
  for i,o in enumerate(q['options']):
   a='ABCD'[i]
   if interactive:
    self.c.acroForm.radio(name=q['id'],value=a,selected=False,tooltip=q['id']+' choice '+a,x=x+13,y=H-yy-10.5,size=10.2,buttonStyle='circle',shape='circle',borderColor=color('#777777'),fillColor=white,textColor=color(VIOLET),borderWidth=.8,fieldFlags='radio')
   else:self.dot(x+18,yy+5,5,WHITE,'#777777')
   self.tx(x+29,yy+of,a,'M',of,LINK)
   yy=self.ptext(x+47,yy,o,w-55,'I',of,of*1.25,INK)+5.2
  assert yy<=y+h,(q['id'],yy,y+h)
 def acard(self,x,y,w,h,q,back=None):
  self.box(x,y,w,h,SURF,LINE)
  c=q['correct'];letter='ABCD'[c]
  self.tx(x+12,y+18,q['id'],'S',10.4,LINK)
  self.label(x+82,y+4,'Correct '+letter,'#E7F3EA',GREEN)
  self.tx(x+w-12,y+18,q['code'],'M',9.7,SECOND,'r')
  if back:self.link(x+8,y+2,65,20,back)
  of=10.4; cf=11.0
  # Correct option and individualized justification; other options identified by letter.
  def need(cf,of):
   return 32+th(q['options'][c],w-24,'S',cf,cf*1.23)+th(q['why'][c],w-24,'I',of,of*1.25)+7+sum(th(q['why'][i],w-48,'I',of,of*1.25)+4 for i in range(4) if i!=c)
  while need(cf,of)>h-4:
   of-=.12;cf-=.12
   if of<9.4:raise ValueError(('Answer too dense',q['id'],need(cf,of),h))
  yy=self.ptext(x+12,y+29,q['options'][c],w-24,'S',cf,cf*1.23)+5
  yy=self.ptext(x+12,yy,q['why'][c],w-24,'I',of,of*1.25,INK)+7
  for i in range(4):
   if i==c:continue
   self.tx(x+12,yy+of,'ABCD'[i],'S',of,SECOND)
   yy=self.ptext(x+29,yy,q['why'][i],w-42,'I',of,of*1.25,SECOND)+4
  assert yy<=y+h+1,(q['id'],yy,y+h)
def four_grid(doc,qs,kind,top=106,bottom=548,showtopic=False,keys=None):
 h=(bottom-top-12)/2
 for j,q in enumerate(qs):
  # Row-major for clear reading order.
  x=L+(j%2)*(COL+G);y=top+(j//2)*(h+12)
  if kind=='q':doc.qcard(x,y,COL,h,q,showtopic,keys.get(q['id']) if keys else None)
  else:doc.acard(x,y,COL,h,q,keys.get(q['id']) if keys else None)
def page_chunks(qs,n=4):return [qs[i:i+n] for i in range(0,len(qs),n)]
def numpages(qs,n=4):return math.ceil(len(qs)/n)
def scorecard(doc,items,heading,ready=False):
 doc.start('Readiness review',heading,right='Record your result')
 doc.ptext(L,100,'Count correct answers using the solutions. Compare within-domain results and log the concepts you missed. Scores are local practice indicators; they are not ISACA scaled scores.',CW,'I',11.3,14.3,SECOND)
 rows=collections.Counter(int(q['code'][0]) for q in items)
 y=150;cols=[L+8,L+390,L+474,L+592,R-8]
 doc.box(L,y,CW,32,MUTE,None,8)
 for x,s,a in zip(cols,['Domain','Items','Correct','Accuracy','Priority'],'lllrr'):doc.tx(x,y+21,s,'S',11,INK,a)
 y+=35
 for d,n in sorted(rows.items()):
  doc.line(L,y,R,y);doc.dot(L+12,y+17,4,CHART[d-1]);doc.tx(L+23,y+21,f'{d}. {DOM[d]}','M',11.5,INK,limit=359);doc.tx(L+390,y+21,str(n),'I',11.5)
  doc.line(L+474,y+23,L+525,y+23,SECOND);doc.line(L+570,y+23,L+613,y+23,SECOND);doc.line(R-103,y+23,R-10,y+23,SECOND);y+=36
 doc.line(L,y,R,y);y+=17
 doc.callout(L,y,COL,100,'How to interpret the results','Below 70%: rebuild concepts. 70-79%: practice missed objectives. 80% or more: re-test on fresh questions and explain every choice. These are Renshi study targets, not validated exam cutoffs.',10.6)
 doc.callout(XRIGHT,y,COL,100,'Before proceeding','Record several missed questions, teach back their control purpose and evidence, repeat weak topics, then test on an unseen set. Avoid equating familiar question recall with readiness.',10.6)
 doc.finish()
def guide_intro(doc):
 doc.start('Study method','Use this bank deliberately',key='method')
 doc.card(L,114,COL,134,'Study drills · 240 questions','Four complementary lenses per topic: identify the control objective, recognise risk, choose a recommendation and select evidence. Study the lesson first and explain your reasoning before looking at the answer.',label='Step 1',accent=True,fs=11.5)
 doc.card(XRIGHT,114,COL,134,'Domain checkpoints · 300 questions','Five items per knowledge area, including a separate case family and an independently written scenario. Attempt each domain checkpoint with no notes. Use its results to direct review rather than to predict your scaled score.',label='Step 2',accent=True,fs=11.5)
 doc.tx(L,278,'Section index and scoring', 'S',17)
 y=296
 checkpoints=[]
 for d,group,a,b in groups:
  key=f'd{d}-'+('drill' if group=='Study drills' else 'check')
  doc.line(L,y,R,y)
  doc.tx(L+3,y+17,f'D{d}  {group}', 'S',11.3,LINK);doc.tx(L+209,y+17,f'P{a:03}–P{b:03}','M',10.6)
  doc.tx(L+368,y+17,str(b-a+1)+' items','I',10.8,SECOND)
  doc.tx(L+495,y+17,'Questions','M',10.5,LINK);doc.link(L+488,y,80,23,key)
  doc.tx(L+585,y+17,'Explanations','M',10.5,LINK);doc.link(L+580,y,95,23,'ans-'+key)
  if group!='Study drills':
   doc.tx(R-4,y+17,'__/ '+str(b-a+1),'M',10.8,SECOND,'r')
  y+=25
 doc.finish()
def build_bank():
 sets=[(d,g,a,b,bank[a-1:b]) for d,g,a,b in groups]
 qn=sum(numpages(qs) for _,_,_,_,qs in sets)
 total=2+qn*2+5
 doc=Doc('Renshi-CISA-Practice-Bank','Domain practice bank',total)
 doc.nav=[('Contents','contents'),('Index','method'),('Answers','answers'),('Checkpoint scores','checkpoint-scores')]
 doc.cover('CISA practice bank','540 topic-mapped questions','Build competence in each domain, then complete its closed-book checkpoint. All questions are independently developed from the published outline; some items deliberately test the same concept from different angles. There are no actual exam items.',[('540','practice items'),('300','checkpoint items'),('60','knowledge areas'),('5','domains')],[(f'Domain {d}',DOM[d],f'd{d}-drill') for d in range(1,6)])
 guide_intro(doc)
 # All questions before any answers.
 for d,group,a,b,qs in sets:
  key=f'd{d}-'+('drill' if group=='Study drills' else 'check')
  for j,ch in enumerate(page_chunks(qs)):
   doc.start(f'Domain {d}  /  {group}',f'{ch[0]["id"]} - {ch[-1]["id"]}',right=f'{group} · {DOM[d]}',key=key if j==0 else None)
   for q in ch:doc.bookmark('q-'+q['id'])
   four_grid(doc,ch,'q',showtopic=group=='Study drills',keys={q['id']:'a-'+q['id'] for q in ch})
   doc.finish()
 # Answer cards are deliberately in a separate half of the document.
 first=True
 for d,group,a,b,qs in sets:
  key=f'd{d}-'+('drill' if group=='Study drills' else 'check')
  for j,ch in enumerate(page_chunks(qs)):
   doc.start(f'Answer explanations  /  Domain {d}',f'{ch[0]["id"]} - {ch[-1]["id"]}',right=group,key='ans-'+key if j==0 else None)
   if first:doc.bookmark('answers');first=False
   for q in ch:doc.bookmark('a-'+q['id'])
   four_grid(doc,ch,'a',keys={q['id']:'q-'+q['id'] for q in ch})
   doc.finish()
 for d,group,a,b,qs in sets:
  if group=='Domain checkpoint':
   if d==1:
    # custom scorecard for each domain, with objective-level rows
    pass
   doc.start(f'Domain {d} checkpoint',f'{DOM[d]} - scorecard',key='checkpoint-scores' if d==1 else None)
   doc.ptext(L,102,'Score against the checkpoint explanations. Each topic has five items. Write the score out of five, record any misconception, and revisit the corresponding study-guide lesson. Target at least four out of five per topic on new questions.',CW,'I',11.4,14.2,SECOND)
   codes=[c for c in titles if int(c[0])==d]
   y=153;doc.box(L,y,CW,28,MUTE,None,8);doc.tx(L+8,y+18,'Topic','S',11);doc.tx(L+362,y+18,'Items','S',11);doc.tx(L+430,y+18,'Score / 5','S',11);doc.tx(L+525,y+18,'Review note','S',11);y+=30
   for code in codes:
    qty=[q['id'] for q in qs if q['code']==code]
    doc.line(L,y,R,y);doc.tx(L+4,y+14,code,'M',9.5,LINK);doc.tx(L+48,y+14,titles[code],'M',10.5,INK,limit=306)
    doc.tx(L+362,y+14,'5','M',10.3);doc.line(L+430,y+17,L+486,y+17,SECOND);doc.line(L+525,y+17,R-8,y+17,SECOND)
    y+=20
   y+=10;doc.tx(L,y+15,'Total correct: _____ / '+str(len(qs))+'     Accuracy: _____ %     Retest date: ____________','S',11.4)
   doc.finish()
 doc.save()
def mock_intro(doc,m,qs):
 doc.start(f'Mock exam {m}',f'150 questions · 240 minutes',right='Closed-book simulation',key=f'mock-{m}')
 doc.card(L,110,COL,126,'Simulate exam conditions','Begin only after studying all domains. Set a four-hour timer, close all study materials and complete the questions without consulting the solutions. Mark any uncertain item and return before time expires. Save your PDF locally if you use the answer controls.',label='Instructions',accent=True)
 doc.card(XRIGHT,110,COL,126,'Pace and review','Average allowance: 96 seconds per question. Suggested first pass: 210 minutes; reserve 30 minutes to revisit marked answers. Every item has four options and one intended best answer. Use the separate answer book only after finishing.',label='Time management',accent=True)
 doc.tx(L,268,'Official blueprint allocation per mock','S',18)
 y=286
 for d,n in enumerate(COUNT[1:],1):
  doc.dot(L+8,y+12,5,CHART[d-1]);doc.tx(L+22,y+16,f'{d}. {DOM[d]}','M',11.7,limit=330)
  doc.rect(L+366,y+6,270,13,MUTE);doc.rect(L+366,y+6,270*n/39,13,CHART[d-1]);doc.tx(R-4,y+17,f'{n} / 150  ·  {WEIGHTS[d]}%','S',10.9,INK,'r')
  y+=31
 doc.callout(L,452,CW,80,'Important limitation','The Renshi mocks use distinct case families from the practice bank and from each other. Each case may be tested through multiple independent lenses. The items are editorially designed, not independently psychometrically calibrated, and this PDF is not the official exam environment.',10.8)
 doc.finish()
def answer_sheet(doc,m):
 doc.start(f'Mock {m}  /  Printable answer sheet','Record one choice per question',right='Optional paper copy')
 w=(CW-16*4)/5
 for k in range(5):
  xx=L+k*(w+16);doc.box(xx,110,w,28,MUTE,None,8)
  doc.tx(xx+6,128,'#','M',10)
  for j,a in enumerate('ABCD'):doc.tx(xx+43+j*24,128,a,'M',10,SECOND,'c')
  for j in range(30):
   y=143+j*13.2;i=k*30+j+1
   doc.tx(xx+6,y+9,f'{i:03}','M',9.3)
   for z in range(4):doc.dot(xx+43+z*24,y+5,4.1,WHITE,'#777777')
 doc.finish()
def build_mocks():
 total=1+3*(1+38+1)
 doc=Doc('Renshi-CISA-Mock-Exams','Full-length mock exams',total)
 doc.nav=[('Contents','contents'),('Mock 1','mock-1'),('Mock 2','mock-2'),('Mock 3','mock-3')]
 doc.cover('CISA full-length mock exams','3 exams · 450 questions','Three separate closed-book simulations with official domain proportions and mixed question order. These original practice items test applied judgement, control objectives and the selection of reliable evidence. No answer explanations are included here.',[('3','mock exams'),('150','items per exam'),('240','minutes per exam'),('450','total items')],[(f'Mock {m}',f'150 questions and printable answer sheet',f'mock-{m}') for m in range(1,4)])
 for m,qs in enumerate(mocks,1):
  mock_intro(doc,m,qs)
  for j,ch in enumerate(page_chunks(qs)):
   doc.start(f'Mock exam {m}',f'Questions {j*4+1:03} - {j*4+len(ch):03}',right='Do not consult answers',key=f'm{m}-q{j+1}' if j==0 else None)
   four_grid(doc,ch,'q')
   doc.finish()
  answer_sheet(doc,m)
 doc.save()
def quick_key(doc,m,qs):
 doc.start(f'Mock {m}  /  Quick marking grid','Answer key',right='Use only after completing the exam')
 w=(CW-16*4)/5
 for k in range(5):
  x=L+k*(w+16);doc.box(x,110,w,29,MUTE,None,8);doc.tx(x+8,128,'Item','S',10);doc.tx(x+w-8,128,'Answer','S',10,align='r')
  for j in range(30):
   i=k*30+j;y=142+j*13.3;q=qs[i]
   if j%2==0:doc.rect(x,y,w,13.3,SURF)
   doc.tx(x+7,y+10,f'{i+1:03}','M',9.5)
   doc.tx(x+w-9,y+10,'ABCD'[q['correct']],'S',10,LINK,'r')
   doc.link(x,y,w,13.3,'a-'+q['id'])
 doc.finish()
def build_mock_solutions():
 total=1+3*(1+1+38)
 doc=Doc('Renshi-CISA-Mock-Solutions','Mock exam solutions',total)
 doc.nav=[('Contents','contents'),('Mock 1','sol-1'),('Mock 2','sol-2'),('Mock 3','sol-3')]
 doc.cover('CISA mock solutions','450 answer rationales','Open this volume only after completing the related mock. Every question includes a correct-answer rationale and an explanation of why each of the other three choices is less appropriate to the stated scenario. The learning score is not an official scaled exam result.',[('450','answer rationales'),('1,350','distractor notes'),('3','scoring sheets'),('5','domains')],[(f'Mock {m}',f'Marking grid, domain scores and detailed reasoning',f'sol-{m}') for m in range(1,4)])
 for m,qs in enumerate(mocks,1):
  # bookmark scorecard page first
  doc.bookmark(f'pre-sol-{m}')
  # scorecard needs actual key; create on first explanation by separate score function key
  doc.start(f'Mock {m} / Scorecard','Review your domain performance',key=f'sol-{m}')
  doc.ptext(L,100,'Use the quick marking grid on the next page. The domain code on each answer card lets you count correct responses in each domain. Practice thresholds guide revision only; do not convert percentages to ISACA scaled scores.',CW,'I',11.4,14.4,SECOND)
  y=153;doc.box(L,y,CW,30,MUTE,None,8)
  for x,s in [(L+8,'Domain'),(L+370,'Items'),(L+455,'Correct'),(L+556,'Accuracy'),(L+670,'Retest')]:doc.tx(x,y+20,s,'S',10.8)
  y+=34
  for d,n in enumerate(COUNT[1:],1):
   doc.line(L,y,R,y);doc.dot(L+12,y+15,4,CHART[d-1]);doc.tx(L+22,y+20,f'D{d}  {DOM[d]}','M',11.0,limit=338);doc.tx(L+370,y+20,str(n),'M',11)
   for a,b in [(455,510),(556,615),(670,752)]:doc.line(L+a,y+21,L+b,y+21,SECOND)
   y+=35
  doc.line(L,y,R,y);doc.tx(L,y+25,'Overall:  _____ / 150     Accuracy:  _____ %     Time:  _____ min','S',12)
  doc.callout(L,y+45,COL,110,'Suggested readiness target','Aim for consistent 80%+ on fresh mixed practice and no persistently weak domain. Review every error and every correct guess. This threshold is a study heuristic, not an official passing score or validated prediction.',10.7)
  doc.callout(XRIGHT,y+45,COL,110,'Next attempt','Return to the relevant guide lesson, explain the objective and alternative controls, then practise new scenarios. Space out your three mocks rather than retake the same items until memorised.',10.7)
  doc.finish()
  quick_key(doc,m,qs)
  for j,ch in enumerate(page_chunks(qs)):
   doc.start(f'Mock {m}  /  Answer explanations',f'{ch[0]["id"]} - {ch[-1]["id"]}',right='Reason through all four choices')
   for q in ch:doc.bookmark('a-'+q['id'])
   four_grid(doc,ch,'a')
   doc.finish()
 doc.save()
def build_workbook():
 cases=read('cases.tsv');cc=[cases[i:i+4] for i in range(0,len(cases),4)]
 # cover + study plan + 8 diagnostic q + 8 diagnostic a + score + 6 case prompts + 6 model + readiness + error log
 total=1+1+8+8+1+12+2
 doc=Doc('Renshi-CISA-Readiness-Workbook','Diagnostic and readiness workbook',total)
 doc.nav=[('Contents','contents'),('Diagnostic','diagnostic'),('Explanations','diag-answers'),('Cases','cases'),('Readiness','readiness')]
 doc.cover('CISA readiness workbook','Diagnostic · applied cases · study tracker','Use before learning, then revisit after domain practice. Diagnose gaps, work through realistic multi-step audit situations, and use readiness checks to decide what needs more study. The workbook is intended to guide learning, not certify exam performance.',[('30','diagnostic items'),('6','extended cases'),('24','case prompts'),('5','domain result rows')],[('Diagnostic','30 mixed questions','diagnostic'),('Diagnostic explanations','Correct and incorrect choice rationale','diag-answers'),('Extended cases','Six cases with sample decisions','cases'),('Readiness and error log','Study targets and reflection','readiness')])
 doc.start('Diagnostic assessment','Start with a baseline',key='diagnostic')
 doc.card(L,111,COL,145,'Attempt in 48 minutes','This short assessment is approximately proportional to the five domain weights: 5, 5, 4, 8 and 8 questions. Attempt without notes. If unfamiliar with technology, mark uncertain concepts and proceed through foundations before further testing.',label='Step 1',accent=True)
 doc.card(XRIGHT,111,COL,145,'Focus on the reason','Mark one best choice. Record whether you knew the answer or guessed; a correctly guessed item still indicates possible weakness. Score using the answer cards after finishing all 30 items, then use the diagnostic scorecard.',label='Step 2',accent=True)
 doc.callout(L,278,CW,118,'Interpretation','A short 30-item test cannot reliably establish readiness in every knowledge area. Use it to identify broad gaps. The complete domain bank covers each of the 60 published topic areas; the three full-length mocks provide more extensive mixed testing.',11.4)
 doc.tx(L,428,'After the diagnostic','S',15)
 doc.ptext(L,438,'Open the CISA Exam Cram landscape study guide and follow the eight-week route. Use the domain drill and checkpoint sections to work through every topic. Complete the extended cases after learning the matching domains.',CW,'I',11.8,15.3,SECOND)
 doc.finish()
 for j,ch in enumerate(page_chunks(diag)):
  doc.start('Diagnostic  /  Closed-book',f'Questions {j*4+1:02} - {j*4+len(ch):02}',right='One best answer')
  for q in ch:doc.bookmark('dq-'+q['id'])
  four_grid(doc,ch,'q')
  doc.finish()
 for j,ch in enumerate(page_chunks(diag)):
  doc.start('Diagnostic / Answer explanations',f'{ch[0]["id"]} - {ch[-1]["id"]}',key='diag-answers' if j==0 else None)
  four_grid(doc,ch,'a',keys={q['id']:'dq-'+q['id'] for q in ch})
  doc.finish()
 scorecard(doc,diag,'Diagnostic score by domain')
 for i,ch in enumerate(cc,1):
  title,domains,facts,_,_=ch[0]
  doc.start(f'Case study {i}  /  Domains {domains}',title,key='cases' if i==1 else None)
  h=158
  doc.card(L,110,CW,h,'Scenario',facts,fs=12.7)
  doc.tx(L,298,'Work through the decisions','S',17)
  for j,(_,_,_,prompt,_) in enumerate(ch):
   x=L+j%2*(COL+G);y=318+j//2*111
   doc.box(x,y,COL,100,WHITE,LINE)
   doc.tx(x+12,y+19,f'{j+1}.','S',11.5,LINK)
   e=doc.ptext(x+31,y+9,prompt,COL-45,'S',12.0,14.8)
   for liney in [y+54,y+73,y+91]:doc.line(x+12,liney,x+COL-12,liney,LINE)
  doc.finish()
  doc.start(f'Case study {i}  /  Model responses',title,right='After attempting the case')
  for j,(_,_,_,prompt,answer) in enumerate(ch):
   x=L+j%2*(COL+G);y=110+j//2*218
   doc.card(x,y,COL,206,prompt,answer,label='Model response '+str(j+1),fs=11.5)
  doc.finish()
 doc.start('Readiness gates','Decide when to sit the exam',key='readiness')
 doc.card(L,109,COL,200,'Gate 1 · Explain the fundamentals','Can you explain a transaction lifecycle, authentication and authorisation, networking, database integrity, cloud responsibility, business risk, control design versus operation, audit sampling and strong evidence without reading notes? If not, revisit foundation lessons.',label='Knowledge',accent=True,fs=12.2)
 doc.card(XRIGHT,109,COL,200,'Gate 2 · Apply across domains','Complete the five closed-book checkpoints. Aim for at least 80% overall per checkpoint and at least 4/5 per topic after correction. Revisit any topic below the target and demonstrate with fresh questions or a worked example.',label='Application',accent=True,fs=12.2)
 doc.card(L,325,COL,216,'Gate 3 · Independent cases','For each case, score 0 = missing or unsafe, 1 = partially justified, 2 = sound and evidence-based, for each of four prompts (maximum 8). Aim for at least 6/8 and no zero on a critical decision. Explain the evidence and accountable role.',label='Judgement',accent=True,fs=12.0)
 doc.card(XRIGHT,325,COL,216,'Gate 4 · Timed mixed practice','Use all three 150-item mocks with time constraints. Look for consistent results on unfamiliar cases, including the weakest domain; aim for 80%+ as a Renshi study target. Use ISACA QAE and the Review Manual to corroborate readiness. These scores are not validated pass probabilities.',label='Exam readiness',accent=True,fs=12.0)
 doc.finish()
 doc.start('Personal revision tracker','Turn mistakes into actions',right='Photocopy or annotate')
 doc.ptext(L,100,'Use one row per missed or guessed question. Write the principle in your own words, identify why the incorrect choice was attractive, and schedule a fresh re-test. Repeated recognition of an item is not equivalent to independent understanding.',CW,'I',11.3,14,SECOND)
 y=150;columns=[(L+7,'Item'),(L+85,'Concept / why I missed it'),(L+370,'Correct reasoning / evidence'),(L+665,'Retest')]
 doc.box(L,y,CW,30,MUTE,None,8)
 for x,t in columns:doc.tx(x,y+19,t,'S',10.6)
 y+=32
 for i in range(9):
  doc.line(L,y,R,y)
  for x in [L+80,L+364,L+660]:doc.line(x,y,x,y+39)
  y+=39
 doc.line(L,y,R,y);doc.finish()
 doc.save()
# Study guide: preserve lesson and scenario source content while reflowing into a
# printable landscape lesson composition; all figures use selectable vector text.
inserts={1:'audit',4:'evidence',6:'governance',9:'vendors',10:'projects',12:'release',13:'operations',17:'recovery',18:'backups',20:'access',23:'crypto',25:'response'}
bounds={1:1,6:2,10:3,13:4,20:5}
schedule=[];lp={};qp={};vp={};dp={}
p=5
for k in lessons:
 if k.startswith('f'):lp[k]=p;schedule.append(('lesson',k));p+=1
for i,note in enumerate(notes,1):
 if i in bounds:
  d=bounds[i];dp[d]=p
  for k in lessons:
   if k.startswith('d'+str(d)):lp[k]=p;schedule.append(('lesson',k));p+=1
 if i in inserts:
  vp[inserts[i]]=p;schedule.append(('visual',inserts[i]));p+=1
 qp[i]=p;schedule.append(('note',i));p+=1
KEY=p;p+=7;RECAP=p;p+=1;ASSESS=p;p+=1;MAT=p;p+=5;TASK=p;p+=3;GLOSS=p;p+=3;SOURCE=p;p+=2;RESEARCH=p;p+=1;TOTAL=p-1
def lesson_page(doc,k):
 d,t,lead,steps,rows,example,focus=lessons[k];d=0 if d=='F' else int(d)
 y=doc.start('Foundations' if d==0 else f'Domain {d}  /  Core knowledge',t,right='Learn the concept' if d==0 else f'{WEIGHTS[d]}% of exam',key=k)
 if d and doc.p==dp[d]:doc.bookmark(f'domain-{d}')
 yy=doc.ptext(L,101,lead,CW,'I',11.8,14.7,SECOND)+14
 # Left: core concept rows with generous readable typography; right: concept flow and worked application.
 x2=L+505;w2=R-x2;w1=x2-L-16
 # Flow vertical, described rather than embellished.
 doc.tx(x2,yy+13,'Concept flow','S',13)
 by=yy+25;hh=29
 for j,s in enumerate(steps):
  doc.box(x2,by+j*(hh+8),w2,hh,SURF,LINE,8)
  zz=sp(s,w2-24,'S',11.7)
  for z,ln in enumerate(zz):doc.tx(x2+w2/2,by+j*(hh+8)+(hh-len(zz)*13)/2+11+z*13,ln,'S',11.7,LINK,'c')
  if j:doc.arrow(x2+w2/2,by+j*(hh+8)-8,x2+w2/2,by+j*(hh+8)-1,VIOLET)
 cy=by+4*(hh+8)+4
 # Fit right examples and focus to available space.
 f=11.2
 def ch(text,f):return 35+th(text,w2-28,'I',f,f*1.25)
 while ch(example,f)+ch(focus,f)+10>BOT-cy:
  f-=.15
  if f<9.8:raise ValueError(('Lesson sidebar too dense',k,cy,ch(example,f)+ch(focus,f)))
 eh=ch(example,f);fh=ch(focus,f)
 doc.callout(x2,cy,w2,eh,'Worked example',example,f)
 doc.callout(x2,cy+eh+10,w2,fh,'Exam focus',focus,f,fill='#F1EBFC',accent=LINK)
 doc.tx(L,yy+13,'What to understand','S',13)
 doc.stackrows(L,yy+25,w1,rows,limit=BOT,fs=11.4)
 doc.finish()
def note_page(doc,i):
 n,t,stage,lead,rows,case,stem,opts,ans=notes[i-1]
 doc.start(f'Domain {n}  /  {stage}',t,right=f'{WEIGHTS[n]}% of exam',key=f'core-{i}')
 yy=doc.ptext(L,101,lead,CW,'I',11.5,14.6,SECOND)+12
 x2=L+465;w2=R-x2;w1=x2-L-16
 doc.tx(L,yy+13,rows[0][0]+' / '+rows[0][1] if len(rows[0][0])+len(rows[0][1])<52 else 'Core distinctions and controls','S',12.4,INK,limit=w1)
 doc.stackrows(L,yy+24,w1,rows[1:],limit=BOT,fs=11.1)
 ca=case[1];f=10.6
 h=33+th(ca,w2-28,'I',f)
 doc.callout(x2,yy,w2,h,case[0],ca,f)
 q=dict(code=str(n)+'A1',id=f'Q{i:02}',stem=stem,options=opts)
 doc.qcard(x2,yy+h+10,w2,BOT-yy-h-10,q,False,f'core-answer-{i}',True)
 doc.finish()
def titlevis(doc,key,n,title,lead):
 doc.start(f'Domain {n}  /  Visual review',title,right=f'{WEIGHTS[n]}% of exam',key=key)
 doc.ptext(L,101,lead,CW,'I',11.4,14.4,SECOND)
def vcall(doc,title,body,y=478):
 doc.callout(L,y,CW,BOT-y,title,body,11.3,fill='#F1EBFC')
def visual_page(doc,key):
 D=doc
 if key=='audit':
  titlevis(D,key,1,'From risk to audit conclusion','An engagement uses objectives and evidence to support an independent conclusion. Re-plan when risk changes and escalate material harm promptly.')
  D.diagram(L,142,CW,154,[('Mandate','Authority and scope'),('Risk','Prioritise exposure'),('Criteria','Required outcomes'),('Test','Reliable evidence'),('Evaluate','Compare with criteria'),('Report','Findings and follow-up')],'Engagement dependencies','The audit programme is risk-based; reporting and follow-up remain independent of management.')
  D.box(L,311,COL,151,SURF,LINE);D.tx(L+14,334,'Audit risk model','S',14)
  D.tx(L+COL/2,377,'IR × CR × DR = AR','S',23,LINK,'c');D.ptext(L+14,389,'Illustrative financial-audit model: inherent risk × control risk × detection risk. Higher inherent or control risk implies lower acceptable detection risk.',COL-28,'I',11.1,14.1,SECOND)
  D.card(XRIGHT,311,COL,151,'Respond to weak controls','Reduce planned reliance and increase appropriate substantive work. Audit risk in IS audits need not be modelled numerically. Judge evidence against the objective, scope, period and criteria.',fs=11.1)
  vcall(D,'Exam focus','Objective and risk precede tests. A finding requires criteria, condition, effect, cause where supported, and appropriate communication.')
 elif key=='evidence':
  titlevis(D,key,1,'Evidence direction and sampling','A test must start from a relevant complete population. The direction of testing determines which type of failure the audit can identify.')
  D.box(L,142,COL,179,SURF,LINE);D.tx(L+14,164,'Trace versus vouch','S',14)
  w=(COL-72)/2
  D.box(L+13,182,w,58,WHITE,LINE,8);D.box(L+COL-w-13,182,w,58,WHITE,LINE,8)
  D.tx(L+13+w/2,207,'Source events','S',11.5,INK,'c');D.tx(L+COL-w/2-13,207,'Recorded items','S',11.5,INK,'c')
  D.arrow(L+w+14,192,L+COL-w-15,192);D.tx(L+COL/2,184,'Trace','M',9,LINK,'c')
  D.arrow(L+COL-w-15,230,L+w+14,230);D.tx(L+COL/2,247,'Vouch','M',9,LINK,'c')
  D.ptext(L+13,256,'Trace forward for completeness (missing entries); vouch backward for occurrence and validity (unsupported entries).',COL-26,'I',11,13.7,SECOND)
  D.box(XRIGHT,142,COL,179,SURF,LINE);D.tx(XRIGHT+14,164,'Population → sample → conclusion','S',14)
  for k in range(40):D.dot(XRIGHT+22+(k%8)*12,190+(k//8)*12,3.2,VIOLET if k in [6,15,24,38] else '#D9D9D9')
  D.arrow(XRIGHT+121,215,XRIGHT+153,215)
  for k in range(4):D.dot(XRIGHT+166+(k%2)*15,205+(k//2)*20,5,VIOLET)
  D.arrow(XRIGHT+195,215,XRIGHT+223,215);D.box(XRIGHT+232,187,125,57,WHITE,LINE,8);D.tx(XRIGHT+294,209,'Estimate','S',12,LINK,'c');D.tx(XRIGHT+294,225,'with uncertainty','I',10,SECOND,'c')
  D.ptext(XRIGHT+14,256,'Validate population completeness; choose suitable statistical or nonstatistical methods; interpret deviations and uncertainty.',COL-28,'I',11,13.7,SECOND)
  D.diagram(L,334,CW,128,[('Design','Could it address the risk?'),('Implementation','Has it been put in place?'),('Operation','Did it work over the period?')],'Three different control claims','Control testing evaluates control performance; substantive testing evaluates records, values or outcomes.')
  vcall(D,'Exam focus','A clean sample does not establish a complete population or zero exceptions. Current screenshots do not establish period-wide operation.')
 elif key=='governance':
  titlevis(D,key,2,'Who decides, who performs, who checks?','Governance establishes direction and oversight; management owns execution. Independent audit provides assurance and retains functional access to the governing body.')
  D.box(L,142,COL,320,SURF,LINE);D.tx(L+14,165,'Roles and reporting','S',14)
  D.box(L+70,182,COL-140,55,VIOLET,None,8);D.tx(L+COL/2,202,'Board / audit committee','S',11.7,WHITE,'c');D.tx(L+COL/2,220,'Oversight and risk appetite','I',10.2,WHITE,'c')
  D.arrow(L+COL/2,237,L+COL/2,250);D.box(L+70,252,COL-140,54,WHITE,LINE,8);D.tx(L+COL/2,272,'Executive management','S',11.7,INK,'c');D.tx(L+COL/2,289,'Resource and execution decisions','I',10,SECOND,'c')
  width=(COL-40)/3
  for j,(a,b) in enumerate([('1st line','Business and IT operate and own risk.'),('2nd line','Risk and compliance advise and monitor.'),('3rd line','Internal audit gives independent assurance.')]):
   x=L+10+j*(width+10);D.box(x,334,width,90,WHITE,LINE,8);D.tx(x+width/2,353,a,'S',11,LINK,'c');D.ptext(x+8,361,b,width-16,'I',9.5,12.5,SECOND)
   if j<2:D.arrow(L+COL/2,308,x+width/2,330)
   else:D.arrow(x+width/2,331,L+COL-43,228,PINK)
  D.card(XRIGHT,142,COL,145,'Risk within delegated tolerance','An authorised owner makes a documented decision within their authority. Assess and monitor residual exposure and the treatment chosen.',label='Decision path',fs=11.5)
  D.card(XRIGHT,302,COL,160,'Risk exceeds tolerance','Escalate the exposure and options to the authorised governance level. Audit evaluates and recommends; it does not accept the risk or operate the control.',label='Escalation path',fs=11.5)
  vcall(D,'Exam focus','Choose the role with authority; connect IT priorities to business objectives, responsibilities, risk appetite and measurable outcomes.')
 elif key=='vendors':
  titlevis(D,key,2,'Provider assurance and data responsibility','An assurance report supports only its stated scope, criteria, period and covered services. The customer retains its own responsibilities.')
  D.card(L,142,COL,105,'SOC 1','Controls relevant to user entities’ financial reporting. Consider whether it relates to the actual service.',fs=11.2)
  D.card(XRIGHT,142,COL,105,'SOC 2','Controls against applicable trust services criteria. Check service, criteria, scope and exceptions.',fs=11.2)
  D.box(L,260,COL,202,SURF,LINE);D.tx(L+14,282,'Type 1 versus Type 2','S',14)
  D.line(L+22,332,L+COL-22,332);D.dot(L+COL-54,332,5,VIOLET);D.tx(L+22,314,'Type 1: design as of a date','M',11,INK)
  D.rect(L+22,358,COL-47,17,VIOLET);D.tx(L+COL/2,371,'Type 2: design + operation over period','M',9.8,WHITE,'c')
  D.ptext(L+14,387,'Review complementary customer controls, excluded subservice organisations, report exceptions and any period gap.',COL-28,'I',11,14,SECOND)
  D.card(XRIGHT,260,COL,202,'Ownership and lifecycle','Data owner sets sensitivity, purpose and access decisions; steward governs quality and definitions; custodian implements handling. Collect only what is justified; govern use and sharing; enforce retention, holds and secure disposal.',label='Data governance',fs=11.7)
  vcall(D,'Exam focus','Use suitable supplier due diligence, measurable contract commitments, assurance access and exit plans. Do not rely on certificates outside scope.')
 elif key=='projects':
  titlevis(D,key,3,'Project value and the critical path','Technology delivery succeeds when approved business needs and risks are addressed. Acquisition choices, requirements, acceptance and review matter regardless of methodology.')
  D.diagram(L,142,CW,141,[('Business case','Value and feasibility'),('Requirements','Acceptance criteria'),('Design','Control architecture'),('Build + test','Traceable changes'),('Release','UAT and rollback'),('Review','Actual benefits')],'Controlled project lifecycle','Agile iterates requirements, design and build. Acceptance, traceability and accountable decisions still apply.')
  D.box(L,296,COL,166,SURF,LINE);D.tx(L+14,318,'Critical path example','S',14)
  base=L+15;Y=341;D.box(base,Y,64,43,WHITE,LINE,8);D.tx(base+32,Y+26,'Start','M',11,INK,'c')
  D.box(base+98,Y-9,68,46,WHITE,VIOLET,8);D.tx(base+132,Y+19,'A · 3d','S',11,LINK,'c')
  D.box(base+188,Y-9,68,46,WHITE,VIOLET,8);D.tx(base+222,Y+19,'B · 4d','S',11,LINK,'c')
  D.box(base+98,Y+55,158,36,WHITE,LINE,8);D.tx(base+177,Y+78,'C · 5d','M',11,INK,'c')
  D.box(base+280,Y,64,43,WHITE,LINE,8);D.tx(base+312,Y+26,'Finish','M',11,INK,'c')
  D.arrow(base+64,Y+15,base+97,Y+11);D.arrow(base+166,Y+11,base+187,Y+11);D.arrow(base+256,Y+11,base+279,Y+15)
  D.arrow(base+64,Y+32,base+97,Y+72,SECOND);D.arrow(base+256,Y+72,base+279,Y+32,SECOND)
  D.tx(L+14,449,'Critical A+B = 7 days; C float = 2 days.','M',10.6,LINK)
  D.card(XRIGHT,296,COL,166,'Value and release','Compare alternatives, total lifecycle cost, measurable benefits and risk. Business owners define requirements and accept fitness. Review realised benefits after stabilisation; a PIR never substitutes for pre-release assurance.',fs=11.3)
  vcall(D,'Exam focus','Assess feasibility and risk before committing. Escalate material scope changes and test business fitness before authorised release.')
 elif key=='release':
  titlevis(D,key,3,'Testing levels and conversion reconciliation','Component readiness does not prove business acceptance. Migration requires record-level evidence, not only successful job completion or aggregate totals.')
  D.box(L,142,COL,320,SURF,LINE);D.tx(L+14,166,'Testing objectives','S',14)
  D.textrows(L+12,183,COL-24,[('Unit','Individual functions or calculations.'),('Integration','Interactions between components.'),('System','End-to-end technical requirements.'),('UAT','Business users establish fitness against approved requirements.'),('Regression','Existing functionality still behaves correctly after changes.')],limit=449,fs=12)
  D.box(XRIGHT,142,COL,320,SURF,LINE);D.tx(XRIGHT+14,166,'Data conversion: same total, wrong values','S',14)
  tw=(COL-46)/2
  for j,(name,vals) in enumerate([('Source',[500,700,300]),('Target',[700,500,300])]):
   x=XRIGHT+13+j*(tw+20);D.tx(x,196,name,'S',12,LINK)
   for k,(ident,val) in enumerate(zip(['A01','B02','C03'],vals)):
    yy=209+k*32
    D.box(x,yy,tw,29,WHITE,LINE,6);D.tx(x+8,yy+19,ident,'M',10.8);D.tx(x+tw-7,yy+19,f'${val}','M',10.8,INK,'r')
   D.tx(x,325,'Total $1,500','S',11.5)
  D.ptext(XRIGHT+14,349,'Counts = 3; totals = $1,500. A01 and B02 are swapped. Test identifiers and corresponding key fields against mapping rules, then resolve exceptions.',COL-28,'I',11.3,14.4,SECOND)
  vcall(D,'Exam focus','Prove approved artefact identity, user acceptance, controlled cutover, recoverability and actual source-to-target reconciliation.')
 elif key=='operations':
  titlevis(D,key,4,'Trace the production service','Business service availability depends on all relevant components. Green metrics at one layer cannot establish successful processing end to end.')
  D.diagram(L,142,CW,128,[('Customer','Order request'),('Web application','Input validation'),('Database','Committed order'),('Processor','Payment confirmation')],'A simplified transaction architecture','Network, DNS, identity, certificates, scheduler, time, power and storage may be shared dependencies.')
  D.diagram(L,284,CW,128,[('Incident','Restore the service'),('Problem','Investigate underlying cause'),('Change','Approve, test and verify the fix')],'Operations management responsibilities','Activities can overlap; urgent changes require authorised procedures and retrospective review.')
  vcall(D,'Exam focus','For missing production changes, start with actual deployment records and trace to approved change tickets. For availability, measure end-to-end business transactions in the agreed service window.',y=430)
 elif key=='recovery':
  titlevis(D,key,4,'Two recovery clocks and a business limit','Business impact analysis establishes recovery needs before selecting facilities, backup strategies and tests. This timeline distinguishes data loss, technical restoration and business recovery.')
  D.diagram(L,140,CW,122,[('Critical process','Impact over time'),('Business limits','MTD, RTO and RPO'),('Recovery strategy','Dependencies, data and capacity')],'Business impact analysis','Set measurable targets with business owners. Confirm the agreed service scope of RTO.')
  D.box(L,276,CW,190,SURF,LINE);D.tx(L+15,299,'Example: failure at 14:00','S',14)
  xa=L+54;xb=R-53;P=lambda m:xa+(xb-xa)*m/125
  yy=378;D.line(xa,yy,xb,yy,INK,1.3)
  points=[(0,'13:40','Recoverable point'),(20,'14:00','Disruption'),(90,'15:10','IT restored'),(125,'15:45','Business resumed')]
  for m,t,s in points:
   D.dot(P(m),yy,5,VIOLET);D.tx(P(m),yy+18,t,'S',11,INK,'c');D.tx(P(m),yy+33,s,'I',9.3,SECOND,'c')
  for a,b,y,lab,co in [(0,20,339,'20 min data gap',PINK),(20,90,339,'70 min IT downtime',VIOLET),(90,125,359,'35 min validation',MAG)]:
   D.line(P(a),y,P(b),y,co,2);D.line(P(a),y-4,P(a),y+4,co,1.5);D.line(P(b),y-4,P(b),y+4,co,1.5);D.tx((P(a)+P(b))/2,y-7,lab,'M',10.4,INK,'c')
  for j,(a,b,col) in enumerate([('RPO: 15 min','20 min missed',RED),('Technical RTO: 90 min','70 min met',GREEN),('MTD: 120 min','105 min within limit',GREEN)]):
   x=L+12+j*(CW-24)/3;D.tx(x+8,433,a,'S',11.7);D.tx(x+8,450,b,'M',10.6,col)
  vcall(D,'Exam focus','RPO looks backward to recoverable data. RTO looks forward to agreed restoration. Business tolerance includes required verification and workaround recovery.')
 elif key=='backups':
  titlevis(D,key,4,'Backup chains and recovery tests','Replication and RAID improve redundancy but can reproduce corruption. Restore independent, protected recovery copies and validate usable business data.')
  D.diagram(L,142,CW,127,[('Sunday full','Baseline'),('Mon inc','Since Sunday'),('Tue inc','Since Monday'),('Wed inc','Since Tuesday'),('Thu inc','Since Wednesday')],'Incremental chain: restore full plus every required increment','An incomplete intermediate incremental may make a later point unrecoverable.')
  D.diagram(L,282,CW,127,[('Sunday full','Baseline'),('Monday diff','Since full'),('Tuesday diff','Since full'),('Wednesday diff','Since full'),('Thursday diff','Since full')],'Differential chain: restore full plus latest applicable differential','Restoration for Thursday uses Sunday’s full and Thursday’s differential, not every intervening differential.')
  vcall(D,'Exam focus','Walkthrough and tabletop examine plans and decisions; a parallel or interruption exercise demonstrates operational recovery with different risk. Verify keys, dependencies, data integrity and recovery times.',y=428)
 elif key=='access':
  titlevis(D,key,5,'Identity, permissions and cloud responsibility','A user can be authenticated and still have inappropriate entitlements. Effective permissions include inherited roles, direct grants, sessions and local or federated identities.')
  D.diagram(L,142,CW,125,[('Identify','Claim identity'),('Authenticate','Prove identity'),('Authorise','Permission for actions'),('Account','Attribute activity')],'Identity control properties','Multiple secrets from one factor category are not MFA; verify separate factors and real enforcement.')
  D.box(L,282,COL,181,SURF,LINE);D.tx(L+14,305,'Segregation of duties','S',14)
  for j,a in enumerate(['Creator','Approver','Releaser']):
   x=L+12+j*(COL-24)/3;w=(COL-24)/3-7;D.box(x,325,w,51,WHITE,LINE,8);D.tx(x+w/2,355,a,'S',11.4,LINK,'c')
   if j:D.arrow(x-6,350,x-1,350)
  D.ptext(L+14,389,'No single person should control incompatible steps without an effective independent compensating control. Review roles after employee movement.',COL-28,'I',11.2,14,SECOND)
  D.box(XRIGHT,282,COL,181,SURF,LINE);D.tx(XRIGHT+14,305,'Typical cloud responsibilities','S',14)
  for j,(mode,vals) in enumerate([('IaaS',[True,True,True,False]),('PaaS',[True,True,False,False]),('SaaS',[True,False,False,False])]):
   x=XRIGHT+10+j*(COL-20)/3;ww=(COL-20)/3-5;D.tx(x+ww/2,325,mode,'S',10.9,INK,'c')
   for k,(label,b) in enumerate(zip(['Data / access','Application','OS / runtime','Infrastructure'],vals)):
    yy=333+k*24;D.rect(x,yy,ww,22,VIOLET if b else '#E3E3E3');D.tx(x+ww/2,yy+15,label,'M',9.1,WHITE if b else INK,'c')
  D.tx(XRIGHT+13,446,'Violet: customer · Grey: provider (typical)','M',10,SECOND)
  vcall(D,'Exam focus','The contract and actual environment determine responsibility. Verify tenant sharing, keys, administrative access, logs, sessions and revocation.')
 elif key=='crypto':
  titlevis(D,key,5,'Cryptography: key direction and certificate trust','Start from the required security property. Confidentiality (secrecy), integrity and origin (authenticity) are distinct; hashing alone does not prove identity.')
  D.diagram(L,140,CW,121,[('Sender','Plaintext'),('Encrypt','Recipient public key'),('Ciphertext','Transmit or store'),('Decrypt','Recipient private key')],'Confidentiality: recipient’s key pair','Hybrid systems usually encrypt bulk data symmetrically and establish or protect the session key asymmetrically.')
  D.diagram(L,273,CW,121,[('Document','Original content'),('Sign','Signer private key'),('Signed data','Content and signature'),('Verify','Signer public key')],'Integrity and origin: signer’s key pair','A signature supports origin and integrity only when the verification key is trusted and signing custody is appropriate.')
  D.diagram(L,406,CW,145,[('Applicant','Identity and key'),('RA','Validates identity'),('CA','Issues certificate'),('Relying party','Checks chain and identity')],'Public key infrastructure','Check intended use, certificate validity, chain, hostname or intended identity, and revocation status. A hash needs a trusted reference; a MAC uses a shared secret.')
 elif key=='response':
  titlevis(D,key,5,'From detection to verified recovery','Security monitoring is a source-to-case process. Incident response needs coordinated authorised action, preservation of evidence where feasible, and validation of restored services.')
  D.diagram(L,142,CW,127,[('Source','Generate event'),('Collect','Parse and correlate'),('Alert','Route and prioritise'),('Case','Analyst acts')],'Detection pipeline','A silent dashboard can mean absent telemetry, failed correlation, routing problems or genuinely quiet systems.')
  D.diagram(L,282,CW,127,[('Assess','Validate and escalate'),('Contain','Limit harm safely'),('Eradicate','Remove compromise'),('Recover','Validate and monitor')],'Incident response and improvement','Preparation, investigation, notifications and lessons span incident response; use authorised roles.')
  D.card(L,423,COL,129,'Integrity of bytes','Compare a working copy with a trusted acquisition digest. Protect originals and analyse verified copies.',fs=11.2)
  D.card(XRIGHT,423,COL,129,'Chain of custody','Record each holder, transfer, time, purpose and secure location. A matching digest does not reconstruct a missing custody record.',fs=11.2)
 else:raise ValueError(key)
 D.finish()
def guide_index(D):
 D.start('Learning sequence','Find your way through the guide',key='roadmap')
 y=118
 roadmap=[('Foundations','Six beginner lessons','f1',lp['f1'],lp['f6'])]
 for d in range(1,6):
  roadmap.append((f'Domain {d} · {WEIGHTS[d]}%',DOM[d],f'domain-{d}',dp[d],(dp[d+1]-1) if d<5 else KEY-1))
 for name,desc,k,a,b in roadmap:
  D.line(L,y,R,y)
  D.tx(L+4,y+19,name,'S',12,LINK);D.tx(L+195,y+19,desc,'I',11.7,INK);D.tx(R-5,y+19,f'{a:02}-{b:02}','M',10.5,SECOND,'r');D.link(L,y,CW,31,k);y+=34
 y+=10
 D.tx(L,y+17,'Review and reference','S',16);y+=31
 for name,desc,k,pg in [('Core scenario solutions','26 answer explanations','core-answers',KEY),('Quick revision','High-yield distinctions','recap',RECAP),('Exam-design mapping','Published topics and tasks','assessment',ASSESS),('Glossary','Acronyms and core technical terminology','glossary',GLOSS),('Sources and research','Official reference and public candidate reflections','sources',SOURCE)]:
  D.line(L,y,R,y);D.tx(L+4,y+18,name,'S',11.5,LINK);D.tx(L+195,y+18,desc,'I',11,SECOND);D.tx(R-5,y+18,str(pg),'M',10.6,SECOND,'r');D.link(L,y,CW,29,k);y+=30
 D.finish()
def learning_plan(D):
 D.start('Learning path','Eight weeks from foundation to revision',key='plan')
 phases=[('Week 1','Technical and audit foundations','Explain requests, applications, databases, networks, cloud, identity and audit evidence from the ground up.'),('Weeks 2-3','Audit and governance','Learn planning, evidence, sampling, controls and governance responsibilities; complete Domains 1 and 2.'),('Week 4','Acquisition and implementation','Explain investment value, development methods, testing, migration and business acceptance.'),('Weeks 5-6','Operations and resilience','Study service dependencies, processing, change, incidents, RPO/RTO, backups and business continuity.'),('Week 7','Information protection','Practise identity, network segmentation, cryptography, cloud, detection, incident response and handling evidence.'),('Week 8+','Mixed practice and readiness','Complete diagnostic gap closure, the five domain checkpoints, extended cases and three fresh timed mocks. Extend if needed.')]
 for j,(a,b,desc) in enumerate(phases):
  x=L+j%2*(COL+G);y=110+j//2*144
  D.card(x,y,COL,135,b,desc,label=a,accent=True,fs=11.6)
 D.finish()
def priorities(D):
 D.start('Exam priorities','Learn every domain; weight your revision',key='priorities')
 D.ptext(L,100,'The domain percentages come from the official ISACA blueprint. Public candidate reflections inform the clusters below, not the frequency of confidential exam topics. Domain 4 and Domain 5 together account for 52% of the exam.',CW,'I',11.5,14.4,SECOND)
 y=150
 for d,(title,body) in enumerate([
 ('Audit judgement and evidence','Independent audit, role boundaries, risk-based planning, test direction, sample validity, evidence reliability, findings and escalation.'),
 ('Governance and accountability','Business strategy, risk ownership and acceptance, legal/privacy requirements, architecture, classification and provider assurances.'),
 ('Value, testing and migration','Business case, traceability, acceptance, secure releases, data conversion, reconciliation and post-implementation review.'),
 ('Continuity and production operations','BIA, RTO/RPO, backup chains, realistic recovery, incident vs problem vs change, service monitoring and infrastructure dependencies.'),
 ('Identity, cryptography and response','Effective access, trust boundaries, recipient/signer key direction, shared cloud duties, control testing, detection and forensic custody.')],1):
  D.line(L,y,R,y);D.dot(L+8,y+13,4,CHART[d-1]);D.tx(L+21,y+18,title,'S',12.2,LINK)
  D.ptext(L+21,y+25,body,CW-170,'I',10.9,13.2,SECOND)
  D.rect(R-128,y+7,68,10,MUTE);D.rect(R-128,y+7,68*WEIGHTS[d]/26,10,CHART[d-1]);D.tx(R-4,y+17,f'{WEIGHTS[d]}%','M',11.2,INK,'r');D.link(L,y,CW,57,f'domain-{d}')
  y+=58
 D.callout(L,454,CW,85,'How the package fits together','Start with the readiness diagnostic. Read the guide, attempt core questions, use the 540-item practice bank, then the six extended cases and three separate timed mock exams. Consult official Review Manual and QAE for exam-aligned validation.',11.1)
 D.finish()
def guide_answers(D):
 wrong={int(r[0]):r[1:] for r in read('core_wrong.tsv')}
 qs=[]
 for i,note in enumerate(notes,1):
  n,t,stage,lead,rows,case,stem,opts,ans=note
  correct='ABCD'.index(ans[0]);why=list(wrong[i]);why.insert(correct,ans[1])
  qs.append(dict(code=f'{n} / Core',id=f'Q{i:02}',stem=stem,options=opts,correct=correct,why=why))
 for j,ch in enumerate(page_chunks(qs)):
  D.start('Core scenario solutions',f'{ch[0]["id"]} - {ch[-1]["id"]}',key='core-answers' if j==0 else None)
  for q in ch: D.bookmark('core-answer-'+str(int(q['id'][1:])))
  four_grid(D,ch,'a',keys={q['id']:'core-'+str(int(q['id'][1:])) for q in ch})
  D.finish()
recaps=[
 ('Advice vs ownership','Audit advises and assesses. Management implements and approves. Only authorised governance accepts residual risk.',1),
 ('Completeness vs occurrence','Trace from independent events to records for omissions; vouch from recorded transactions to supporting events.',3),
 ('Design vs operation','Policy is intent; implementation is presence; operating evidence demonstrates performance across the relevant period.',4),
 ('Population vs sample','Validate the population before selecting a sample; clean results do not prove zero deviations.',4),
 ('Supplier report vs coverage','Review criteria, scope, opinion, period, exceptions, subservices and customer controls.',9),
 ('Delivery vs realised benefits','User acceptance before deployment; post-implementation review measures actual value afterwards.',12),
 ('Incident vs problem vs change','Restore service; investigate cause; authorise and validate permanent fixes.',14),
 ('RPO vs RTO','RPO measures the data gap; RTO measures elapsed restoration. Include dependencies and business validation.',17),
 ('Backup vs redundancy','Mirroring replicates logical damage; maintain independent tested historical copies with keys.',18),
 ('Tabletop vs recovery exercise','Decisions and discussions differ from actual timed recovery and reconciled transactions.',19),
 ('Identity vs access','Authentication verifies identity; authorisation controls permitted actions; accountability links actions to identity.',20),
 ('Signature vs secrecy','Encrypt for intended recipient; verify signatures with trusted signer public key. Hashing and custody differ.',23)]
def recap_page(D):
 D.start('Quick reference','Last-week decision rules',key='recap')
 for j,(t,b,q) in enumerate(recaps):
  x=L+j%2*(COL+G);y=110+(j//2)*73
  D.box(x,y,COL,65,SURF,LINE,8);D.tx(x+10,y+16,t,'S',11.3,LINK);D.ptext(x+10,y+22,b,COL-20,'I',10.3,13,SECOND);D.link(x,y,COL,65,f'core-{q}')
 D.finish()
def assess_page(D):
 D.start('Exam design review','Published curriculum coverage and limits',key='assessment')
 D.ptext(L,100,'This course preserves and reflows the expanded beginner guide. The editorial rubric compares its original 45-page baseline with the previous 106-page revision and maintained landscape coverage. It measures topic depth, not exam difficulty or probability of passing.',CW,'I',11.5,14.2,SECOND)
 for j,(a,b) in enumerate([('60 / 60','Published knowledge areas'),('43 / 43','Published task outcomes'),('1,046','MCQs across all volumes')]):
  x=L+j*(CW+16)/3;w=(CW-32)/3
  D.box(x,151,w,82,SURF,LINE);D.tx(x+14,182,a,'S',25,LINK);D.tx(x+14,209,b,'M',10.6,SECOND)
 y=247
 D.tx(L,y+16,'Editorial depth rubric','S',15.8)
 D.ptext(L,y+23,'0 = absent; 1 = mentioned or assumes background; 2 = explained and connected to audit decisions with a worked example or applied question. The 45-page baseline scored 100/120 (83.3% unweighted; 83.0% exam-weighted). The expanded guide reached 120/120 by this rubric.',CW,'I',11,14,SECOND)
 vals=[(sum(int(r[2]) for r in cov if int(r[0][0])==d),2*sum(int(r[0][0])==d for r in cov)) for d in range(1,6)]
 yy=319
 for d,(a,b) in enumerate(vals,1):
  D.line(L,yy,R,yy);D.tx(L+4,yy+16,f'Domain {d}  {DOM[d]}','M',11,INK,limit=350)
  D.tx(L+392,yy+16,f'{a}/{b} baseline','M',10.5,SECOND)
  D.rect(L+488,yy+6,110,12,MUTE);D.rect(L+488,yy+6,110*a/b,12,CHART[d-1])
  D.tx(R-4,yy+16,f'{b}/{b} revised depth','S',10.5,LINK,'r');D.link(L,yy,CW,27,f'map-{d}');yy+=26
 D.callout(L,465,CW,78,'Independent assessment','The 1,046 items include 26 core questions, 540 domain questions, a 30-item diagnostic and 450 mock questions. The new questions are case-family based and are not independently validated, psychometrically calibrated or endorsed by ISACA.',10.8)
 D.finish()
def matrix_pages(D):
 bmap=collections.defaultdict(list)
 for q in bank:bmap[q['code']].append(q['id'])
 for d in range(1,6):
  D.start(f'Published knowledge areas / Domain {d}',DOM[d],key=f'map-{d}')
  D.ptext(L,100,'Topic labels paraphrase the published content outline. Each row documents the prior 45-page depth and rationale, plus the updated lesson and nine related practice item IDs (four drill items and five checkpoint items).',CW,'I',10.7,13.4,SECOND)
  entries=[r for r in cov if int(r[0][0])==d]
  y=145;D.box(L,y,CW,27,MUTE,None,8)
  for x,s in [(L+4,'Knowledge area'),(L+218,'Baseline depth / rationale'),(L+535,'Study page'),(L+630,'Practice bank IDs')]:D.tx(x,y+17,s,'S',10.5)
  y+=29;h=min(35,(550-y)/len(entries))
  for code,topic,rating,old,k,why in entries:
   D.line(L,y,R,y)
   D.tx(L+3,y+13,code,'M',9.3,LINK);D.ptext(L+45,y+2,topic,170,'S',9.7,10.85,INK)
   D.ptext(L+218,y+2,f'{rating}/2, old pp. {old}. {why}',306,'I',9.35,10.65,SECOND)
   D.tx(L+535,y+13,f'p. {lp[k]}  ·  2/2','M',9.8,LINK);D.link(L+533,y,90,h,k)
   ids=bmap[code]
   # compact distinct practice IDs (ordered; the checkpoint is shuffled).
   D.tx(L+630,y+9,f'{ids[0]}-{ids[3][1:]}','M',8.8,SECOND)
   D.tx(L+630,y+19,'P '+', '.join(q[1:] for q in ids[4:]),'M',8.8,SECOND,limit=143)
   y+=h
  D.finish()
def task_pages(D):
 for j,ch in enumerate([tasks[i:i+15] for i in range(0,43,15)]):
  D.start('Published job-practice tasks',f'Learning outcome map {j+1} of 3',key='tasks' if j==0 else None)
  D.ptext(L,100,'Task statements are condensed and linked to learning references. Mapping supports instructional coverage; it is not proof of job competence or an official pass prediction.',CW,'I',11,14,SECOND)
  y=141
  for no,obj,refs,orig in ch:
   D.line(L,y,R,y);D.tx(L+4,y+17,no.zfill(2),'M',10,LINK);D.ptext(L+35,y+4,obj,370,'S',10.7,12.5,INK)
   links=[]
   for ref in refs.split(','):
    if ref in lp:links.append((f'Lesson p. {lp[ref]}',ref))
    else:
     # Refer to the practice-bank topic code rather than legacy item page.
     links.append((f'Practice {ref}',None))
   if int(orig):links.append((f'Core p. {qp[int(orig)]}',f'core-{orig}'))
   for k,(label,target) in enumerate(links):
    x=L+410+k*90;D.tx(x,y+17,label,'M',9.3,LINK if target else SECOND,limit=86)
    if target:D.link(x,y,88,26,target)
   y+=27
  D.line(L,y,R,y);D.finish()
def glossary_pages(D):
 terms=read('glossary.txt')
 for j,ch in enumerate([terms[:22],terms[22:44],terms[44:]]):
  D.start('Study glossary',f'Key terminology {j+1} of 3',key='glossary' if j==0 else None)
  left=ch[:11];right=ch[11:]
  for x,part in [(L,left),(XRIGHT,right)]:
   D.textrows(x,110,COL,part,limit=BOT,fs=11.0,padding=7)
  D.finish()
def source_pages(D):
 groups=[
 ('Official exam and professional practice',[
 ('ISACA CISA exam content outline','https://www.isaca.org/credentialing/cisa/cisa-exam-content-outline'),
 ('ISACA candidate guides','https://www.isaca.org/credentialing/exam-candidate-guides'),
 ('ISACA exam score guidance','https://support.isaca.org/s/article/Exams-How-is-my-Certification-exam-scored-brief-version'),
 ('ISACA Code of Professional Ethics','https://www.isaca.org/code-of-professional-ethics'),
 ('ISACA IT Audit Framework (ITAF)','https://www.isaca.org/store2/product/WITAF-C'),
 ('ISACA glossary','https://www.isaca.org/resources/glossary'),
 ('ISACA official CISA practice quiz','https://www.isaca.org/credentialing/cisa/cisa-practice-quiz'),
 ('CISA certification requirements','https://www.isaca.org/credentialing/cisa/get-cisa-certified')]),
 ('Audit, governance and development',[('IIA Global Internal Audit Standards','https://www.theiia.org/en/standards/2024-standards/global-internal-audit-standards/'),('PCAOB AS 2315 Audit Sampling','https://pcaobus.org/oversight/standards/auditing-standards/details/AS2315'),('ISACA COBIT','https://www.isaca.org/resources/cobit'),('AICPA & CIMA SOC service reports','https://www.aicpa-cima.com/resources/landing/system-and-organization-controls-soc-suite-of-services'),('NIST SP 800-218 Secure Software Development Framework','https://csrc.nist.gov/pubs/sp/800/218/final')]),
 ('Operations, resilience and protection',[
 ('NIST SP 800-34 Rev 1 Contingency Planning','https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final'),
 ('NIST SP 800-53 Rev 5 Controls','https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final'),
 ('NIST Cybersecurity Framework 2.0','https://www.nist.gov/cyberframework'),
 ('ISO/IEC 27001:2022 ISMS','https://www.iso.org/standard/27001'),
 ('NIST SP 800-63B-4 Authentication','https://csrc.nist.gov/pubs/sp/800/63/b/4/final'),
 ('NIST SP 800-61 Rev 3 Incident Response','https://csrc.nist.gov/pubs/sp/800/61/r3/final'),
 ('NIST SP 800-86 Forensic Techniques','https://csrc.nist.gov/pubs/sp/800/86/final'),
 ('NIST SP 800-145 Cloud Definition','https://csrc.nist.gov/pubs/sp/800/145/final')])]
 D.start('Sources and scope','Official and authoritative references',key='sources')
 for x,(name,rows) in zip((L,XRIGHT),groups[:2]):
  D.tx(x,119,name,'S',13.7,limit=COL)
  y=135
  for s,u in rows:
   D.line(x,y,x+COL,y);D.ptext(x+6,y+7,s,COL-32,'M',11.2,14,LINK);D.tx(x+COL-6,y+18,'↗','M',12,LINK,'r');D.ext(x,y,COL,39,u);y+=40
 D.callout(XRIGHT,368,COL,170,'Certification and preparation','The official exam is 150 questions over four hours. Passing is reported using a scaled score of 450 on a 200-800 scale (not 56.25% raw). The exam and certification are separate: consult ISACA for experience and application requirements. Use the official manual and QAE to corroborate concepts and practise exam-aligned questions.',11.1)
 D.finish()
 D.start('Sources and scope','Operations, security and supporting reading')
 name,rows=groups[2];y=113
 for s,u in rows:
  D.line(L,y,R,y);D.tx(L+4,y+19,s,'M',11.4,LINK);D.tx(R-4,y+19,'Open reference','M',10.3,LINK,'r');D.ext(L,y,CW,32,u);y+=34
 D.callout(L,409,CW,126,'Independent study material','The current public outline informs coverage, not confidential exam items. The source references explain underlying practice and concepts. Renshi is an independent learning provider and does not claim ISACA endorsement, affiliation or official question content. Learning thresholds are editorial recommendations rather than official cut scores.',11.4)
 D.finish()
 D.start('Candidate research','What preparation experience suggests',key='research')
 sources=[
 ('Official outline and study advice','Perform risk-based scenario practice; learn why alternatives are weaker. Study all five domains and allocate time based on actual gaps.','https://www.isaca.org/credentialing/cisa/cisa-exam-content-outline'),
 ('Candidate accounts: concepts and high-yield clusters','Several candidates highlighted certificate trust, business continuity, impact analysis, recovery and business alignment; these accounts are individual experiences, not a subtopic frequency forecast.','https://www.reddit.com/r/CISA/comments/1wgxwlp/passed_cisa/'),
 ('Candidate accounts: judgement','Candidates described the difficulty of choosing between defensible alternatives. Practise interpreting the role, timing, control objective and evidence rather than memorising answers.','https://www.reddit.com/r/CISA/comments/1s2fhhz/just_passed_cisa_my_study_recap_and_experience/'),
 ('Retake reflections','Recognition of previously seen questions is a weak measure of transferable knowledge. Close knowledge gaps with unfamiliar questions and independent reasoning.','https://www.reddit.com/r/CISA/comments/1o7bri7/passed_cisa_second_time_around/')]
 for j,(t,b,u) in enumerate(sources):
  x=L+j%2*(COL+G);y=111+(j//2)*157
  D.card(x,y,COL,146,t,b,label='Official' if j==0 else 'Anecdote',accent=True,fs=11.4)
  D.ext(x,y,COL,146,u)
 D.callout(L,436,CW,110,'Official resources before sitting','Use ISACA’s Review Manual and QAE together. The free practice quiz provides a style example. Public discussions do not reveal reliable item frequencies. Never use exam dumps or recalled confidential questions; all exercises in this package are original or independent scenario-family adaptations.',11.3)
 D.finish()
def build_guide():
 D=Doc('CISA-Exam-Cram','CISA study guide',TOTAL)
 D.nav=[('Contents','contents'),('Roadmap','roadmap'),('Answers','core-answers'),('Review','recap'),('Coverage','assessment'),('Sources','sources')]
 D.cover('CISA exam cram','Beginner-to-exam study guide','Learn information systems and auditing from first principles through all five CISA domains. Use the companion practice bank, readiness workbook and mock exam volumes to work toward exam readiness. This is independent preparation, not an ISACA-endorsed resource.',[('150','official exam items'),('4 hr','official time limit'),('60','knowledge areas'),('1,046','package MCQs')],[('Learning roadmap','Navigate foundations and domains','roadmap'),('Eight-week learning path','Suggested sequence for new learners','plan'),('Exam priorities','Blueprint weights and applied focus','priorities'),('Exam-design review','Coverage and readiness limits','assessment'),('Glossary and sources','Technical terminology + official reference','glossary')])
 guide_index(D);learning_plan(D);priorities(D)
 for typ,k in schedule:
  if typ=='lesson':lesson_page(D,k)
  elif typ=='note':note_page(D,k)
  else:visual_page(D,k)
 guide_answers(D);recap_page(D);assess_page(D);matrix_pages(D);task_pages(D);glossary_pages(D);source_pages(D);D.save()
 print('Guide',TOTAL,'domain pages',dp,'answer',KEY,'coverage',ASSESS,'glossary',GLOSS,'sources',SOURCE)
if __name__=='__main__':
 build_guide();build_bank();build_mocks();build_mock_solutions();build_workbook()
