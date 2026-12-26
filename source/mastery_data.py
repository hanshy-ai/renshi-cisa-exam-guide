from pathlib import Path
from collections import Counter,defaultdict
import csv,json,random,re,statistics,hashlib
import landscape as l
OUT=Path("output/cisa-mastery")
OUT.mkdir(exist_ok=True)
sources={
'OUT':('ISACA CISA published examination outline','https://www.isaca.org/credentialing/cisa/cisa-exam-content-outline','Curriculum mapping only; not a question source.'),
'QUIZ':('ISACA free CISA practice quiz','https://www.isaca.org/credentialing/cisa/cisa-practice-quiz','Official external benchmark, 10 questions; do not copy.'),
'QAE':('ISACA official QAE database','https://www.isaca.org/store/items/xmxca1712m','Official paid question bank; separate access required.'),
'ITAF':('ISACA IT Audit Framework, fifth edition','https://www.isaca.org/store2/product/WITAF-C','Audit standards and guidance; verify applicable edition.'),
'IIA':('IIA Global Internal Audit Standards','https://www.theiia.org/en/content/standards/complete-global-internal-audit-standards/','Ethics, independence, planning, evidence, findings, quality.'),
'SAMP':('PCAOB AS 2315 Audit Sampling','https://pcaobus.org/oversight/standards/auditing-standards/details/AS2315','Sampling principles; context is financial statement audits, not the CISA syllabus itself.'),
'COBIT':('ISACA COBIT 2019 Governance and Management Objectives','https://www.isaca.org/store2/product/CB19FGMP-C','Governance concepts relevant to published topics; confirm exam-current edition.'),
'COBITNOW':('ISACA current COBIT framework page','https://www.isaca.org/resources/cobit?page=1','Public page now introduces COBIT 7; not evidence that exam tests the newest edition.'),
'CSF':('NIST Cybersecurity Framework 2.0','https://www.nist.gov/cyberframework','Cybersecurity risk outcomes and governance.'),
'SP53':('NIST SP 800-53 Rev 5 Security and Privacy Controls','https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final','Control families as a reference; tailoring and applicability matter.'),
'SSDF':('NIST SP 800-218 Secure Software Development Framework','https://csrc.nist.gov/Pubs/sp/800/218/Final','Secure lifecycle controls and release integrity.'),
'SP34':('NIST SP 800-34 Rev 1 Contingency Planning','https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final','Business impact, contingency, recovery and testing.'),
'MEDIA':('NIST SP 800-88 Rev 2 Media Sanitization','https://csrc.nist.gov/pubs/sp/800/88/r2/final','Disposal and sanitisation according to sensitivity.'),
'ID':('NIST SP 800-63B-4 Authentication and Authenticator Management','https://csrc.nist.gov/pubs/sp/800/63/b/4/final','Authentication assurance and authenticator management.'),
'KEY':('NIST SP 800-57 Part 1 Rev 5 Key Management','https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final','Cryptographic keys and lifecycle.'),
'CLOUD':('NIST SP 800-145 Cloud Computing Definition','https://csrc.nist.gov/pubs/sp/800/145/final','Service models; actual duties depend on contracts and configuration.'),
'IR':('NIST SP 800-61 Rev 3 Incident Response','https://csrc.nist.gov/pubs/sp/800/61/r3/final','Incident response as part of CSF 2.0 risk management.'),
'FORENSIC':('NIST SP 800-86 Forensic Techniques','https://csrc.nist.gov/pubs/sp/800/86/final','Forensic methods; local legal requirements may differ.'),
'EXT1':('Training Camp CISA practice test','https://trainingcamp.com/cisa-practice-test/','External practice provider; 50-item timed test, not official calibration.'),
'EXT2':('PrepVerdict CISA practice test','https://prepverdict.com/certifications/cisa/practice-test/','External original sample questions; do not reproduce.'),
'EXT3':('BeReady Education CISA sample questions','https://bereadyeducation.com/exams/isaca-cisa/free-practice-questions/','External free preview; do not reproduce.')
}
mapping={}
for c in l.cov:
 code=c[0];d=int(code[0])
 if d==1: refs=['ITAF','IIA']+(['SAMP'] if code=='1B2' else [])
 elif d==2: refs=['COBIT'] + (['SP53'] if code in ['2A1','2A3','2A5','2A6','2A7','2B2'] else [])
 elif d==3: refs=['COBIT','SSDF','SP53'] if code in ['3A3','3A4','3B1','3B2','3B3'] else ['COBIT','ITAF']
 elif d==4:
  refs=['SP34','SP53'] if code[1]=='B' else ['COBIT','SP53']
  if code=='4A2': refs.append('MEDIA')
  if code=='4A7': refs.append('IR')
 else:
  refs=['SP53','CSF']
  if code=='5A3':refs.append('ID')
  if code in ['5A6','5A7']:refs.append('KEY')
  if code=='5A8':refs.append('CLOUD')
  if code in ['5B5','5B6']:refs.append('IR')
  if code=='5B6':refs.append('FORENSIC')
 mapping[code]=['OUT']+refs
