import landscape as l
from landscape import Doc,L,R,CW,COL,G,XRIGHT,LINE,INK,SECOND,LINK,MUTE,SURF,GREEN,VIOLET,WHITE,CHART,DOM,WEIGHTS
from pathlib import Path
import json,collections,math
P=Path('output/cisa-mastery');l.DIR=str(P)
D=json.load(open(P/'data.json'))
S=json.load(open(P/'audit-stats.json'))
A=[q for q in D['items'] if q['group']=='Topic mastery'];F=[q for q in D['items'] if q['group']=='Fresh assessment']
T=D['topics'];LAB=D['labs'];SRC=D['sources']
def rfile(name): return [x.strip().split('|') for x in open(name) if x.strip() and not x.startswith('#')]
def group(qs,n=4):return l.page_chunks(qs,n)
def source_strip(doc,refs,y=530):
 doc.tx(L,y+10,'Related references:', 'M',9.3,SECOND)
 x=L+105
 for k in refs:
  w=doc.label(x,y-5,k,'#EDE9FE',LINK);doc.ext(x,y-5,w,20,SRC[k]['url']);x+=w+5
def qpages(doc,qs,key,title,answers=False,n=4,link=True):
 for j,ch in enumerate(group(qs,n)):
  doc.start(title,f'{ch[0]["id"]} - {ch[-1]["id"]}',key=key if j==0 else None)
  for q in ch:doc.bookmark(('a-' if answers else 'q-')+q['id'])
  if n==4:
   l.four_grid(doc,ch,'a' if answers else 'q',top=105,bottom=548,showtopic=not answers and key!='fresh',keys={q['id']:('q-' if answers else 'a-')+q['id'] for q in ch} if link else None)
  else:
   for i,q in enumerate(ch):
    xx=L+i*(COL+G)
    if answers:doc.acard(xx,112,COL,433,q,back='q-'+q['id'] if link else None)
    else:doc.qcard(xx,112,COL,433,q,showtopic=key!='fresh',linkto='a-'+q['id'] if link else None)
  doc.finish()
def cover_support(doc):
 doc.cover('CISA mastery and audit labs','From understanding to professional judgement','Companion to the 92-page CISA Exam Cram. Expand technical basics, practise decisions, complete ten fictional audit case files and build topic mastery. New questions are original, never live exam items. Use reserved assessments separately.',[('60','new mastery questions'),('10','applied audit labs'),('60','recall cards'),('9','foundation extensions')],[('Learning & readiness route','Five-stage study plan','route'),('Technical foundations','Nine illustrated beginner lessons','foundations'),('Auditor mindset','Five decision-making lessons','mindset'),('Topic mastery','Questions and answer explanations','mastery'),('Audit labs and recall cards','Evidence exercises and memory rules','labs')])
def route(doc):
 doc.start('Study route','A pathway from foundations to judgement',key='route')
 doc.diagram(L,109,CW,132,[('Baseline','30 diagnostic items'),('Concepts','Guide + foundations'),('Apply','Drills + mastery'),('Verify','Labs + fresh test'),('Simulate','Timed full mocks')],'Study sequence','Use the adaptive HTML prototype or the landscape PDF series. Preserve fresh tests for closed-book assessment.')
 doc.card(L,257,COL,127,'Study with evidence','Read one concept, explain it in your own words, then practise the matching control, risk and evidence scenarios. Mark correct guesses and uncertainty as gaps.',fs=11.4)
 doc.card(XRIGHT,257,COL,127,'Use unfamiliar questions','Complete new mastery questions only after the relevant lesson. Then take the separate fresh assessment, and at least two distinct unattempted mocks.',fs=11.4)
 doc.callout(L,402,CW,135,'Suggested readiness targets','Complete the baseline; attempt at least two distinct study items in every area; score 48/60 on mastery first attempts; achieve 80% overall and at least 70% per domain on the fresh assessment and two different first-attempt full mocks; self-assess at least 3/4 per lab; record the official sample quiz result (target 8/10). These targets are learning heuristics, not validated exam pass criteria.',11.1)
 doc.finish()
