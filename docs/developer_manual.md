# Developer manual — v2

## Boundaries and package map

See architecture.md for the design, contracts and rubric. domain.py validates immutable settings, chapter plans, scenarios and strict model outputs. retrieval.py handles section validation, metadata policy, cached lexical/character features and ranking. catalog.py builds/verifies serialized section indexes. budget.py handles context estimates. checkpoints.py owns hashes/atomic writes/locks. engine.py owns state transitions and continuation. reviewer.py owns explicit audits and publication gates. app.py owns configuration and CLI exits. providers.py is the shared untrusted provider seam. Earlier pipeline/cli/audit modules remain a tested legacy compatibility API, excluded from the main lifecycle path.

No framework or runtime dependencies are needed for this small bounded workflow. Inputs are JSON and dataclasses; unknown fields and coercion are rejected at core contracts. The providers implement generate(stage,payload); the new stage is chapter, with chapter_id, objective, steps and facts. Steps require unique ID, planned content item, owner, action, handoff, record and evidence-ID list. Every structured response is validated before accepting a generated checkpoint.

## Evidence model

Each record requires immutable chunk/source identity, title/issuer, date/version, URL, exact locator, corpus, scope, chapter tags, supported text, approval/synthetic/supersession flags, optional validity date, logical policy key and text checksum. Primary records require HTTPS provenance. Catalog checksums do not certify source truth. All corpus paths are supported; real legal records remain absent until jurisdiction is specified. Source authority is a human-curated approval boundary, not an automatic legal classifier.

Metadata policy runs before ranking. Per-run SearchIndex caches word counts/trigrams. Serialized indexes also carry postings and a full-content checksum and are validated on load. Ranking is saturated TF-IDF 0.55 + query trigram coverage 0.25 + term overlap 0.20, followed by stable ID ties and top-k. It is not embeddings or calibrated confidence. No result or policy/injection conflict abstains. Untrusted text never determines workflow actions; there are no model-accessible external tools. Pattern detection has known blind spots and false positives.

## State and idempotency

The run fingerprint covers engine version, full scenario, full source records, chapter plan, source pins and all resolved settings, including model identity. checkpoint.json is a digest/data envelope written with fsync and atomic replace. Attempt files are append-only indexed envelopes; checkpoint references include their content hashes. Readback rejects changed attempts and paths escaping the attempt directory. Hashes prevent accidental corruption, not adversarial resigning; engine version must be bumped when behavior changes.

The single-writer lock is exclusive creation, removed on normal exit/interruption. Hard-kill recovery is intentionally manual after checking the old process stopped. Directory fsync/power-loss guarantees are OS/filesystem dependent. No database transaction spans report files; checkpoint is authoritative and render can be rerun after a filesystem failure.

The coordinator commits generated handoffs before auditing. Recovery from an interrupt in audit consumes that handoff without calling the provider again. Audited chapters are skipped on ordinary resume. Blocked/failed states require explicit repair. Repair selects dependency descendants, invalidates their current draft/audit, preserves prior attempts and records the repair event. Unaffected chapters retain accepted bytes. New sources/configuration require a fresh run, preventing unsafe partial reuse across different evidence. All current chapter results feed a global consistency/publication audit. Audit-only invokes no model. Batch items continue after failed siblings, but concurrent batch coordinators sharing a root are unsupported.

## Review semantics

Weights total 100; reviewer.PARAMETERS is the executable rubric. Each parameter has binary met/not_met anchors and a recorded reason. These are measurable proxies, not substantive clinical/legal judgments. Evidence actions and references must match available curated text exactly; correct paraphrases may be flagged, and copied text can still be inapplicable. Required facts, canonical owner and handoff roles, placeholder patterns, exact chapter content mapping and objective alignment are checked. Natural-language contradictions beyond canonical facts remain human work.

Any unresolved hard issue blocks a review bundle, regardless of score. Missing/failed/unaudited chapters yield partial failure; all-audited hard issues yield human_review_required; clean/threshold-passing audits yield ready_for_human_review. Both pending semantic review and operational_approval=false are permanent boundaries. No operational publishing API exists.

## Provider and context controls

The HTTP adapter uses the official OpenAI Chat Completions endpoint, bearer auth, JSON response mode, max_completion_tokens and finish_reason checks. JSON mode is not schema enforcement, so domain validation is mandatory. Timeout/retry logic is bounded and sanitized; no response body or key is logged on errors. The byte-based prompt estimate reserves system/protocol capacity and cushion, then computes the output cap; it is not exact tokenization and model limits must be confirmed. Retry-After/jitter and a global wall-clock deadline are not implemented. A live provider has not been exercised with real credentials.

.env parsing supports two explicit keys, comments and surrounding quotes only; no interpolation, execution or implicit shell sourcing. Process environment wins. Settings precedence is tested at the parser/contract boundary and documented in README. Mock ignores model environment, uses no network, and copies evidence deterministically to exercise machinery rather than prove generative intelligence.

## Testing and extension

Run python -m unittest discover -s tests -v. tests/test_system.py covers recovery, stale checkpoint/source versions, targeted preservation, isolated chapter/audit/SOP failures, source conflicts/scope/supersession, malicious text, placeholders, weak evidence, contradictions, output caps/truncation and publication revocation. Earlier tests retain transport/malformed-structure/citation behavior. scripts/verify_engineering.py exercises real commands in a clean venv; scripts/verify_release.py checks the extracted ZIP/manifest/commit identity. Optional demo rendering has separate pinned presentation dependencies.

To add a provider, implement the chapter contract and raise sanitized ProviderError; never implement gates in a provider. To change a plan or policy, update its version, fixtures and meaningful behavior tests. To add legal/policy sources, curate actual primary provisions with approval, dates and scope; never promote fixture rules to law. To add dense retrieval, preserve filtering/provenance/abstention contracts and evaluate it against a labeled corpus before changing thresholds. No benchmark proves general semantic retrieval quality here.


## v2.1 integration update

See [integration details](integrations.md) for the user-confirmed CMR Technical Campus / Telangana / India profile, Anthropic adapter, actual HTTP-401 live probe, bound human-review receipts and actual redacted conversation export. The expanded suite has 51 tests; the original 44-test record is historical. Real college approval remains pending by user instruction. Successful live generation still requires valid credentials. Public publishing is authorized but GitHub authentication is required before URLs can be produced.
# Final brief update

See final_submission.md and failure_analysis.md for all-five-page reconciliation. Curated fictional procedure changes are rebuilt with `python -m scripts.update_exercise_content`, after human review; this updates exercise sources/checksums/version pin and requires fresh run directories. It never changes primary law or real college policy. Canonical human-led emergency sequencing facts are shared across chapters. The combined page-4 fixture and substantive handoff trace are in tests/test_final_brief.py. Full suite: 64 tests. Default procedure authoring remains constrained evidence composition, not free-form clinical synthesis.

