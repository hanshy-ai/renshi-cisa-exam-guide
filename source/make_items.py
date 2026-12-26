import random, re, hashlib, json
from collections import defaultdict, Counter
rng=random.Random(82401)
def read(path):
 return [line.strip().split('|') for line in open(path) if line.strip() and not line.startswith('#')]
coverage=read('coverage.txt')
names={r[0]:r[1] for r in coverage}
cases=defaultdict(list)
for row in read('scenarios.tsv'):
 code,goal,scenario,risk,response,evidence=row
 cases[code].append(dict(code=code,goal=goal,scenario=scenario,risk=risk,response=response,evidence=evidence))
assert list(cases)==list(names) and all(len(v)==5 for v in cases.values())
for code,rs in cases.items():
 for i,r in enumerate(rs):r['family']=f'{code}-{i+1}'
def lc(s):
 return s[:1].lower()+s[1:] if len(s)>0 and not s[:2].isupper() else s
def words(s):
 return set(re.findall(r'[a-z]{4,}',s.lower()))-{'appropriate','approved','authorised','control','records','evidence','management','should','required','documented','verify','process','business','audit','risk','assess'}
def generated(r,mode,group):
 code=r['code'];alt=[x for x in cases[code] if x is not r]
 # Favor close, same-subtopic distractors; exclude the most lexically like the correct if nearly duplicate.
 sims=lambda x:len(words(x[mode])&words(r[mode]))/max(1,len(words(x[mode])|words(r[mode])))
 alt.sort(key=sims,reverse=True)
 if sims(alt[0])>.46:alt=alt[1:]
 else:alt=alt[:3]
 assert len(alt)==3
 q=r['scenario']
 if mode=='risk':
  stem=q+' Which risk should concern the auditor MOST directly?'
  why=r['risk']+' '+r['response']+' This is the control objective: '+lc(r['goal'])+'.'
 elif mode=='response':
  stem=q+' Which recommendation is MOST appropriate?'
  why=r['risk']+' The recommendation addresses this risk directly. Verify effectiveness using '+lc(r['evidence']).rstrip('.')+'.'
 elif mode=='evidence':
  stems=['An auditor must assess {g}. Which evidence would be MOST relevant and reliable for this objective?',
  'Management asserts that controls for {g} operate as intended. Which evidence BEST supports an independent assessment?',
  'Which combination of evidence BEST addresses {g} in an audit?',
  'An assurance engagement focuses on {g}. Which evidence should the auditor prioritise?',
  'An auditor needs to support a conclusion about {g}. Which evidence would BEST address that objective?']
  stem=stems[int(r['family'].split('-')[-1])-1].format(g=lc(r['goal']))
  why=r['risk']+' '+r['evidence']+' These records address the specified objective and should be validated for scope, completeness and reliability.'
 elif mode=='goal':
  stem='A control owner proposes the following action: '+r['response']+' Which control objective is MOST directly served?'
  why=r['risk']+' The action addresses '+lc(r['goal'])+'; verify it through '+lc(r['evidence']).rstrip('.')+'.'
 else:raise ValueError(mode)
 options=[r[mode]]+[x[mode] for x in alt]
 whywrong=[]
 for x in alt:
  if mode=='risk':
   whywrong.append('This exposure is associated with '+lc(x['goal'])+'; it is not the concern most directly indicated here.')
  elif mode=='response':
   whywrong.append('This action addresses '+lc(x['goal'])+'. It does not most directly treat '+lc(r['goal'])+'.')
  elif mode=='evidence':
   whywrong.append('This evidence is suited to '+lc(x['goal'])+'. It does not directly establish the requested control objective.')
  else:
   whywrong.append('This objective addresses a different exposure: '+lc(x['risk']).rstrip('.')+'.')
 return dict(code=code,family=r['family'],mode=mode,group=group,stem=stem,options=options,why=[why]+whywrong,correct=0)
