# Source provenance and scope

Checked 11 December 2026. Catalog claims are paraphrases, not verbatim quotations. Source dates below are publication dates from official WHO landing pages; they do not establish a current local legal obligation. Locators identify headings and sentences on these pages, not PDF pages. PDF retrieval was unavailable; no PDF provision was represented as read.

| ID | Identity / date | Exact locator | Supported contextual claim / limit |
|---|---|---|---|
| WHO-PFA-2011 | WHO, War Trauma Foundation and World Vision International; Psychological first aid: Guide for field workers; 2 October 2011; ISBN 9789241548205 | Overview, paragraph 1, sentence 3 | Framework respects dignity, culture and abilities. Background only; no local crisis procedures. |
| WHO-CRISIS-2021 | WHO; Mental health crisis services: promoting person-centred and rights-based approaches; 9 June 2021; ISBN 9789240025721 | Overview, paragraph 1, sentence 2 | Described services respect capacity/rights and avoid force/coercion. Background description, not a locally binding rule. |
| EXERCISE-1 | Fictional exercise team; fixture-v2 | S1 Scope through S5 Audit | Synthetic prototype authoring rules. No legal or institutional authority. |

Primary URLs: [WHO PFA overview](https://www.who.int/publications/i/item/9789241548205) and [WHO crisis-services overview](https://www.who.int/publications/i/item/9789240025721).

Offline execution consumes curated paraphrases and metadata, never remote documents. Trace claim-6 to WHO-PFA-2011 and open its Overview sentence. External changes, applicability and semantic support require human inspection; catalog membership cannot prove them.

Jurisdiction is intentionally unassigned. The deadline/timezone does not establish governing law. International background guidance is sufficient for this fictional authoring demo, not an institution's SOP. The policy-review scenario requires an institutional source and records unresolved local roles, privacy and handoff questions. Add legal claims only after scope is established and primary legal provisions have been inspected.

## v2 manifest and source lifecycle

sources/evidence.json is the current strict section manifest. sources/exercise_protocol.md is the fictional engineering-college protocol (exercise-v4); it is not a legal/institutional authority. config/source_versions.json pins reviewed versions. Two WHO overview records are retained as public_health chunks scoped international, with exact original locators and paraphrases. Legal records are intentionally absent until jurisdiction is supplied; ingestion supports that corpus and tests reject international/out-of-scope legal substitutions.

Curators extract exact sections/provenance, verify support and approval, compute the text checksum and explicitly mark supersession before ingestion. catalog.py writes a versioned checksummed index, not a web crawler/PDF/OCR system. Pin/source changes require a new run. Two different active values for one policy key/jurisdiction abstain. A record's approved flag is a human trust declaration, not software certification. No synthetic fixture is promoted to law.
