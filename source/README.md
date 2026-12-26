# Renshi Learning — CISA implementation and validation pack
Version: 2026-12-26-mastery-1. Internal editorial material containing answer keys; do not publish as the learner assessment API or give to a candidate whose assessment is intended to be fresh.

## Contents
- data.json: canonical 1,136 question items, 60 topics, 60 recall cards, 10 labs, source references and study/assessment groups. Legacy 1,046 items + 60 newly authored topic mastery + 30 reserved fresh assessment.
- item-review-register.csv: 1,136 structure checks, editorial provenance/level classifications, review priorities, flags, source mapping and blank expert/pilot fields. Flags are heuristics, not faults established by an SME. 930 legacy template-family items warrant further revision and review.
- topic-source-map.csv: 60 topic links to existing 92-page cram guide and reference sources. These are pointers, not claim-level verification.
- Source scripts, editable lesson/question/lab text, brand assets, legacy item source, Inter fonts with licence. All rights to Renshi artwork reserved by owner.
- Validation templates (empty; no real participants or results) live in [../validation/templates](../validation/templates). Existing PDFs are in the learner-facing folders.
- Node engine tests (11 passing); PDF structural/render QA (118 pages, 90 radio groups, zero detected text overlap/clipping/internal-link defects). Real browser testing pending: Chromium binary was unavailable in build environment.

## Rebuild
Run from this directory. Requires Python 3, the packages in requirements.txt, and Node.js:
```
python -m pip install -r requirements.txt
python mastery_data.py
python build_html.py
python build_mastery_pdfs.py
python qa_mastery.py
node test_engine.js
```
Artifacts are created in output/cisa-mastery/. To test the actual UI, install Playwright and Chromium and adapt test_app.py to the installed executable or Playwright's managed Chromium. Do not substitute simulated DOM tests for real-device acceptance. Open generated HTML locally in a modern browser; retain exported progress before switching devices. Browser storage policies vary. Sources requiring network or licences are not embedded.

## Candidate readiness (heuristics, not pass prediction)
1. Complete 30-item baseline.
2. Attempt at least two distinct study items in each of 60 topics.
3. First attempt 60 mastery items; at least 48 correct.
4. First-attempt fresh 30-item assessment: >=80% total and >=70% per domain.
5. Two different first-attempt full mocks: each >=80% overall and >=70% per domain.
6. Self-assess 10 labs at 3/4 or above each; independent grading preferred.
7. Self-report official 10-question practice quiz results >=8/10.
A pass here is not an ISACA scaled score or predicted exam outcome.

## Production handoff
Use versioned content tables for courses, topics, lessons, item versions, sources/rights, assessment forms, attempt events, lab submissions and recalls. Store keys only on a protected server; expose the options and stem for an authorized active session. Freeze item/form versions; use server-authoritative deadline, answer submission and scoring, and an append-only first-attempt/exposure log. Retakes and prior exposure must not create fresh evidence. Require Renshi authentication, entitlement and tenant scope for every user and admin API. Recalculate readiness from persisted events; flag version changes and migrate prior progress only if appropriate. Validate export/import with access control and strict schema. Build UI using platform design contracts. Implement accessibility (keyboard, focus, screen readers, responsive layouts and reasonable accommodations), audit logs, data lifecycle and privacy controls. The standalone HTML uses localStorage and baked-in keys; it is not a secure or production-integrated assessment service. No repository commit or deployment made. 

## Release status
Educational proof of concept; external review, item calibration and outcome pilot not conducted. Before commercial release, independently verify technical accuracy, the exam-current outline/edition, all keys, distractors and fairness; revise or replace flagged legacy questions; pilot then calibrate as described in ../validation/templates/pilot-protocol.md; confirm intellectual property and accessibility/security. Never publish dump, recalled live exam items or third-party paid question text. References are public links; obtain official material separately under its terms. Public sample style is a benchmark, not a psychometric equivalence claim.

## Legacy guide and bank rebuild
The frozen legacy item source is `tmp/pdfs/landscape/items.json`. Run `python landscape.py` to regenerate the five original landscape PDFs into `output/pdf/`. `make_items.py` and its scenario/diagnostic inputs are included for editing legacy question families; regenerating them may change assessment versions. Do not overwrite a frozen form with edited questions without updating its version and reviewing the new keys.

## Complete all-in-one offline application

Run `python build_complete_app.py` from this directory after generating the canonical data JSON with `python mastery_data.py`. It builds `output/cisa-mastery/Renshi-CISA-Complete-Learning.html` using `complete_app.html`, `complete_learning.js`, the frozen study content and all nine PDF files in the adjacent repository folders (or rebuilt local output PDFs). The builder faithfully embeds the original PDFs; 12 diagram images use the vector guide pages as the source. Run `node test_complete.js` to check the learning and exam logic, content mapping, progress migration and exact embedded PDF SHA-256. See [complete application](../app/README.md).

The full generated HTML is delivered separately (not checked into Git); the source builds it locally. The HTML can be distributed independently. It embeds answer-bearing material, so it is for self-administered preparation, not secure assessments. The test script uses a simulated DOM and storage, not a real browser.
