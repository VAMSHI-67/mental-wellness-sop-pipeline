# Requirements and engineering verification matrix — v2

Verified assessment pages 1–3 are the acceptance criteria; architecture is organized by software responsibilities, not form sections. Pages 4–5 remain unseen. The following implementation is AI-generated and pending candidate review. Actual transcripts and external publishing are not fabricated.

| Verified item | Implementation/artifact | Test/demo or explicit limitation |
|---|---|---|
| 1A chapter ID/title/objective/contents/dependencies/order | config/chapters.json; domain.validate_plan | Seven-chapter DAG validation/cycle test |
| 1B static/dynamic boundary, versions/conflicts | source pins, canonical scenario facts, retrieval policy; architecture.md | Static conflict/stale-checkpoint/canonical conflict tests; updates require human approval/new run |
| 1C roles/I/O/tools/handoffs/models/control | architecture.md component contracts; engine.py/providers.py | Shared strict chapter handoffs and Python gates; live calls unverified |
| 1D.1 four corpora, sources/ingestion/provenance | catalog.py/retrieval.py; sources/evidence.json | Index roundtrip/tamper tests; curated section importer, not PDF/OCR; real local law/college policy remains human input |
| 1D.2 retrieval stage/question/output/rationale | Chapter queries and evidence before generation/audit | Mock uses retrieved records; stage design in architecture.md |
| 1D.3 queries/filters/hybrid/reranking/top-k/authority/conflicts/injection/abstention | retrieval.py | TF-IDF + trigrams + overlap, approval/scope/date/version policy; lexical hybrid, not dense semantics; approval assertions need human verification |
| 1E parameter rubric/weights/anchors/evidence/gates/publication | reviewer.PARAMETERS; architecture.md | Weights sum 100; high-score hard-gate, role conflict and publication revocation tests; human semantics pending |
| 1F.1 context/cushion/output cap/truncation | budget.py; OpenAIProvider | Dynamic-cap/exhaustion/truncation tests; estimator is not exact tokenizer |
| 1F.2 checkpoint/resume/state/hash/idempotency/staleness | checkpoints.py/engine.py | Interrupted audit resume, byte-identical accepted resume, corrupt artifact and stale fingerprint tests |
| 1F.3 targeted/full regeneration/budgets/preservation/re-audit | engine.descendants; --repair/--revisions | Target closure/preservation/exhaustion tests; changed evidence requires full fresh run |
| 1F.4 chapter/audit/SOP/batch continuation/status | engine.py/app.py | Independent chapter and batch continuation tests, explicit terminal states |
| 1G generate/audit/both CLI/flags/defaults/precedence/exits | app.py; README/manual | Clean lifecycle commands and config contracts; .env never shell-executed |
| 1H five+ decisions/alternatives/tradeoffs/rationale | design_decisions.md | Fifteen consequential proposed decisions; candidate endorsement remains unclaimed |
| 2.2 repository URL | Local Git project | External repository publishing remains user-owned |
| 2.3 source ZIP URL | scripts/package_submission.py; dist/assessment-review.zip | Local reproducible ZIP; external secure URL still user-owned |
| 2.4 full commit SHA in ZIP | COMMIT.txt, actual local commit | verify_release.py compares SHA and all manifest entries |
| 2.5 2–3 minute demo video URL | scripts/make_demo.py; dist/assessment-demo.mp4 | 150-second captioned replay of real verification, not fabricated live capture; external URL remains user-owned |
| 2.6 setup/pins/.env/tests/full/generation/audit/resume/repair | README/operator manual; requirements*.txt | Fresh-venv offline install and lifecycle verifier; optional packaging/demo dependencies separately pinned |
| 2.7 exact successfully run clean commands | samples/engineering-verification.json; dist/release-verification.json | Observed commands/exits, not claimed before running |
| 2.8 incomplete work disclosure | verification.md/submission.md | Live service, real jurisdiction/policy, semantic review, external links and pages 4–5 explicitly outstanding |
| 2.9 AI disclosure | ai_interaction_log/index.md | Real exported transcripts/share links still required; index is not a transcript |

