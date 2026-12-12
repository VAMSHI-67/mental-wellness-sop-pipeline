# Verified assessment pages 2 and 3 — 11 December 2026

Source: the assessment form linked in README. These requirements were read directly from the browser after entering candidate draft details. No personal details are stored in this file. Nothing was submitted. Pages 4 and 5 remain unread because page 3 requires valid external repository, ZIP and video URLs which do not yet exist. Do not fabricate URLs to bypass validation.

## Page 2 — Section 1: Design the SOP and the production pipeline (30 points)

Instruction: Before coding, submit a technical design. RAG is assessed within this section (5 of the 30 design points). Since the prototype was built before this page became accessible, preserve that chronology; do not claim the design preceded coding.

| Form item | Verified requirement |
|---|---|
| 1A | Engineering College Mental Wellness Crisis Response SOP chapter plan: ID, title, objective, key contents, dependencies, sequence |
| 1B | Canonical/static vs dynamic content; boundary, source of truth, versioning, update process, conflict handling |
| 1C | Agents/components, inputs, outputs, tools, handoffs, model choices, deterministic control boundaries |
| 1D.1 | RAG corpora: legal/regulatory, public-health guidance, institutional operational, approved templates; authoritative sources, exclusions, ingestion/versioning, page/section provenance |
| 1D.2 | Retrieval stage/agent mapping, retrieval question, expected output and rationale over model memory/static prompts |
| 1D.3 | Query construction, metadata filters, hybrid retrieval/reranking, top-k, authority/citation validation, conflicting/outdated sources, no results, prompt-injection defense and abstention |
| 1E | Parameter-level rubric totaling 100, scoring anchors, evidence requirements, hard fails, publication logic |
| 1F.1 | Token budgeting, context cushion, dynamic output cap, truncation detection |
| 1F.2 | Checkpoint/resume: state machine, accepted artifacts, hashes, idempotency, stale-checkpoint detection |
| 1F.3 | Targeted vs full regeneration, retry budgets, preservation, re-audit scope |
| 1F.4 | Chapter/audit/SOP/batch continuation; final status semantics |
| 1G | CLI generate/audit/both modes, flags, realistic commands, defaults, precedence, exit codes |
| 1H | At least five consequential architecture decisions, alternatives, tradeoffs and rationale |

## Page 3 — Section 2: Build a working end-to-end prototype (45 points)

Implement architecture, submit entire executable project and complete manual. RAG implementation is 5 of 45 build points.

2.1 test/fault-injection checklist:

- Malformed/truncated JSON response.
- Repeated unresolved placeholder in required field.
- Unsupported claim/missing evidence.
- RAG no adequate evidence/low confidence.
- Conflicting/superseded/out-of-jurisdiction retrieved sources.
- Instruction-like/malicious retrieved text.
- Static source conflict/stale version.
- Provider timeout/retry exhaustion.
- Resume after interruption.
- Audit failure without stopping unrelated work.
- Chapter and SOP continuation.
- Cross-chapter contradiction.
- Publication gate blocks incomplete SOP.

| Form item | Verified requirement |
|---|---|
| 2.2 | Git repository URL (HTTP/HTTPS validation) |
| 2.3 | Direct complete source ZIP URL (HTTP/HTTPS validation) |
| 2.4 | Full Git commit SHA included in ZIP |
| 2.5 | 2–3 minute demonstration video URL (HTTP/HTTPS validation) |
| 2.6 | Fresh clone/unzip commands: create environment, install pinned dependencies, configure .env, tests, full mock, generation-only/audit-only/resume/targeted repair |
| 2.7 | Exact successfully executed clean checkout or extracted-ZIP commands and observed result; no unsupported success claims |
| 2.8 | Implemented/incomplete work disclosure |
| 2.9 | AI tools/models/coding assistants used |

## Current draft and engineering gaps

Candidate fields are populated from connected sources, while availability remains explicitly unconfirmed. Actual AI exports/shared links remain pending. Page 2 and page 3 text answers distinguish implemented capabilities from gaps and disclose AI-generated code/decisions. Only supported page-3 checks were selected (JSON failure, unsupported/missing evidence, provider timeout and incomplete-SOP gate). No claim is made that the other fault cases pass. Submission URLs and commit SHA are blank because they do not exist.

The repository remains a tested prototype, not the completed assessment. Required implementation additions include structured college chapter plan/dependencies, retrieval and source lifecycle controls, substantive scoring anchors, context budgets, resumable checkpoints, targeted repair, continuation/isolation, missing fault scenarios and unified CLI modes. Current mock copies evidence and does not implement indexed/hybrid RAG. Existing documentation and ZIP predate these newly discovered requirements; they must be reconciled before final submission. Jurisdiction remains unspecified even though the Engineering College setting is now verified.

## Implementation update

The gap list above records what was missing at inspection time. The v2 architecture and requirements_matrix.md now map the implemented lifecycle, retrieval, budgets, recovery, repair, continuation, fault tests and local packaging. Remaining external/human verification items remain explicit. Do not use the historical gap paragraph as current build status.