topic={c[0]:{'title':c[1],'domain':int(c[0][0]),'guidePage':l.lp[c[4]],'refs':mapping[c[0]],'guideLesson':l.lessons[c[4]][1]} for c in l.cov}
def rows(fn):
 return [a.strip().split('|') for a in open(fn) if a.strip() and not a.startswith('#')]
def new_items(fn,prefix,group):
 a=rows(fn);rng=random.Random(20261226+len(a))
 slots=(list(range(4))*(len(a)//4)+list(range(len(a)%4)));rng.shuffle(slots)
 if prefix=='F':rng.shuffle(a)
 out=[]
 for i,(row,pos) in enumerate(zip(a,slots),1):
  code,level,stem,*rest=row
  opt,why,rule=rest[:4],rest[4:8],rest[8]
  inds=[1,2,3];rng.shuffle(inds);inds.insert(pos,0)
  out.append(dict(id=f'{prefix}{i:03}',code=code,stem=stem,options=[opt[z] for z in inds],why=[why[z] for z in inds],correct=pos,level=int(level),family=f'{prefix}{i:03}',mode='bespoke',group=group,origin='original-authored-2026-12-26',refs=mapping[code],rule=rule))
 return out
advanced=new_items('advanced.tsv','A','Topic mastery')
fresh=new_items('fresh.tsv','F','Fresh assessment')
assert len(advanced)==60 and set(q['code'] for q in advanced)==set(topic)
assert Counter(int(q['code'][0]) for q in fresh)==Counter({1:5,2:5,3:4,4:8,5:8})
legacy=l.bank+l.diag+sum(l.mocks,[])
corecode=['1A1','1A3','1A4','1B2','1B3','2A2','2A5','2A7','2B2','3A2','3A4','3B3','4A2','4A4','4A10','4A8','4B1','4B3','4B5','5A2','5A3','5A4','5A6','5A5','5B4','5B6']
wrong={int(r[0]):r[1:] for r in rows('core_wrong.tsv')}
for i,note in enumerate(l.notes,1):
 n,t,stage,lead,rs,case,stem,opts,ans=note
 correct='ABCD'.index(ans[0]);why=list(wrong[i]);why.insert(correct,ans[1])
 legacy.append(dict(code=corecode[i-1],id=f'Q{i:02}',stem=stem,options=opts,correct=correct,why=why,group='Core guide',family=f'Q{i:02}', mode='scenario'))
assert len(legacy)==1046
for q in legacy:
 q['level']={'goal':1,'risk':2,'response':3,'evidence':3,'scenario':3}[q['mode']]
 q['origin']='legacy-template' if q['mode'] in ['goal','risk','response','evidence'] else 'legacy-original'
 q['refs']=mapping[q['code']]
 q['rule']=advanced[[a['code'] for a in advanced].index(q['code'])]['rule']
allitems=legacy+advanced+fresh
assert len(allitems)==1136 and len({q['id'] for q in allitems})==1136
assert len({q['stem'] for q in allitems})==1136
for q in allitems:
 assert q['code'] in topic and len(q['options'])==len(q['why'])==4 and len(set(q['options']))==4 and all(x.strip() for x in q['options']+q['why']) and q['correct'] in range(4)
labs=[]
for id,d,title,brief,exhibit,tasks,solutions,refs in rows('labs.tsv'):
 labs.append(dict(id=id,domain=int(d),title=title,brief=brief,exhibit=exhibit,tasks=tasks.split('~'),rubric=solutions.split('~'),refs=refs.split(',')))
for lab in labs:assert len(lab['tasks'])==len(lab['rubric'])==4 and all(r in sources for r in lab['refs'])
cards=[dict(id='C-'+q['code'],code=q['code'],front=q['stem'],rule=q['rule'],back=q['why'][q['correct']],refs=q['refs']) for q in advanced]
# Audit every item with deterministic checks; none of these imply independent SME validation.
audits=[];counts=Counter()
for q in allitems:
 lens=[len(x.split()) for x in q['options']]
 flags=[]
 if q['origin']=='legacy-template':flags+=['TEMPLATE_FAMILY']
 if q['mode']=='evidence' and q['origin']=='legacy-template':flags+=['OBJECTIVE_PROMPT_NO_FULL_CASE']
 if lens[q['correct']]>max(lens[i] for i in range(4) if i!=q['correct'])+4:flags+=['CORRECT_LONGEST_BY_5_PLUS_WORDS']
 if lens[q['correct']]+4<min(lens[i] for i in range(4) if i!=q['correct']):flags+=['CORRECT_SHORTEST_BY_5_PLUS_WORDS']
 if re.search(r'\b(always|never|only)\b', ' '.join(q['options']),re.I):flags+=['ABSOLUTE_TERM_REVIEW']
 if len(q['stem'].split())<12:flags+=['SHORT_STEM_REVIEW']
 if any(len(w.split())<7 for w in q['why']):flags+=['BRIEF_RATIONALE_REVIEW']
 for flag in flags:counts[flag]+=1
 priority='P1' if q['group'].startswith('Mock') or q['group']=='Fresh assessment' else 'P2'
 audits.append(dict(item_id=q['id'],topic=q['code'],domain=q['code'][0],group=q['group'],provenance=q['origin'],editorial_level=q['level'],source_refs=';'.join(q['refs']),source_urls=';'.join(sources[x][1] for x in q['refs']),guide_page=topic[q['code']]['guidePage'],structural_checks='PASS',review_priority=priority,flags=';'.join(flags) or 'NONE',independent_sme_review='PENDING',sme_reviewer='',sme_review_date='',sme_decision='',sme_notes='',pilot_p_value='',pilot_discrimination='',pilot_distractor_notes=''))
with open(OUT/'item-review-register.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=audits[0].keys());w.writeheader();w.writerows(audits)
with open(OUT/'topic-source-map.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['topic','domain','topic_title','guide_page','guide_lesson','mastery_item','source_ids','source_urls','claim_level_validation'])
 for k,t in topic.items():w.writerow([k,t['domain'],t['title'],t['guidePage'],t['guideLesson'],next(q['id'] for q in advanced if q['code']==k),';'.join(t['refs']),';'.join(sources[x][1] for x in t['refs']),'Source mapped; independent claim-level verification pending'])
data=dict(version='2026-12-26-mastery-1',domains=[dict(id=i,name=l.DOM[i],weight=l.WEIGHTS[i]) for i in range(1,6)],topics=topic,items=allitems,cards=cards,labs=labs,sources={k:dict(name=v[0],url=v[1],note=v[2]) for k,v in sources.items()},guide='CISA-Exam-Cram.pdf',legacyCounts=Counter(q['group'] for q in legacy))
stats=dict(total=len(allitems),legacy=len(legacy),advanced=len(advanced),fresh=len(fresh),structural_pass=len(audits),flags=dict(counts),legacy_template=sum(q['origin']=='legacy-template' for q in legacy),legacy_original=sum(q['origin']=='legacy-original' for q in legacy),fresh_weight=Counter(q['code'][0] for q in fresh),groups=Counter(q['group'] for q in allitems),levels=Counter(q['level'] for q in allitems),domains=Counter(q['code'][0] for q in allitems),cases=len(labs),cards=len(cards),external_verified='Source pages and published sample style reviewed; no exam items copied; no independent calibration',independent_review='not completed')
(OUT/'data.json').write_text(json.dumps(data,ensure_ascii=False,indent=1))
(OUT/'audit-stats.json').write_text(json.dumps(stats,indent=2))
print(json.dumps(stats,indent=2))