## Fault-injection acceptance coverage (2.1)

All named tests below are in tests/test_system.py, alongside the legacy provider tests.

| Fault | Behavior test |
|---|---|
| Malformed/truncated JSON | malformed_output_and_timeout; provider_output_cap_and_truncation; legacy malformed envelope cases |
| Repeated unresolved required placeholder | repeated_placeholder_is_bounded_and_unpublishable |
| Unsupported claim/missing evidence | unsupported_claim_and_unknown_citation_gate; missing_source_overrides_high_score |
| No adequate/low-score retrieval | no_adequate_evidence_abstains |
| Conflicting/superseded/out-of-jurisdiction sources | conflict_supersession_jurisdiction_and_injection; legal_international_does_not_establish_local_law |
| Retrieved instruction-like/malicious text | conflict_supersession_jurisdiction_and_injection (quarantine/no usable hit) |
| Static source conflict/stale version | stale_static_version_blocks; stale_checkpoint_and_corrupt_attempt_rejected |
| Provider timeout/retry exhaustion | malformed_output_and_timeout; legacy timeout_is_bounded_and_actionable |
| Resume interrupted run | resume_after_interruption_preserves_generated_handoff |
| Audit failure without unrelated stoppage | audit_failure_does_not_stop_unrelated_work |
| Chapter/SOP continuation | malformed_output_and_timeout; batch_continues_after_invalid_scenario_and_reports_exits |
| Cross-chapter contradiction | cross_chapter_contradiction_and_publication_revocation (canonical facts; arbitrary prose remains human review) |
| Incomplete SOP publication gate | generate_then_audit_without_model_calls; malformed_output_and_timeout; missing_source_overrides_high_score |

These tests demonstrate bounded fixture behavior, not general clinical/legal correctness or adversarial model safety. Final result counts are recorded by the real verification commands.


## v2.1 integration update

See [integration details](integrations.md) for the user-confirmed CMR Technical Campus / Telangana / India profile, Anthropic adapter, actual HTTP-401 live probe, bound human-review receipts and actual redacted conversation export. The expanded suite has 51 tests; the original 44-test record is historical. Real college approval remains pending by user instruction. Successful live generation still requires valid credentials. Public publishing is authorized but GitHub authentication is required before URLs can be produced.


## Gemini integration (v2.2)

Gemini generateContent is supported with header-only API-key authentication, JSON-schema output, strict Python validation, bounded retries and truncation/block detection. The suite now has 59 tests including a full simulated Gemini workflow. No actual Gemini credential/generation is verified yet. See docs/gemini.md (or gemini.md from this directory) for setup and free-tier limitations. Google model/price access is account-dependent; no automatic model or billing-tier upgrade occurs.
# Final-page requirements update

All five pages are verified. Current status is in final_submission.md; earlier missing-page/live/export notes below are historical.

| Verified item | Implementation / artifact | Test or demo |
|---|---|---|
| 3A continuation, blockers, preservation | engine.py, checkpoints.py, failure_analysis.md 3A | test_final_brief combined failure test |
| 3B investigation order | failure_analysis.md 3B; immutable attempts and source hashes | Inspect report.json and attempts |
| 3C scores, critical gates, aggregate | reviewer.py; planned/audited counts, coverage and denominator | test_final_brief; review.json |
| 3D metrics over 100 runs | failure_analysis.md 3D; proposed analysis of report dimensions | Proposal only; no fabricated 100-run experiment |
| Page 5 personal attestation | Candidate-owned confirmation | Deliberately unchecked; nothing submitted |
| Response SOP alignment | exercise_protocol.md v5, chapters.json, college.json | test_final_brief response trace; C04-S2 |

Chapter structure and exercise procedures are AI-proposed design choices within the brief, not mandated chapters or adopted college policy.