def build_support():
 basics=rfile('foundations.tsv');mind=rfile('mindset.tsv')
 # cover + route + 9 foundations + 5 mindset + 15 question +15 solution + 10 labs +10 rubric + 15 cards + 2 resource pages
 total=2+len(basics)+len(mind)+math.ceil(len(A)/4)*2+len(LAB)*2+math.ceil(len(A)/4)+2
 doc=Doc('Renshi-CISA-Mastery-and-Audit-Labs','CISA mastery and audit labs',total)
 doc.nav=[('Contents','contents'),('Foundations','foundations'),('Mindset','mindset'),('Mastery','mastery'),('Labs','labs'),('Recall','cards')]
 cover_support(doc);route(doc)
 for j,row in enumerate(basics):
  title,lead,st,t1,b1,t2,b2,rule=row
  doc.start('Foundation extension',title,key='foundations' if j==0 else f'foundation-{j}',lead=lead)
  doc.diagram(L,145,CW,123,[tuple(a.split(':',1)) for a in st.split('~')],'Concept in context')
  doc.card(L,282,COL,163,t1,b1,fs=11.2);doc.card(XRIGHT,282,COL,163,t2,b2,fs=11.2)
  doc.callout(L,461,CW,85,'Exam focus',rule,11.2)
  doc.finish()
 for j,row in enumerate(mind):
  title,lead,t1,b1,t2,b2,t3,b3=row
  doc.start('Auditor mindset',title,key='mindset' if j==0 else f'mind-{j}',lead=lead)
  doc.card(L,156,COL,188,t1,b1,label='Decision lens',accent=True,fs=11.6)
  doc.card(XRIGHT,156,COL,188,t2,b2,label='Decision lens',accent=True,fs=11.6)
  doc.callout(L,362,CW,175,t3,b3,11.8)
  doc.finish()
 qpages(doc,A,'mastery','Topic mastery');qpages(doc,A,'mastery-answers','Topic mastery explanations',answers=True)
 for j,lab in enumerate(LAB):
  doc.start(f'Domain {lab["domain"]} / {lab["id"]}',lab['title'],key='labs' if j==0 else f'lab-{j}',lead=lab['brief'])
  doc.callout(L,143,CW,100,'Evidence exhibit',lab['exhibit'],11.2)
  doc.tx(L,268,'Your workpaper', 'S',15)
  y=283
  for i,t in enumerate(lab['tasks']):
   doc.tx(L+4,y+14,f'{i+1}.','S',11,LINK)
   e=doc.ptext(L+26,y,t,CW-30,'M',11.3,14)
   doc.line(L+26,max(e+17,y+35),R,y+35 if e+17<=y+35 else e+17)
   y+=58
  doc.tx(R,540,'Open sample rubric', 'M',10.8,LINK,'r');doc.link(R-125,524,125,21,f'rubric-{j}')
  doc.finish()
 for j,lab in enumerate(LAB):
  doc.start(f'Self-assessment / {lab["id"]}',lab['title'],key=f'rubric-{j}',lead='After completing the case unaided, award one point for each materially correct response. Record your score out of four. A self-score is not independent evaluation.')
  for i,(task,answer) in enumerate(zip(lab['tasks'],lab['rubric'])):
   xx=L+(i%2)*(COL+G);yy=145+(i//2)*177
   doc.card(xx,yy,COL,165,f'Task {i+1}: expected reasoning',answer,label='Award 1 point if materially correct',accent=True,fs=11.1)
  source_strip(doc,lab['refs'],533)
  doc.finish()
 for j,ch in enumerate(group(A,4)):
  doc.start('Active recall',f'{ch[0]["code"]} - {ch[-1]["code"]}',key='cards' if j==0 else None,lead='Cover the lower explanation before attempting the scenario. Explain the principle aloud, then check the rule. Repeat uncertain cards after one day.')
  for i,q in enumerate(ch):
   x=L+i%2*(COL+G);y=142+i//2*206
   doc.box(x,y,COL,194,WHITE,LINE)
   doc.tx(x+12,y+17,q['code']+' / '+T[q['code']]['title'],'M',9.8,LINK,limit=COL-24)
   z=doc.ptext(x+12,y+25,q['stem'],COL-24,'S',10.7,13.6)+5
   assert z<y+117,(q['id'],z,y+117)
   doc.line(x+12,y+117,x+COL-12,y+117)
   doc.ptext(x+12,y+125,q['rule'],COL-24,'M',11.0,14,INK)
  doc.finish()
 doc.start('External practice','Benchmarks and source integrity',key='external')
 ref=['QUIZ','EXT1','EXT2','EXT3','QAE']
 for i,r in enumerate(ref):
  s=SRC[r];y=110+i*73
  doc.box(L,y,CW,64,SURF,LINE)
  doc.tx(L+12,y+20,s['name'],'S',12.2,LINK);doc.ext(L,y,CW,62,s['url'])
  doc.ptext(L+12,y+27,s['note'],CW-26,'I',11,13.5,SECOND)
 doc.callout(L,478,CW,69,'Source usage','Open these on the publisher’s own site. The pack does not reproduce the proprietary questions or use alleged exam dumps. Public samples benchmark reasoning style, not a defensible pass probability.',10.6)
 doc.finish()
 doc.start('Reference map','Use reputable technical and professional references',key='references')
 refs=['OUT','ITAF','IIA','SAMP','COBIT','COBITNOW','CSF','SP53','SSDF','SP34','MEDIA','ID','KEY','CLOUD','IR','FORENSIC']
 for i,k in enumerate(refs):
  s=SRC[k];x=L+(i%2)*(COL+G);y=109+(i//2)*54
  doc.box(x,y,COL,48,SURF,LINE,7);doc.tx(x+9,y+15,s['name'],'M',10.5,LINK,limit=COL-18)
  e=doc.ptext(x+9,y+21,s['note'],COL-18,'I',9.3,11,SECOND);assert e<=y+48,(k,e)
  doc.ext(x,y,COL,48,s['url'])
 doc.finish();doc.save()
def assessment():
 doc=Doc('Renshi-CISA-Fresh-Assessment','CISA fresh assessment',2+math.ceil(len(F)/4))
 doc.nav=[('Contents','contents'),('Instructions','instructions'),('Assessment','fresh')]
 doc.cover('CISA fresh assessment','30 unseen questions / 48 minutes','Keep this volume closed until you finish topic mastery. This separate original checkpoint tests fresh applied judgement across all five domains. Use the separate solutions only after submission.',[('30','new questions'),('48','minutes'),('5','domains'),('0','actual exam items')],[('Test instructions','Time, score and scope','instructions'),('Fresh assessment','Start the closed-book test','fresh')])
 doc.start('Instructions','Complete a new assessment without notes',key='instructions')
 doc.card(L,112,COL,126,'Time budget','48 minutes. Start a timer, mark uncertain choices, and return to flagged items before time expires. The PDF answer controls record your selected choice; save a local copy.',fs=11.2)
 doc.card(XRIGHT,112,COL,126,'Maintain independence','Do not view the solutions or answer rationales until you finish. Record first-attempt scores; later runs are review only.',fs=11.2)
 y=259
 for i,n in enumerate([5,5,4,8,8],1):
  doc.line(L,y,R,y);doc.dot(L+10,y+15,4,CHART[i-1]);doc.tx(L+24,y+20,DOM[i],'M',11.6,INK)
  doc.tx(R-4,y+20,f'{n} items / approx. {WEIGHTS[i]}%','M',10.7,SECOND,'r');y+=34
 doc.callout(L,446,CW,98,'Interpret with caution','Suggested target: at least 24/30 overall and 70% per domain. With 4-8 items per domain, individual domain percentages are unstable; review missed topics and confirm using larger unseen mocks. No practice score is an ISACA scaled score.',11.2)
 doc.finish();qpages(doc,F,'fresh','Fresh assessment',link=False);doc.save()
 sol=Doc('Renshi-CISA-Fresh-Assessment-Solutions','Fresh assessment solutions',2+math.ceil(len(F)/4))
 sol.nav=[('Contents','contents'),('Scorecard','scores'),('Solutions','solutions')]
 sol.cover('Fresh assessment solutions','30 answer rationales','Open only after your first attempt. Mark every answer, review wrong choices and correct guesses, record domain gaps, and return to the relevant lesson before repeating practice. The raw score is not an official CISA scaled score.',[('30','correct rationales'),('90','distractor rationales'),('5','domains')],[('Scorecard','Record raw and domain performance','scores'),('Explanations','Understand every choice','solutions')])
 sol.start('Scorecard','Mark first-attempt performance',key='scores')
 y=112
 for i,n in enumerate([5,5,4,8,8],1):
  sol.line(L,y,R,y);sol.dot(L+8,y+15,4,CHART[i-1]);sol.tx(L+22,y+20,DOM[i],'M',11.3,INK);sol.tx(R-7,y+20,f'____ / {n}   ______ %','M',11,SECOND,'r');y+=41
 sol.callout(L,326,CW,94,'Overall result','Correct: ____ / 30     Time: ____ minutes     First attempt? ____\nTarget: 24/30 and at least 70% per domain (rounded raw counts: 4/5, 4/5, 3/4, 6/8, 6/8). The small domain samples cannot independently establish mastery.',11.4)
 sol.callout(L,438,CW,100,'Next step','Review each incorrect response and each correct guess. Return to the related lesson from the topic map and practise unfamiliar scenarios. This checkpoint is intentionally distinct from the 60-item mastery challenge; repeating it does not restore freshness.',11.2)
 sol.finish();qpages(sol,F,'solutions','Fresh assessment explanations',answers=True,link=False);sol.save()
def review():
 doc=Doc('Renshi-CISA-Validation-and-Release-Plan','CISA validation and release plan',15)
 doc.nav=[('Contents','contents'),('Audit','audit'),('Sources','map'),('Reviews','review'),('Pilot','pilot'),('Release','release')]
 doc.cover('CISA validation and release plan','Editorial QA / expert review / pilot evidence','This is a transparent quality and validation plan for Renshi Learning. It distinguishes measurable structural checks and editorial work from independent expert review and real candidate outcomes. It is not a claim of a validated pass rate.',[('1,136','items inventoried'),('60/60','topic source maps'),('90','new authored items'),('0','validated pass-rate data')],[('Question bank audit','Automated coverage and flag inventory','audit'),('Topic-level source map','60 knowledge areas','map'),('Expert review workflow','Criteria and release blockers','review'),('Pilot programme','Three candidate profiles','pilot'),('Product release gates','Evidence, scope and limitations','release')])
 doc.start('Question bank audit','What was actually checked',key='audit')
 doc.card(L,111,COL,145,'1,136 structural checks passed','Each item has a distinct ID and stem, four distinct nonempty options, one keyed position, four nonempty rationales, a valid topic code and a mapped reference. The register includes the 26 guide items, 540 bank, 30 diagnostic, 450 mocks and 90 new questions.',fs=11.0)
 doc.card(XRIGHT,111,COL,145,'What this does not prove','Structural checks do not establish technical correctness, ambiguity, representative difficulty, examiner endorsement, originality by comparison against every proprietary item, or a candidate pass rate. Every item remains pending independent SME review.',fs=11.0)
 y=273;doc.tx(L,y+13,'Automated editorial flags (not necessarily errors)', 'S',14);y+=27
 for flag,count in S['flags'].items():
  doc.line(L,y,R,y);doc.tx(L+4,y+14,flag.replace('_',' ').title(),'M',10.6,INK);doc.tx(R-4,y+14,str(count),'S',11,LINK,'r');y+=23
 doc.callout(L,478,CW,67,'Key remediation','90 fresh questions were individually authored; 40 correct-answer length cues were shortened and rechecked (zero flagged longest-by-five-word gaps in the new set). The legacy 930 template items require priority expert assessment.',10.8)
 doc.finish()
 doc.start('Assessment design','Blueprint and level distribution')
 y=111
 for i,d in enumerate(D['domains']):
  doc.line(L,y,R,y);doc.tx(L+4,y+19,d['name'],'M',11.2,INK,limit=350)
  doc.tx(L+371,y+19,f'{d["weight"]}% blueprint','M',11,SECOND)
  doc.tx(R-3,y+19,f'{S["domains"][str(d["id"])]} items  /  {S["fresh_weight"][str(d["id"])]} fresh','M',10.8,LINK,'r');y+=36
 doc.tx(L,312,'Editorial difficulty categories (not psychometric levels)','S',14)
 for i,(n,k) in enumerate([('Knowledge','1'),('Application','2'),('Analysis','3'),('Professional judgement','4')]):
  y=340+i*38;v=S['levels'][k];doc.tx(L+3,y+16,n,'M',11.4);doc.rect(L+240,y+5,380,13,MUTE);doc.rect(L+240,y+5,380*v/S['total'],13,CHART[i]);doc.tx(R-3,y+16,f'{v} / {S["total"]}','S',11,LINK,'r')
 doc.callout(L,500,CW,48,'Interpretation','The distribution is not yet the desired 15/25/35/25 mix. Legacy levels are inferred from question template modes; revise after review and calibration.',10.4)
 doc.finish()
 # 5 coverage pages
 for i in range(1,6):
  doc.start('Topic-level reference mapping',DOM[i],key='map' if i==1 else f'map-{i}',lead='Topic-specific references are navigation aids for validation, not claim-level verification. Click reference codes to consult the source.')
  y=139;rows=[(k,t) for k,t in T.items() if t['domain']==i]
  h=min(34,math.floor((548-y-27)/len(rows)))
  doc.box(L,y,CW,25,MUTE,None,6)
  doc.tx(L+6,y+16,'Topic / study objective','S',10.5);doc.tx(L+330,y+16,'Guide / mastery','S',10.5);doc.tx(L+455,y+16,'Authoritative references','S',10.5);y+=27
  for code,t in rows:
   doc.line(L,y,R,y);doc.tx(L+5,y+h*.66,code,'S',10.2,LINK);doc.tx(L+45,y+h*.66,t['title'],'I',10.4,INK,limit=275)
   doc.tx(L+330,y+h*.66,f'p. {t["guidePage"]} / '+next(q['id'] for q in A if q['code']==code),'M',10,SECOND)
   x=L+455
   for k in t['refs']:
    w=l.pm.stringWidth(k,'M',9.8)+12;doc.tx(x,y+h*.66,k,'M',9.8,LINK);doc.ext(x-2,y+1,w,h-2,SRC[k]['url']);x+=w
   y+=h
  doc.finish()
 doc.start('Expert review','Item-level acceptance criteria',key='review')
 doc.ptext(L,100,'Two independent qualified reviewers should examine each item and the mapped technical source. Resolve disagreement through a third reviewer before release. Record reviewer identity, date, source version, findings and decision in the CSV register.',CW,'I',11.3,14.3,SECOND)
 criteria=[('Technical correctness','Verify the keyed choice and every rationale against the topic and authoritative source; distinguish jurisdiction/edition-specific assumptions.'),('Single best answer','Answer the question without unstated assumptions. Compare each plausible distractor; test role and sequencing. Rewrite any item with defensible competing keys.'),('Scenario realism','Include business purpose, actors, evidence, risk and relevant timing; avoid irrelevant noise or hints. Retain only needed technical terminology.'),('Distractor quality','Use plausible alternative actions or evidence addressing competing objectives, not silly absolutes. Check grammar parallelism, length cues and answer position.'),('Coverage / rights','Map to exact published topic and task; provenance original or licensed; no exam dumps, proprietary QAE reproductions or recalled exam content.'),('Accessible language','Define acronyms, use plain English, and verify understandable scenarios for beginners while preserving exam-appropriate complexity.')]
 for j,(t,b) in enumerate(criteria):
  x=L+j%2*(COL+G);y=147+j//2*132;doc.card(x,y,COL,125,t,b,fs=10.8)
 doc.finish()
 doc.start('Technical verification','Claim-level source review and versioning')
 doc.diagram(L,110,CW,126,[('Inventory','Topic and claim'),('Source','Check current version'),('Review','Two independent opinions'),('Correct','Edit / re-render'),('Release','Approve evidence')],'Quality workflow','Document exceptions and reviewer decisions. Version any changed question or rationale; reset learner evidence for materially changed items.')
 doc.card(L,251,COL,150,'Technical source rules','Use the official outline for scope. Verify standards, definitions, controls and calculations in publisher sources. Distinguish broad guidance from mandatory legal requirements; use jurisdiction-specific authority where applicable.',fs=11.4)
 doc.card(XRIGHT,251,COL,150,'Changes in publications','Current public sources include ITAF fifth edition, NIST SP 800-61 Rev 3 and SP 800-88 Rev 2, and ISACA’s COBIT 7 announcement/page. Confirm the examination-current expectations separately; new publications are not automatically examinable.',fs=11.1)
 doc.callout(L,418,CW,105,'Provenance policy','Public availability does not grant redistribution rights. External practice quizzes are linked for benchmarking; no exact or copied online questions in the new set. The original scenario prompts may be reviewed against public style patterns, not reconstructed from protected or recalled live content.',11.1)
 doc.finish()
 doc.start('Pilot programme','Recruit and evaluate three candidate profiles',key='pilot')
 for j,(title,body) in enumerate([('No technical background','10 proposed learners. Screen for little professional IT experience. Track foundation comprehension and extra support needs.'),('Security professionals','10 proposed learners. Document years and roles; evaluate improvement in audit/governance judgement.'),('Experienced IT auditors','10 proposed learners. Check complexity and transfer; avoid over-weighting memorised controls.')]):
  x=L+j*(CW+16)/3;w=(CW-32)/3;doc.card(x,112,w,166,title,body,label='Pilot cohort',accent=True,fs=10.9)
 doc.diagram(L,295,CW,123,[('Consent','Minimal data'),('Baseline','Closed book'),('Study','Record exposure'),('Post-test','Fresh assessment'),('Follow-up','Voluntary result')],'Pilot measurement flow')
 doc.callout(L,431,CW,108,'Statistical limitation','Thirty learners are an initial usability and defect-discovery pilot, not a reliable population pass-rate estimate. Recruit larger diverse cohorts after revisions; track dropout and non-response, and do not treat unreported exam outcomes as either passes or failures.',11.3)
 doc.finish()
 doc.start('Pilot analysis','Measure learning and question performance')
 for j,(t,b) in enumerate([('Learner outcomes','Track anonymised baseline and fresh test by domain, study hours, prior experience, accessibility issues, withdrawal and voluntary exam outcome. Report n, denominator and missing data.'),('Difficulty','Item proportion correct p = correct / attempted according to a prespecified missing-response policy. Review extreme values; very easy items may be suitable foundations, difficult items may be ambiguous.'),('Discrimination','After adequate samples, compare relationship between item correctness and total score excluding that item (e.g. corrected point-biserial). Negative patterns trigger review; do not calibrate from 30 learners alone.'),('Distractor function','Count each option chosen and compare results across ability bands. Never-selected distractors may be implausible; high performers selecting a wrong choice may indicate ambiguity.')]):
  x=L+j%2*(COL+G);y=109+j//2*174;doc.card(x,y,COL,163,t,b,fs=11.3)
 doc.callout(L,463,CW,82,'Acceptance target','Set review thresholds before collecting data (e.g. investigate extreme difficulty, negative discrimination and non-functioning distractors). Do not claim these thresholds or a local raw score correspond to ISACA scaled scoring.',10.8)
 doc.finish()
 doc.start('Pilot data governance','Consent, privacy and reporting')
 doc.card(L,112,COL,179,'Participant information and consent','Explain study purpose, time commitment, voluntary participation, what data will be collected, who can access it, retention and deletion, optional result sharing and withdrawal. Do not collect actual exam questions or recalled content.',fs=11.4)
 doc.card(XRIGHT,112,COL,179,'Data minimisation','Use random participant IDs; keep contact details separate if required. Record only broad prior experience, scores, time, feedback and optional official outcome. Avoid unnecessary personal details or exam screenshots. Restrict access and set retention before recruitment.',fs=11.2)
 doc.callout(L,309,CW,120,'Reporting outcomes','Publish aggregate cohort results with denominator and uncertainty, not personally identifiable data. Report both completion and pass outcomes among consenting candidates who reported results; note selection bias and missing outcomes. If outcome verification is voluntary and absent, mark it unknown.',11.4)
 doc.callout(L,443,CW,101,'Independent checks','An SME should not sign off their own authored question bank. A pilot analyst should use de-identified exports and report adverse findings. Version the question set and freeze the assessment used in a cohort.',11.1)
 doc.finish()
 doc.start('Release gates','Evidence-based commercial release',key='release')
 items=[('Curriculum & structure','60/60 topics, 43 task mapping in existing guide; 1,136 structurally checked','Delivered (editorial)'),('Reference traceability','60 topic-source rows; individual claim and edition verification','Mapped; independent verification pending'),('Question editorial review','90 new items / legacy flag register; independent dual review for all items','Partial; SME review pending'),('Pilot and outcome validation','Consented cohorts, pre/post assessments, calibrated data, voluntary results','Not conducted'),('Adaptive experience','Standalone HTML, client-side progress, no deployment or secure server','Prototype delivered; production QA pending'),('Commercial release decision','Legal rights, accessibility/security assessment, expert sign-off, reliable outcome evidence','Blocked until external evidence')]
 y=116
 for t,e,st in items:
  doc.line(L,y,R,y);doc.tx(L+5,y+16,t,'S',11.3,INK,limit=195);doc.ptext(L+206,y+5,e,327,'I',10.6,13,SECOND);doc.ptext(L+548,y+5,st,CW-556,'M',10.2,13,LINK);y+=59
 doc.callout(L,482,CW,65,'Do not overclaim','This package is an educational proof of concept. The proposed 95%+ product-readiness target is an acceptance ambition, not a measured score or a promise that 95% of candidates will pass.',10.7)
 doc.finish()
 doc.start('Implementation handoff','Integrate this prototype into Renshi Learning')
 doc.card(L,111,COL,167,'Content and assessment service','Store immutable course/lesson/item versions and rights metadata. Topic to lesson mapping is many-to-one; item has one primary topic. Server selects reserved items, hides keys until completion, records exposure and recomputes scores and readiness gates.',fs=11.2)
 doc.card(XRIGHT,111,COL,167,'Identity, privacy and isolation','Use authenticated member ID, tenant-scoped authorization and product entitlements. Encrypt persisted progress as appropriate, enforce least privilege, retain minimal data, audit admin actions, support export/deletion, and protect reviewer and pilot records.',fs=11.2)
 doc.card(L,291,COL,167,'Workflow and UX','Reuse Renshi design contracts and components. Provide accessible keyboard navigation, screen reader names, timers, resume and offline error recovery. Content statuses: draft, editorial reviewed, SME reviewed, pilot calibrated, approved, archived.',fs=11.2)
 doc.card(XRIGHT,291,COL,167,'Acceptance and testing','Unit test question allocation, denominators, timing, retake/freshness, gap ranking and gate decisions. Integration test tenant isolation, auth, score immutability, version migration and data lifecycle. E2E test every learning pathway and mobile/desktop layouts.',fs=11.2)
 doc.callout(L,474,CW,72,'Source pack','The accompanying ZIP contains question data, item-level review register, source map, editable prototype source, reviewer/pilot templates and implementation handoff. The prototype is not committed to or deployed in the Renshi application.',10.8)
 doc.finish()
 doc.save()
if __name__=='__main__':
 build_support();assessment();review()
