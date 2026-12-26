# Quality assurance and validation (internal)
The [validation and release plan](Renshi-CISA-Validation-and-Release-Plan.pdf) specifies the independent SME review, item and curriculum checks, candidate pilot, calibration, data governance, and release criteria.
 
## Inputs and evidence
- [Item review register](../source/output/cisa-mastery/item-review-register.csv): all 1,136 IDs and provenance; source pointers, editorial flags, and blank expert/pilot columns.
- [Topic-source map](../source/output/cisa-mastery/topic-source-map.csv): 60 knowledge areas linked to core guide pages and underlying references.
- [Structural audit results](../source/output/cisa-mastery/audit-stats.json): automated checks and editorial quality indicators.
- [Simulated engine tests](../source/output/cisa-mastery/engine-tests.json): 11 checks passed; real browser validation remains outstanding.
- [Expert review guidance](templates/expert-review-guidance.md), [claim review](templates/claim-review.csv), and [review-event register](templates/expert-review-events.csv).
- [Pilot protocol](templates/pilot-protocol.md), [participant information and consent draft](templates/participant-information-and-consent-draft.md), [participant template](templates/pilot-participants.csv), [item responses](templates/pilot-item-responses.csv), [lab grading](templates/pilot-lab-grading.csv), and [release-decision record](templates/release-decision.csv).
 
Keep actual learner records out of Git. All participant and review-event files are empty templates; the consent draft requires applicable approval. The current evidence is author/editor self-review and automated QA only. No human SME or candidate pilot has been completed. Review flagged legacy items, check all claims and keys independently, pilot, calibrate, resolve defects, and obtain approval before commercial readiness or pass-rate claims.
