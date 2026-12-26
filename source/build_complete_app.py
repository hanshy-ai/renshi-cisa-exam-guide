"""Build a single offline Renshi CISA learning app from the original study sources."""
import base64, io, json, re, hashlib
from pathlib import Path
from collections import defaultdict
from PIL import Image
import fitz
import landscape as l

P=Path("output/cisa-mastery"); P.mkdir(parents=True,exist_ok=True)
def b64(p): return base64.b64encode(Path(p).read_bytes()).decode()
def find(name):
    for directory in [Path("output/pdf"),P,Path("../study-guide"),Path("../practice"),Path("../assessments/questions"),Path("../assessments/solutions"),Path("../validation")]:
        p=directory/name
        if p.is_file(): return p
    raise FileNotFoundError(name)
data=json.loads((P/"data.json").read_text())
guide=fitz.open(find("CISA-Exam-Cram.pdf"))
bylesson=defaultdict(list)
for row in l.cov: bylesson[row[4]].append(row[0])
module=[]
for typ,key in l.schedule:
    if typ=="lesson":
        d,t,lead,steps,rows,example,focus=l.lessons[key]
        module.append(dict(id=key,domain=0 if d=="F" else int(d),kind="lesson",title=t,lead=lead,steps=[dict(label=s,detail="") for s in steps],rows=rows,example=example,focus=focus,topics=bylesson[key],page=l.lp[key]))
    elif typ=="note":
        d,t,stage,lead,rows,case,stem,opts,ans=l.notes[key-1]
        q=next(q for q in data["items"] if q["id"]==f"Q{key:02}")
        module.append(dict(id=f"core-{key}",domain=d,kind="case",title=t,lead=lead,stage=stage,rows=rows[1:],exampleTitle=case[0],example=case[1],question=q["id"],topics=[q["code"]],page=l.qp[key]))
    else:
        p=guide[l.vp[key]-1]
        # Export the actual vector diagram page faithfully as a high-resolution WebP image.
        pix=p.get_pixmap(matrix=fitz.Matrix(1.8,1.8),alpha=False)
        im=Image.frombytes("RGB",(pix.width,pix.height),pix.samples)
        buf=io.BytesIO();im.save(buf,"WEBP",quality=90,method=6)
        txt=p.get_text("text"); lines=[s.strip() for s in txt.splitlines() if s.strip()]
        # Use the visual's own main title rather than the footer/header.
        title={"audit":"Audit workflow","evidence":"Evidence and testing direction","governance":"Governance and accountability","vendors":"Third-party assurance","projects":"Project governance","release":"Change and release control","operations":"Service operations","recovery":"Business impact and recovery","backups":"Backup and restore chains","access":"Access management","crypto":"Cryptography and trust","response":"Incident response and forensics"}[key]
        module.append(dict(id="visual-"+key,domain=next(d for d in range(5,0,-1) if l.vp[key]>=l.dp[d]),kind="visual",title=title,lead="Read the diagram, then explain each step or relationship in your own words.",visual="data:image/webp;base64,"+base64.b64encode(buf.getvalue()).decode(),transcript=txt,topics=[],page=l.vp[key]))
found=[]
for i,row in enumerate(l.read("foundations.tsv"),1):
    title,lead,steps,t1,b1,t2,b2,rule=row
    found.append(dict(id="foundation-"+str(i),domain=0,kind="extension",title=title,lead=lead,steps=[dict(label=x.split(":",1)[0],detail=x.split(":",1)[1]) for x in steps.split("~")],rows=[[t1,b1],[t2,b2]],focus=rule,topics=[],companionPage=i+2))
mind=[]
for i,row in enumerate(l.read("mindset.tsv"),1):
    title,lead,t1,b1,t2,b2,t3,b3=row
    mind.append(dict(id="mindset-"+str(i),domain=0,kind="mindset",title=title,lead=lead,rows=[[t1,b1],[t2,b2]],focusTitle=t3,focus=b3,topics=[],companionPage=11+i))
# Insert introductory material before the domain lessons.
index=next(i for i,m in enumerate(module) if m["domain"]!=0)
module=module[:index]+found+mind+module[index:]
for c,t in data["topics"].items():
    t["lessonId"]=next(m["id"] for m in module if m.get("page")==t["guidePage"] and m["kind"]=="lesson")
