# Renshi CISA — complete offline learning application

## Recommended: one file, all material

The complete self-contained **Renshi-CISA-Complete-Learning.html** (about 19 MB) was supplied directly as a single-file download; it is generated from the repository and is not tracked here because the upload transport rejected its size. If you already have the file, save it locally and open it in a modern desktop browser. To create it using this repository, run the commands below. No installation, account, server, internet or external dependencies are required to use the included material.

| Section | What to do |
| --- | --- |
| Overview | Follow the recommended next step and monitor first-attempt accuracy, course completion and seven readiness gates. |
| Learn | Work through 79 searchable modules: original lessons, core scenarios, diagrams, expanded foundations and audit-mindset lessons. Add your own notes, mark lessons complete and jump to linked practice. |
| Practice | Choose adaptive, topic-mastery, or incorrect/uncertain review. Filter by domain and knowledge area; see the explanation for each option. |
| Assessments | Baseline and fresh tests plus three 150-question timed mocks. Flag, navigate, resume before the wall-clock deadline, and submit; receive raw scores, domain and topic breakdowns, every rationale and a downloadable CSV report. |
| Flashcards | Review 60 topic-specific cards with spaced recall. |
| Audit labs | Work through 10 fictional cases and evidence exhibits, enter workpapers, then self-assess against rubrics. |
| Reference | Search 64 terms, see the 60-area map and 43 published task mappings, revise 12 decision rules, follow the study plan and view external sources. |
| PDF library | Access all nine original PDFs (764 pages) without internet. View or download inside the app. Opening a diagnostic or reserved question/solution PDF conservatively marks the corresponding test exposed. |

The app uses local browser storage and supports progress export/import. Export before replacing or renaming the HTML, switching browsers or clearing storage. Older simulator exports may be imported into the complete edition. External reference links need internet; a browser that blocks inline PDF previews can still download the embedded PDFs.

The legacy compact [Adaptive Learning simulator](Renshi-CISA-Adaptive-Learning.html) remains available if only the questions and exams are required.

**Important:** The 18 automated simulated workflow and data-integrity checks pass, including byte-level identity of all nine PDFs. Actual browser/device compatibility and accessibility acceptance have not yet been verified. The browser app contains its answer keys, permits local progress manipulation, and is not a secure proctored engine. Test results are educational raw scores, not ISACA scaled scores or pass predictions. Read [validation](../validation/README.md) and the [source guide](../source/README.md).

## Rebuild the complete one-file edition

Run from the repository root with Python 3 and Node.js installed:

```bash
cd source
python -m pip install -r requirements.txt
python mastery_data.py
python build_complete_app.py
node test_complete.js
```

The result is `source/output/cisa-mastery/Renshi-CISA-Complete-Learning.html`. Distribute just that HTML file. No dependencies are needed by learners. The builder uses the adjacent original nine PDF documents, the editable course sources and frozen question data. The test report validates embedded document checksums, not candidate outcomes.
