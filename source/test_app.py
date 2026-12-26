from playwright.sync_api import sync_playwright
from pathlib import Path
import json
p=Path('output/cisa-mastery').resolve()
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--allow-file-access-from-files'])
 page=browser.new_page(viewport={'width':1440,'height':990})
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('dialog',lambda d:d.accept())
 page.goto((p/'Renshi-CISA-Adaptive-Learning.html').as_uri())
 assert page.get_by_text('1,136',exact=True).count() or page.get_by_text('1136', exact=True).count()
 page.screenshot(path='tmp/pdfs/landscape/mastery-app-overview.png',full_page=True)
 page.get_by_role('button',name='Study',exact=True).click()
 page.locator('#studyMode').select_option('mastery')
 assert 'Topic mastery' in page.locator('#qbody').inner_text()
 page.locator('input[name=choice]').first.check()
 page.locator('#confidence').select_option('guess')
 page.locator('#check').click()
 assert page.get_by_text('Answer reasoning',exact=False).count()
 page.screenshot(path='tmp/pdfs/landscape/mastery-app-study.png',full_page=True)
 page.get_by_role('button',name='Assessments',exact=True).click()
 page.locator('#run0').click()
 assert page.locator('#timer').is_visible()
 assert not page.get_by_text('Answer reasoning',exact=False).count()
 page.locator('input[name=choice]').nth(2).check()
 page.locator('#flag').click();page.locator('#next').click()
 page.get_by_role('button',name='Overview',exact=True).click()
 page.get_by_role('button',name='Assessments',exact=True).click()
 assert '1/30 answered' in page.locator('main').inner_text()
 page.locator('#prev').click()
 assert page.locator('input[name=choice]').nth(2).is_checked()
 page.locator('#submit').click()
 assert 'results' in page.locator('h1').inner_text()
 page.locator('#backResults').click()
 page.locator('#run1').click()
 assert 'First exposure' in page.locator('main').inner_text()
 # simulate time expiry; timer auto submits when past deadline
 page.evaluate('S.active.deadline=Date.now()-10;timer()')
 assert 'time expired' in page.locator('main').inner_text()
 page.locator('#backResults').click();page.locator('#run1').click()
 assert 'Retake' in page.locator('main').inner_text()
 page.locator('#submit').click()
 page.get_by_role('button',name='Flashcards',exact=True).click()
 page.locator('#flip').click();page.locator('#known').click()
 assert page.evaluate('Object.keys(S.cards).length')==1
 page.get_by_role('button',name='Audit labs',exact=True).click()
 page.locator('#notes0').fill('Audit workpaper: reconcile scope.')
 page.locator('details').first.locator('summary').click()
 for i in range(3):page.locator('#lab0_'+str(i)).check()
 assert page.locator('#labscore0').inner_text()=='3/4 points'
 page.get_by_role('button',name='Overview',exact=True).click()
 page.locator('#official').fill('8');page.locator('#saveOfficial').click()
 assert page.evaluate('S.official')==8
 assert page.evaluate('validate(JSON.parse(JSON.stringify(S))).version')=='2026-12-26-mastery-1'
 assert page.evaluate("(()=>{let t=def();t.official=99;try{validate(t);return false}catch{return true}})()")
 saved=page.evaluate('JSON.stringify(S)');page.reload();assert page.evaluate('JSON.stringify(S)')==saved
 # Simulated perfect first attempts verify gate logic without claiming real learner results.
 assert page.evaluate("""(()=>{let prev=S;S=def();for(const code of topics){let qs=D.items.filter(q=>q.code===code&&studyGroups.has(q.group));let a=qs.find(q=>q.group==='Topic mastery');for(const q of [qs[0],qs[1],a])S.attempts.push({id:q.id,answer:q.correct,at:1,kind:'study',confidence:'sure'})}for(const group of ['Diagnostic','Fresh assessment','Mock 1','Mock 2']){let qs=D.items.filter(q=>q.group===group);S.sessions.push({id:group,group,ids:qs.map(q=>q.id),answers:Object.fromEntries(qs.map(q=>[q.id,q.correct])),flags:{},started:1,deadline:2,finished:2,fresh:true})}for(const l of D.labs)S.labs[l.id]={checked:[true,true,true,false],notes:''};S.official=8;let ok=gates().every(g=>g.ok);S=prev;return ok})()""")
 # first-attempt metrics unaffected by repeat response; groups exact.
 assert page.evaluate("D.items.filter(q=>q.group==='Mock 1').length") == 150
 assert page.evaluate("D.items.filter(q=>q.group==='Fresh assessment').length") == 30
 page.set_viewport_size({'width':390,'height':844});page.get_by_role('button',name='Overview',exact=True).click()
 page.screenshot(path='tmp/pdfs/landscape/mastery-app-mobile.png',full_page=True)
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
 print('PASS: adaptive selection, response and rationale, timed baseline, hidden solutions, flags, navigation/resume, timeout, retake freshness, flashcards, lab rubrics, official score, import validation, reload persistence, synthetic mastery gates, mobile overflow.')
 print('JS errors',errors);assert not errors
 browser.close()
