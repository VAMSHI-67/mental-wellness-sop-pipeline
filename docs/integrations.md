# Live provider, scope, review and publishing integrations

## Live calls

OpenAI and Anthropic use the same chapter schema, workflow and gates. Credentials are read from environment/local .env, never stored in reports. Configure either OPENAI_API_KEY/OPENAI_MODEL or ANTHROPIC_API_KEY/ANTHROPIC_MODEL locally. Run `python scripts/verify_live.py --provider anthropic` (or openai). This first calls the official model-list API, validates the selected model and then runs the full synthetic workflow. It writes observed status to samples/live-verification.json and never substitutes mock. The actual configured Anthropic credential returned HTTP 401; no successful generation is claimed. Do not paste secrets into chat.

The Claude [Messages API](https://platform.claude.com/docs/en/api/messages/create) uses x-api-key, anthropic-version, max_tokens, system/messages and content text blocks. The adapter rejects incomplete stop reasons, malformed JSON and unsupported blocks; retries only bounded transient errors. Model support/version compatibility is independently verified by a successful live run, not inferred from simulated tests.

## India / Telangana / CMR Technical Campus

The user explicitly confirmed this scope. config/institution_profile.json records it; scenarios/cmrtc_india.json and sources/india_telangana_evidence.json exercise it. National IN evidence is eligible inside IN-TG; international legal text cannot substitute for national law. Undated documents use issued=null, not an invented publication date.

The UGC official PDF was read: page 2, Guidelines 2(i) and 2(iii), Students Services Centre. It is undated; current applicability still requires human review. The Mental Healthcare Act 2017, Act 10 of 2017, is registered with its real official source/section 23 locator, but direct full-PDF retrieval failed. The record remains unapproved until full provision/exceptions/currentness are checked. CMR's historical self-study-report counselling paragraph was discoverable in the official indexed PDF; full retrieval failed and no current policy approval was established. That record also remains unapproved. No contact details or emergency instructions are invented. User explicitly requested keeping college approval pending.

Run `python -m wellness_sop.app --scenario scenarios/cmrtc_india.json --catalog sources/india_telangana_evidence.json --plan config/cmrtc_chapters.json --out runs/cmrtc`. This is expected to block, not impersonate an approved institutional SOP. Synthetic EXERCISE templates are not silently treated as real college policy.

## Human semantic and policy review

Run `python -m wellness_sop.approvals --run-dir runs/demo --out runs/human-review-request.json`. The request binds every action/step/evidence set to the run fingerprint and action hashes. A real reviewer records supported/unsupported/uncertain verdicts and reasons plus identity/role/date and actual institutional-policy reference/document hash. Use --receipt path.json --out runs/human-review-report.json to verify coverage and binding. Stale/changed/duplicate claims, missing decisions, incomplete generation and uncleared deterministic gates cannot pass. No receipt has been fabricated. The validator checks declarations and integrity, not identity or institutional authority. Operational approval remains false even when declarations are complete.

## Actual conversation export

scripts/export_visible_chat.py exports recorded visible messages/tool events from a native Codex session snapshot, omitting non-user-visible runtime records. Contacts, local account paths and unrelated personal lookups are redacted with counts; source/export hashes and cutoff are retained. This is an actual redacted export, not a generated narrative. Later messages require a later snapshot. Inspect before publishing. The recorded native model identifier is documented as such; earlier generic self-description is not treated as an exact backend version.

## Publication

The user authorized publishing reviewed project artifacts publicly. GitHub browser and CLI were both signed out. After the user signs in to GitHub CLI, `python scripts/publish_github.py --repo VAMSHI-67/mental-wellness-sop-pipeline` creates/pushes the public repository and creates a release with source ZIP and demo. It verifies clean commit/ZIP identity first, uses actual returned repository/release/asset URLs and writes dist/submission-links.json. Do not invent URLs before success. OAuth consent/authentication remains a user-controlled step. No assessment form is submitted.

Observed CMR run: exit 1, partial_failure, score 28.57; governance/evidence background chapters drafted from the UGC source, other chapters blocked by absent approved material/dependencies. samples/cmrtc-public-context preserves the actual run. This expected gate is not represented as an approved SOP.


## Gemini integration (v2.2)

Gemini generateContent is supported with header-only API-key authentication, JSON-schema output, strict Python validation, bounded retries and truncation/block detection. The suite now has 59 tests including a full simulated Gemini workflow. No actual Gemini credential/generation is verified yet. See docs/gemini.md (or gemini.md from this directory) for setup and free-tier limitations. Google model/price access is account-dependent; no automatic model or billing-tier upgrade occurs.


## Verified live Gemini update

A real gemini-3.5-flash-lite run now generated and passed deterministic review for all seven synthetic chapters (100/100, no findings, no mock fallback). See [actual live verification](live_gemini_verification.md). Earlier notes saying live Gemini was unverified describe the prior state and are superseded by this record. Human semantic/institutional approval is still pending.
