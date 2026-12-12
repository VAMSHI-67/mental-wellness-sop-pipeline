# Verification record — 11 December 2026

## Automated checks

44 tests exercise both the v2 engine and retained compatibility API. The exact fresh-copy/fresh-venv commands, stdout/stderr, expected exits and actual exits are in samples/engineering-verification.json. Python 3.13.5 on Windows is verified; other supported Python 3.11+ versions/operating systems were not exercised.

The verifier installs empty runtime requirements with --no-index, runs the full test suite, both-mode demo, audit-only trace, idempotent resume, generate-only, audit-only, targeted repair, policy-gap and batch examples, and index ingestion/use. The normal cases exit 0; missing-policy and mixed review-required batch exit 2. Tests inject interruption, timeout, malformed output, repeated placeholder, unsupported/unknown citations, conflicting/stale/out-of-scope/malicious evidence, missing retrieval, audit failure, chapter/SOP isolation, canonical contradictions and publication blocking. Targeted repair preserves unrelated accepted attempt bytes. Socket-blocked repeatability tests compare substantive artifact bytes.

## Extracted release

scripts/verify_release.py verifies ZIP CRCs, every SHA-256 manifest entry and COMMIT.txt against the real local Git commit, then extracts to a new directory/venv and runs offline requirements installation, all tests, the demo and audit. Observed release results are saved under dist/release-verification.json after execution. Package reproducibility is tested by two builds from identical committed files. Neither script publishes externally.

## Live provider and context

Real credentials/model are unavailable; no actual service call is claimed. Request envelope, output cap, finish-reason/truncation handling, permanent/transient HTTP errors and timeout exhaustion are simulated. Official OpenAI Chat Completions documentation was inspected for max_completion_tokens and structured JSON transport. Exact provider tokenization/model context limits, real account compatibility, cost, quality and latency remain unverified.

## Evidence and human checks

Two official WHO publication-overview pages were read for narrow background claims with publication dates and precise paragraph/sentence locators. Full PDFs were not used. Fictional exercise protocol records are clearly labelled and accepted only in EXERCISE. Legal corpus ingestion/policy controls exist, but jurisdiction-specific law and approved real college policy remain absent until human scope/authority review. Retrieval thresholds are demonstration settings without a labeled semantic benchmark. Source approval and synthetic declarations are assertions, not certifications.

Scores are observable contract proxies. Exact text alignment cannot prove source support/currentness/applicability; human semantic review remains mandatory. Canonical fact contradictions are tested; arbitrary prose contradictions and novel prompt injection are not solved. No operational approval or external outreach exists.

## Media and exposure

The optional video is a 150-second captioned replay generated from actual saved verification results, explicitly labelled as such; it is not a live screen recording or candidate narration. ffmpeg/Pillow are presentation dependencies, separate from the runtime.

The release packager excludes ignored environment/cache/Git files and scans common credential patterns. The workspace is additionally checked for email/account paths in distributed samples/docs. Such checks are limited, not a proof of absence. Actual chat exports and share links are not present and cannot yet be inspected. Pages 4–5 and external submission URLs remain pending. The README/manual/matrix supersede earlier historical sample results and inspection-time gap notes.


## v2.1 integration update

See [integration details](integrations.md) for the user-confirmed CMR Technical Campus / Telangana / India profile, Anthropic adapter, actual HTTP-401 live probe, bound human-review receipts and actual redacted conversation export. The expanded suite has 51 tests; the original 44-test record is historical. Real college approval remains pending by user instruction. Successful live generation still requires valid credentials. Public publishing is authorized but GitHub authentication is required before URLs can be produced.


## Gemini integration (v2.2)

Gemini generateContent is supported with header-only API-key authentication, JSON-schema output, strict Python validation, bounded retries and truncation/block detection. The suite now has 59 tests including a full simulated Gemini workflow. No actual Gemini credential/generation is verified yet. See docs/gemini.md (or gemini.md from this directory) for setup and free-tier limitations. Google model/price access is account-dependent; no automatic model or billing-tier upgrade occurs.


## Verified live Gemini update

A real gemini-3.5-flash-lite run now generated and passed deterministic review for all seven synthetic chapters (100/100, no findings, no mock fallback). See [actual live verification](live_gemini_verification.md). Earlier notes saying live Gemini was unverified describe the prior state and are superseded by this record. Human semantic/institutional approval is still pending.
# Current final verification

All five pages read. Current suite: 64 tests; all 12 clean-copy lifecycle commands passed. Live Gemini generated all seven exercise-v5 chapters with deterministic score 100 and no findings. See final_submission.md and the current samples/engineering-verification.json and samples/live-verification.json. Earlier counts/limitations below are historical.