def direct(row,group,whywrong=None):
 code,stem,a,b,c,d,why,*other=row
 return dict(code=code,family=code+'-'+group,mode='scenario',group=group,stem=stem,options=[a,b,c,d],why=[why]+(other if other else whywrong),correct=0)
def positions(items, prefix,seed):
 r=random.Random(seed)
 slots=list(range(4))*(len(items)//4)+list(range(len(items)%4));r.shuffle(slots)
 for i,(q,pos) in enumerate(zip(items,slots),1):
  others=[1,2,3];r.shuffle(others);others.insert(pos,0)
  q['options']=[q['options'][j] for j in others];q['why']=[q['why'][j] for j in others];q['correct']=pos;q['id']=f'{prefix}{i:03}'
 return items
orig={r[0]:r for r in read('bank.txt')};wrongs={r[0]:r[1:] for r in read('seed_wrong.tsv')}
bank=[];groups=[]
for d in range(1,6):
 drill=[];checkpoint=[]
 for code,rs in cases.items():
  if int(code[0])!=d:continue
  for mode in ['goal','risk','response','evidence']:drill.append(generated(rs[0],mode,'Study drill'))
  for mode in ['risk','response','evidence','goal']:checkpoint.append(generated(rs[1],mode,'Domain checkpoint'))
  checkpoint.append(direct(orig[code],'Domain checkpoint',wrongs[code]))
 # Put checkpoint items in a mixed order, reducing adjacent case cueing.
 rng.shuffle(checkpoint)
 start=len(bank)+1; bank+=drill;groups.append((d,'Study drills',start,len(bank)))
 start=len(bank)+1;bank+=checkpoint;groups.append((d,'Domain checkpoint',start,len(bank)))
positions(bank,'P',1000)
assert len(bank)==540
mocks=[]
counts=[27,27,18,39,39]
for m in range(3):
 pool=[]
 for d,n in enumerate(counts,1):
  codes=[k for k in cases if int(k[0])==d]
  # Two lenses for each topic, then add a third to cover exact weights.
  extra=set(rng.sample(codes,n-2*len(codes)))
  for code in codes:
   r=cases[code][m+2]
   modes=['risk','response','evidence'];r1=random.Random(f'{m}:{code}');r1.shuffle(modes)
   for mode in modes[:3 if code in extra else 2]:
    pool.append(generated(r,mode,f'Mock {m+1}'))
 assert Counter(int(q['code'][0]) for q in pool)==Counter(dict(enumerate(counts,1)))
 # Separate items from the same family in the running order where possible.
 for tries in range(1000):
  rng.shuffle(pool)
  if all(pool[i]['family']!=pool[j]['family'] for i in range(len(pool)) for j in range(max(0,i-3),i)):break
 positions(pool,f'M{m+1}-',900+m);mocks.append(pool)
diagnostic=[direct(row,'Diagnostic') for row in read('diagnostic.tsv')]
rng.shuffle(diagnostic);positions(diagnostic,'D',78)
allitems=bank+diagnostic+sum(mocks,[])
assert len(allitems)==1020
assert len(set(q['stem'] for q in allitems))==len(allitems)
for q in allitems:
 assert len(q['options'])==len(q['why'])==4 and len(set(q['options']))==4
 assert sum(1 for o in q['options'] if not o.strip())==0 and all(q['why'])
assert not {q['family'] for q in bank}&{q['family'] for q in sum(mocks,[])}
assert len(set(q['family'] for q in mocks[0])&set(q['family'] for q in mocks[1]))==0
with open('tmp/pdfs/landscape/items.json','w') as f:json.dump(dict(bank=bank,groups=groups,mocks=mocks,diagnostic=diagnostic),f,indent=2,ensure_ascii=False)
print('Bank',len(bank),'Groups',groups,'mocks',[len(q) for q in mocks],'diagnostic',len(diagnostic))
print('Independent stems',len(set(q['stem'] for q in allitems)))
