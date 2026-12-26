function bindLessonLinks(){document.querySelectorAll('[data-lesson]').forEach(b=>b.onclick=()=>openLesson(b.dataset.lesson))}
function bindPracticeLinks(){document.querySelectorAll('[data-practice]').forEach(b=>b.onclick=()=>practiceTopic(b.dataset.practice))}
function openLesson(id){if(!MODULES.has(id)||S.active)return;lessonId=id;learnQuery='';learnFilter='all';go('Learn')}
function practiceTopic(c){if(!D.topics[c]||S.active)return;filter=c[0];topicFilter=c;practiceMode='adaptive';studyQ=null;studyDone=false;go('Study')}
function coreQuestion(id){const q=Q.get(id);if(!q||S.active||!studyGroups.has(q.group))return;filter=q.code[0];topicFilter=q.code;practiceMode='adaptive';studyQ=q;studyDone=false;go('Study')}
function labelDomain(n){return n===0?'Foundations & auditor mindset':'Domain '+n+' · '+D.domains.find(d=>d.id===n).name}
function moduleBody(m){
 let flow=m.steps?.length?'<h2>Concept flow</h2><div class="flow">'+m.steps.map((a,i)=>(i?'<div class="flowarrow" aria-hidden="true">→</div>':'')+'<div class="flowstep"><strong>'+esc(a.label)+'</strong>'+(a.detail?'<small>'+esc(a.detail)+'</small>':'')+'</div>').join('')+'</div>':'';
 let rows=(m.rows||[]).map(([a,b])=>'<section class="concept"><h3>'+esc(a)+'</h3><p>'+esc(b)+'</p></section>').join('');
 let visual=m.visual?'<img class="diagram-image" src="'+m.visual+'" alt="'+esc(m.title)+' — illustrated review from the original landscape guide"><details><summary>Accessible text from the diagram page</summary><div class="diagram-transcript">'+esc(m.transcript)+'</div></details>':'';
 let examples=m.example?'<div class="exhibit section"><strong>'+esc(m.exampleTitle||'Worked example')+'</strong><p>'+esc(m.example)+'</p></div>':'';
 let focus=m.focus?'<div class="notice section"><strong>'+esc(m.focusTitle||'Exam focus')+'</strong><p>'+esc(m.focus)+'</p></div>':'';
 let practice=m.question?'<div class="card section"><h3>Check your understanding</h3><p>Answer the matching core-guide scenario and review the full rationale.</p>'+button('moduleQuestion','Try the question','primary')+'</div>':'';
 let links=m.topics.length?'<div class="card section"><h3>Practice linked knowledge areas</h3>'+m.topics.map(c=>'<div class="row result-row"><span><strong>'+esc(c)+'</strong> '+esc(D.topics[c].title)+'</span><button class="right" data-practice="'+c+'">Practise</button></div>').join('')+'</div>':'';
 return flow+visual+rows+examples+focus+practice+links;
}
function learn(){
 if(!lessonId||!MODULES.has(lessonId))lessonId=S.lastLesson||D.modules[0].id;
 const m=MODULES.get(lessonId); S.lastLesson=m.id;save();
 get('main').innerHTML='<div class="row"><div><h1>Learn</h1><p class="muted">Read the full course, explore the diagrams, then practise the concepts with related questions.</p></div><div class="right"><span class="pill">'+moduleCounts()+'/'+D.modules.length+' modules complete</span></div></div><div class="learning-shell"><aside class="card learning-index"><label for="lessonSearch"><strong>Find a lesson</strong></label><input class="search" id="lessonSearch" placeholder="Search concepts, e.g. RTO or sampling" type="search" value="'+esc(learnQuery)+'"><select id="learnFilter" aria-label="Course section" style="width:100%;margin-top:8px"><option value="all">All sections</option><option value="0">Foundations & mindset</option>'+D.domains.map(d=>'<option value="'+d.id+'">Domain '+d.id+'</option>').join('')+'<option value="incomplete">Not completed</option><option value="completed">Completed</option></select><p class="muted small" id="lessonCount"></p><div id="lessonList" class="lesson-list"></div></aside><article class="card lesson-text"><div class="lesson-head"><span class="pill">'+esc(labelDomain(m.domain))+'</span><span class="small muted">'+(m.page?'Core guide p. '+m.page:'Mastery guide p. '+m.companionPage)+'</span>'+(S.reading[m.id]?'<span class="pill good">Completed</span>':'')+'</div><h1>'+esc(m.title)+'</h1><p>'+esc(m.lead)+'</p>'+moduleBody(m)+'<h2>My study notes</h2><textarea class="note-field" id="lessonNotes" maxlength="10000" placeholder="Explain the objective, risk, control and evidence in your own words.">'+esc(S.lessonNotes[m.id]||'')+'</textarea><p class="small muted">Notes and completion are stored locally; export your progress to back them up.</p><div class="row section">'+button('prevLesson','Previous lesson')+button('markLesson',S.reading[m.id]?'Mark incomplete':'Mark complete',S.reading[m.id]?'':'primary')+button('nextLesson','Next lesson')+'</div></article></div>';
 get('learnFilter').value=learnFilter;
 function list(){
  let q=learnQuery.trim().toLowerCase(),matches=D.modules.filter(x=>(learnFilter==='all'||learnFilter==='completed'&&S.reading[x.id]||learnFilter==='incomplete'&&!S.reading[x.id]||String(x.domain)===learnFilter)&&(!q||[x.title,x.lead,x.example,x.focus,x.rows?.flat().join(' '),x.steps?.map(t=>t.label+' '+t.detail).join(' '),x.transcript,x.topics.map(c=>D.topics[c].title).join(' ')].join(' ').toLowerCase().includes(q)));
  get('lessonCount').textContent=matches.length+' matching modules';
  get('lessonList').innerHTML=matches.length?matches.map(x=>'<button data-lesson-choice="'+esc(x.id)+'" class="'+(x.id===m.id?'selected':'')+'"><span class="'+(S.reading[x.id]?'done-mark':'empty-mark')+'">'+(S.reading[x.id]?'✓':'○')+'</span><span>'+esc(x.title)+'<br><small>'+esc(x.domain===0?x.kind==='mindset'?'Auditor mindset':'Technical foundation':'Domain '+x.domain+' · '+x.kind)+'</small></span></button>').join(''):'<p>No matching modules.</p>';
  document.querySelectorAll('[data-lesson-choice]').forEach(b=>b.onclick=()=>{lessonId=b.dataset.lessonChoice;learn()});
 }
 get('lessonSearch').oninput=e=>{learnQuery=e.target.value;list()};
 get('learnFilter').onchange=e=>{learnFilter=e.target.value;list()};
 get('lessonNotes').oninput=e=>{S.lessonNotes[m.id]=e.target.value;save()};
 const pos=D.modules.indexOf(m);get('prevLesson').disabled=pos===0;get('nextLesson').disabled=pos===D.modules.length-1;
 bind('prevLesson',()=>{if(pos>0){lessonId=D.modules[pos-1].id;learn()}});bind('nextLesson',()=>{if(pos<D.modules.length-1){lessonId=D.modules[pos+1].id;learn()}});bind('markLesson',()=>{S.reading[m.id]=!S.reading[m.id];save();learn()});
 bind('moduleQuestion',()=>coreQuestion(m.question));bindPracticeLinks();list();
}
function resources(){
 get('main').innerHTML='<h1>Reference</h1><p class="muted">Search terminology, review decision rules, check syllabus coverage and plan the learning journey.</p><div class="row section">'+[['glossary','Glossary'],['map','Curriculum map'],['tasks','43 audit tasks'],['recap','Quick revision'],['plan','Study plan'],['sources','Sources & limits']].map(([id,title])=>'<button data-reference="'+id+'" class="'+(refTab===id?'primary':'')+'">'+esc(title)+'</button>').join('')+'</div><div id="refBody"></div>';
 document.querySelectorAll('[data-reference]').forEach(b=>b.onclick=()=>{refTab=b.dataset.reference;refQuery='';resources()});
 if(refTab==='glossary'){
  get('refBody').innerHTML='<div class="card"><h2>'+D.glossary.length+' technical terms</h2><input id="refSearch" class="search" value="'+esc(refQuery)+'" type="search" aria-label="Search glossary" placeholder="Search acronym or definition"><div class="ref-list section" id="glossaryList"></div></div>';
  function show(){let q=refQuery.toLowerCase().trim();let a=D.glossary.filter(x=>(x.term+' '+x.definition).toLowerCase().includes(q));get('glossaryList').innerHTML=a.length?a.map(x=>'<div class="result-row"><h3>'+esc(x.term)+'</h3><p>'+esc(x.definition)+'</p></div>').join(''):'<p>No matching terms.</p>'}
  get('refSearch').oninput=e=>{refQuery=e.target.value;show()};show();
 }else if(refTab==='map'){
  let m=masteryStats();
  get('refBody').innerHTML='<div class="card"><h2>60 knowledge areas</h2><div class="scroll"><table><thead><tr><th>Area</th><th>Lesson</th><th>First attempts</th><th>Practice</th></tr></thead><tbody>'+topics.map(c=>'<tr><td><strong>'+esc(c)+'</strong> '+esc(D.topics[c].title)+'</td><td><button data-lesson="'+D.topics[c].lessonId+'">'+esc(D.topics[c].guideLesson)+'</button></td><td>'+m[c].good+'/'+m[c].tested+'</td><td><button data-practice="'+c+'">Practise</button></td></tr>').join('')+'</tbody></table></div></div>';bindLessonLinks();bindPracticeLinks();
 }else if(refTab==='tasks'){
  get('refBody').innerHTML='<div class="card"><h2>43 published learning outcomes</h2><p>Mapping is editorial curriculum coverage, not proof of job competence.</p>'+D.tasks.map(t=>'<div class="result-row"><strong>'+esc(t.id.padStart(2,'0')+' · '+t.objective)+'</strong><div class="row section">'+t.refs.map(r=>MODULES.has(r)?'<button data-lesson="'+r+'">'+esc(MODULES.get(r).title)+'</button>':D.topics[r]?'<button data-practice="'+r+'">'+esc(r+' · '+D.topics[r].title)+'</button>':'').join('')+(t.case?'<button data-lesson="'+t.case+'">Core case</button>':'')+'</div></div>').join('')+'</div>';bindLessonLinks();bindPracticeLinks();
 }else if(refTab==='recap'){
  get('refBody').innerHTML='<div class="grid">'+D.recap.map(x=>'<div class="card"><h2>'+esc(x.title)+'</h2><p>'+esc(x.body)+'</p><button data-lesson="'+x.case+'">Open related case</button></div>').join('')+'</div>';bindLessonLinks()
 }else if(refTab==='plan'){
  get('refBody').innerHTML='<div class="grid path-grid">'+D.plan.map(x=>'<div class="card"><span class="pill">'+esc(x.week)+'</span><h3 style="margin-top:10px">'+esc(x.title)+'</h3><p>'+esc(x.detail)+'</p></div>').join('')+'</div><div class="card"><h2>Adjust to evidence, not just time</h2><p>Use the dashboard and distinct first-attempt scores to decide what to revisit. The official sample quiz is a separate external resource. Targets in this app are study heuristics; no pass probability is established.</p></div>'
 }else{
  get('refBody').innerHTML='<div class="card"><h2>Authoritative references and external benchmarks</h2>'+Object.entries(D.sources).map(([id,s])=>'<div class="result-row"><strong>'+esc(id)+'</strong> · <a href="'+esc(s.url)+'" target="_blank" rel="noopener">'+esc(s.name)+'</a><br><small>'+esc(s.note)+'</small></div>').join('')+'</div><div class="card section"><h2>Content provenance, privacy and limitations</h2><p>Independent Renshi preparation. 1,046 legacy items (930 template-family, 116 other original) and 90 individually authored items. No actual or leaked exam items. Structural and curriculum mapping do not prove technical accuracy or calibrated exam difficulty. Independent SME review and candidate pilot are pending. See the validation plan in the PDF library.</p><p>This file contains all questions, keys and PDFs including reserved assessments. It is intentionally self-administered, not proctored, and does not prevent source inspection. Export/import and self-reported practice results may be altered. Data stays in browser storage unless you export it. External links need internet access. Use official ISACA study material under its separate terms.</p></div>'
 }
}
let PDF_CACHE=null,viewUrl=null;
function downloadBlob(blob,name){let u=URL.createObjectURL(blob);let a=document.createElement('a');a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),1500)}
function exportAssessment(result){
 let s=score(result),quote=x=>'"'+String(x).replace(/"/g,'""')+'"',rows=[['Assessment',result.group],['Raw score',s.n+'/'+s.total],['Raw percent',s.percent],['First exposure',result.fresh?'Yes':'No'],['Unanswered',s.total-s.answered],['Disclaimer','Independent practice raw score, not an ISACA scaled score.'],[],['Domain','Correct','Total','Percent'],...D.domains.map(d=>[d.name,s.by[d.id].correct,s.by[d.id].total,pct(s.by[d.id].correct,s.by[d.id].total)]),[],['Item','Area','Response','Correct answer','Outcome','Rationale'],...result.ids.map(id=>{let q=Q.get(id),a=result.answers[id];return [id,q.code,a===undefined?'Unanswered':'ABCD'[a],'ABCD'[q.correct],a===q.correct?'Correct':a===undefined?'Unanswered':'Incorrect',q.why[q.correct]]})];
 downloadBlob(new Blob([rows.map(r=>r.map(quote).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}),'renshi-cisa-'+result.group.toLowerCase().replaceAll(' ','-')+'-result.csv');
}
function library(){
 get('main').innerHTML='<h1>Offline PDF library</h1><p class="muted">All nine originals are included in this single file. Use the native lessons and exams first, or open/download the landscape edition for reference. Opening a reserved question or answer PDF conservatively marks the relevant assessment as exposed.</p><div class="card"><h2>Study materials and assessments</h2>'+D.documents.map((d,i)=>'<div class="doc-row"><div><span class="pill '+(d.exposure.length?'warn':'')+'">'+esc(d.category)+'</span><h3 style="margin-top:7px">'+esc(d.name)+'</h3><p class="muted">'+d.pages+' pages · '+esc(d.description)+'</p></div><div class="row">'+button('viewPDF'+i,'View PDF')+button('savePDF'+i,'Download')+'</div></div>').join('')+'</div><div id="pdfViewer" class="section"></div>';
 D.documents.forEach((d,i)=>{bind('viewPDF'+i,()=>openPDF(d,true));bind('savePDF'+i,()=>openPDF(d,false))})
}
function openPDF(d,view){
 if(S.active){alert('Submit the active assessment before opening a document.');return}
 let newExposure=d.exposure.filter(g=>!S.exposed.includes(g)&&!S.sessions.some(s=>s.group===g));
 if(newExposure.length&&!confirm('Opening this PDF will mark '+newExposure.join(', ')+' as exposed, even if you do not read the questions or answers. Use the simulator first if you want a fresh score. Continue?'))return;
 try{
  if(!PDF_CACHE)PDF_CACHE=JSON.parse(get('pdfdata').textContent);
  const str=atob(PDF_CACHE[d.name]),bytes=new Uint8Array(str.length);
  for(let i=0;i<str.length;i++)bytes[i]=str.charCodeAt(i);
  const blob=new Blob([bytes],{type:'application/pdf'});S.exposed=[...new Set([...S.exposed,...d.exposure])];save();
  if(view){if(viewUrl)URL.revokeObjectURL(viewUrl);viewUrl=URL.createObjectURL(blob);get('pdfViewer').innerHTML='<div class="card"><div class="row"><h2>'+esc(d.name)+'</h2><button class="right" id="closeViewer">Close preview</button></div><p class="small">If the browser cannot display PDFs here, use Download above.</p><iframe title="'+esc(d.name)+'" src="'+viewUrl+'" style="width:100%;height:80vh;border:1px solid #dedede;border-radius:10px"></iframe></div>';bind('closeViewer',()=>{URL.revokeObjectURL(viewUrl);viewUrl=null;get('pdfViewer').innerHTML=''})}
  else downloadBlob(blob,d.name);
 }catch(e){alert('Could not open PDF: '+e.message)}
}
