# Operator manual — v2

## Purpose and setup

Use this program to author synthetic SOP exercises for trained Engineering College reviewers. It does not assess an individual, prescribe treatment, contact emergency services or authorize policy adoption. Inspect input text yourself: synthetic=true is a declaration, not a personal-data detector. EXERCISE is a fictional scope, not a jurisdiction with laws.

Follow README's Python 3.11+ setup. requirements.txt contains no third-party packages, so offline installation and execution need no registry. The optional installed console script uses pinned setuptools; direct module execution is the offline reviewer path. Every command runs from project root unless all input paths are supplied.

.env is optional. Only OPENAI_API_KEY and OPENAI_MODEL plain assignments are accepted, with comments/optional surrounding quotes; no shell expansion is performed. Process environment wins over .env. Other settings resolve CLI > explicit config JSON > process model environment > .env > defaults. Mock ignores model environment and needs no key. Never share a real .env or paste keys into demo commands.

## Prepare and update inputs

config/chapters.json owns stable IDs, objectives, contents, topological sequence, dependencies, queries, corpora and required facts. config/source_versions.json pins reviewed versions. sources/evidence.json owns curated sections. A source reviewer must inspect the original issuer, version/date, exact locator, authority and supported claim before approving it. The software validates shape/checksum/metadata, not whether an approval assertion is truthful.

Scenario files contain exercise ID, synthetic flag, engineering_college setting, jurisdiction, as_of date, canonical roles/data facts, required sources and unresolved policy questions. Real contact directories and personal records do not belong here. Canonical facts cannot be changed by model output. Different versions or facts require a new run; editing a checkpoint to bypass the fingerprint is not supported.

To update a static source, curate the new edition, mark the old one superseded, obtain human source/policy approval, update the source pin and start a new run. Two differing active records for the same policy key/scope are quarantined. Do not let a model choose the applicable legal/institutional rule. Dynamic scenario facts remain separate from static source records, but both are hashed into the run.

## Ingest and retrieve

Run python -m wellness_sop.catalog --manifest sources/evidence.json --out runs/index-v1.json, then pass --catalog runs/index-v1.json to the pipeline. The index validates exact metadata/text checksums and stores term postings. This is ingestion of human-curated sections, not automatic scraping, PDF extraction or OCR. Importers must preserve exact page/section provenance before ingestion.

Supported corpora are legal, public_health, institutional and templates. No local laws are supplied while jurisdiction is unknown. International background guidance cannot establish local law. Fictional authority is accepted only in EXERCISE. Approval, scope, chapter, corpus, source dates, supersession and expected version are checked before hybrid lexical/character ranking. Low/no results abstain. Pin conflicts, active conflicting rules and detected instruction-like text block the chapter. Pattern detection cannot prove resistance to arbitrary malicious source text.

## Generate, audit and resume

README gives all commands. --mode generate writes drafts without a publishable bundle. --mode audit rechecks accepted drafts without model calls. --mode both performs both stages. --resume skips completed accepted work and can audit a generated handoff without regeneration. Each chapter is pending, generated, audited, blocked or failed. Missing dependency drafts block dependents, while independent chapters continue. An audited draft with issues may feed subsequent authoring but cannot pass the final gate.

--revisions accepts 0..2 automatic corrections (default 1); audit reasons accompany each correction. Invalid schema or exhausted provider failure immediately fails that chapter. Failed/blocked chapters are not silently retried on resume. Use --resume --repair C06 to regenerate that chapter plus dependency descendants; unrelated attempts stay intact and global consistency is recomputed. This targets draft defects with unchanged inputs. Changed evidence/scenario/configuration requires a fresh run for full regeneration.

--batch takes a JSON list of scenario paths. Each indexed item receives an isolated directory; invalid input or SOP failure does not prevent later items running. batch-report.json records outcomes. Do not start concurrent coordinators into one batch root. Each child run has an exclusive writer lock.

## Budgets and failures

The engine estimates UTF-8 payload bytes plus 2048 system/protocol units, reserves context_cushion and sets a dynamic max_completion_tokens. Below min_output_tokens it fails with a resizing message instead of silently truncating evidence. This is conservative for common byte-BPE models, not an exact tokenizer guarantee. Verify model context/output limits separately.

Live transport uses a 30-second per-attempt timeout by default, at most three transient attempts and 1/2 second backoffs. Authoring corrections are a separate bound. Non-stop finish reasons, malformed JSON, incomplete output and exhausted retries fail visibly; live output is never replaced with mock. There is no whole-run wall-clock deadline. Real account/model compatibility and model quality remain unverified in this delivery.

## Artifacts and status

checkpoint.json is a content-hashed accepted state, saved through atomic replacement. attempts/Cnn/nnn.json preserve immutable draft/error, budget and revision reasons. report.json is readable state; citations.json and review.json expose provenance and global findings. sop.md can contain partial drafts with warnings. review_bundle.md is created only when every chapter is audited, no hard issues remain and the score threshold is met. It is still review-only; semantic_review stays pending and operational_approval always false.

Exit 0 means ready_for_human_review or generated_unaudited; inspect status. Exit 2 means human_review_required. Exit 1 means partial_failure or input/checkpoint/provider/filesystem error. Batch exit uses the worst result, with failure taking precedence over human review. Missing required sources/policy questions override a high score.

Use --mode audit --out runs/demo --trace C02-S2 to inspect one step. Compare its action to the catalog and primary URL/path and exact locator. WHO citations use publication-overview paragraphs, not unread PDF pages. Exact text/checksum matches are not proof of authority, semantic entailment, currency or local applicability. Check every material claim and role independently before any institution considers adoption.

## Recovery and sharing

Normal interruption preserves the last accepted checkpoint and releases writer.lock. A hard-killed process can leave the lock: verify it is stopped before manually removing that single lock. Do not remove an active lock. Corrupt hashes, changed attempts, stale inputs and different engine versions are rejected. A filesystem failure can leave .tmp files; accepted checkpoint.json is authoritative. Summary artifacts are re-rendered after successful completion; never use a leftover bundle as approval while a run is running.

Run scripts/verify_engineering.py, then scripts/package_submission.py. Inspect artifacts and actual exported chats for personal data/secrets before sharing. Hashes are integrity checks, not signatures. Actual transcript exports/share links and external repository/ZIP/video URLs remain candidate-managed; no external publication or form submission is performed.


## v2.1 integration update

See [integration details](integrations.md) for the user-confirmed CMR Technical Campus / Telangana / India profile, Anthropic adapter, actual HTTP-401 live probe, bound human-review receipts and actual redacted conversation export. The expanded suite has 51 tests; the original 44-test record is historical. Real college approval remains pending by user instruction. Successful live generation still requires valid credentials. Public publishing is authorized but GitHub authentication is required before URLs can be produced.
# Final response-content update

All five pages are verified; see final_submission.md. Exercise-v5 covers a fictional college concern report, acknowledgement, human-led escalation, receiving handoff acceptance, controlled communication, follow-up and privacy. More specific response-role duties appear in cited action text; owner/handoff fields identify accountable exercise coordination/review roles. No clinical or institutional authorization is provided. Review counts now include planned/audited chapters, coverage and an explicit aggregate denominator. Existing fingerprints cannot resume after changing source content/version.