docs=[]
for name,category,desc in [
    ("CISA-Exam-Cram.pdf","Study","Core guide, curriculum map, glossary and research."),
    ("Renshi-CISA-Mastery-and-Audit-Labs.pdf","Study","Expanded foundations, mastery, labs, recall and references."),
    ("Renshi-CISA-Readiness-Workbook.pdf","Practice","Baseline and readiness workbook."),
    ("Renshi-CISA-Practice-Bank.pdf","Practice","All study drills, domain checkpoints and explanations."),
    ("Renshi-CISA-Fresh-Assessment.pdf","Questions","Reserved 30-item assessment; opening counts as prior exposure conservatively."),
    ("Renshi-CISA-Mock-Exams.pdf","Questions","Three 150-question assessments; opening counts as prior exposure conservatively."),
    ("Renshi-CISA-Fresh-Assessment-Solutions.pdf","Solutions","Only after completing the fresh assessment."),
    ("Renshi-CISA-Mock-Solutions.pdf","Solutions","Only after completing the corresponding mocks."),
    ("Renshi-CISA-Validation-and-Release-Plan.pdf","Editorial","Internal review, validation and pilot framework.")]:
    p=find(name); raw=p.read_bytes()
    with fitz.open(p) as d: pages=len(d)
    docs.append(dict(name=name,category=category,description=desc,pages=pages,sha256=hashlib.sha256(raw).hexdigest(),base64=base64.b64encode(raw).decode(),exposure=["Fresh assessment"] if "Fresh-Assessment" in name else ["Mock 1","Mock 2","Mock 3"] if "Mock-" in name else ["Diagnostic"] if "Readiness-Workbook" in name else []))
data.update(modules=module,glossary=[dict(term=a,definition=b) for a,b in l.read("glossary.txt")],
    tasks=[dict(id=a,objective=b,refs=c.split(","),case="core-"+d if d!="0" else None) for a,b,c,d in l.tasks],
    recap=[dict(title=a,body=b,case="core-"+str(c)) for a,b,c in l.recaps],
    plan=[dict(week=a,title=b,detail=c) for a,b,c in [
        ("Week 1","Foundations and audit mindset","Complete the baseline; work through 15 technical foundations and five auditor-mindset lessons."),
        ("Week 2","Domain 1 · Auditing","Planning, evidence, controls, sampling, reporting and follow-up."),
        ("Week 3","Domain 2 · Governance","Risk ownership, strategy, policies, sourcing and assurance."),
        ("Week 4","Domain 3 · Acquisition and development","Business case, methodologies, testing, change and migration."),
        ("Week 5","Domain 4 · Operations and resilience","Production, service management, continuity and recovery."),
        ("Week 6","Domain 5 · Protection","Identity, network, cryptography, security and incident response."),
        ("Week 7","Mastery, labs and recall","Complete all 60 mastery questions, 10 labs and the fresh assessment; target weak areas."),
        ("Week 8","Exam simulation","Complete two distinct full mocks under exam conditions; close remaining gaps.")]],
    documents=[{k:v for k,v in doc.items() if k!="base64"} for doc in docs])
assert len(module)==79 and len(data["glossary"])==64 and len(data["tasks"])==43 and all(any(m["id"]==t["lessonId"] for m in module) for t in data["topics"].values())
def js(x): return json.dumps(x,ensure_ascii=False,separators=(",",":")).replace("</","<\\/")
template=Path("complete_app.html").read_text().replace("__LEARN_FUNCTIONS__",Path("complete_learning.js").read_text())
s=template.replace("__FONT__",b64("tmp/pdfs/landscape/Inter-400.ttf")).replace("__FONT600__",b64("tmp/pdfs/landscape/Inter-600.ttf")).replace("__LOGO__",b64("renshi-logo.png")).replace("__DATA__",js(data)).replace("__PDFS__",js({doc["name"]:doc["base64"] for doc in docs}))
out=P/"Renshi-CISA-Complete-Learning.html"; out.write_text(s)
print(f"{out}: {out.stat().st_size:,} bytes | {len(module)} lessons/diagrams | {len(data['items'])} questions | {len(docs)} PDFs ({sum(d['pages'] for d in docs)} pages)")
