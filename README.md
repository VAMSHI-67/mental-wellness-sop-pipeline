> All five pages have been read. See the [final submission packet](docs/final_submission.md) and [page-4 answers](docs/failure_analysis.md). The fictional SOP now covers intake, accountable human escalation, receiving handoff, communication, privacy and follow-up.

# Mental Wellness Crisis Response SOP Pipeline

A Python authoring and review system for **synthetic Engineering College SOP exercises**. It retrieves provenance-preserving evidence, writes chapter artifacts, audits explicit contracts and produces a human-review bundle. It never assesses a person, gives patient advice, sends outreach or approves operational use.

## Reviewer path

Python 3.11+, tested on 3.13.5. No runtime/test packages, credentials or network required in mock mode. Run from project root:

```powershell
python -m wellness_sop.app --provider mock --mode both --out runs/demo
python -m unittest discover -s tests -v
python -m wellness_sop.app --mode audit --out runs/demo --trace C02-S2
```

Open runs/demo/sop.md, citations.json and review.json. Exit 0 means ready for human review, never operational approval. Representative artifacts and observed results are in samples/engineering/ and samples/engineering-verification.json. Main code uses app.py/engine.py; earlier cli.py/pipeline.py/audit.py are a retained compatibility API, not the main reviewer path.

## Clean environment

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install --no-index -r requirements.txt
Copy-Item .env.example .env
.venv\Scripts\python -m unittest discover -s tests -v
.venv\Scripts\python -m wellness_sop.app --provider mock --mode both --out runs/demo
```

requirements.txt is intentionally empty: all runtime/tests are standard library. Optional pip install . provides the console entrypoint using a pinned setuptools build dependency and may need network. Direct module execution is the verified offline path. .env values are placeholders; never commit real credentials.

## Lifecycle

```powershell
python -m wellness_sop.app --mode generate --out runs/staged
python -m wellness_sop.app --mode audit --out runs/staged
python -m wellness_sop.app --resume --out runs/staged
python -m wellness_sop.app --resume --repair C06 --out runs/staged
python -m wellness_sop.app --scenario scenarios/college_policy_gap.json --out runs/policy-gap
python -m wellness_sop.app --batch scenarios/batch.json --out runs/batch
python -m wellness_sop.catalog --manifest sources/evidence.json --out runs/index-v1.json
```

The policy-gap and batch examples exit 2 by design. --repair C06 regenerates C06 and dependent C07 while preserving other attempts. --mode audit never calls a model. --resume preserves accepted work; failed/blocked chapters require explicit repair. --catalog runs/index-v1.json accepts the checksummed ingested index. Changed inputs/model/configuration/source versions invalidate resume and require a fresh run.

Exit 0: ready_for_human_review or generated_unaudited (inspect status). Exit 2: human_review_required. Exit 1: partial failure or invalid input/checkpoint/provider/filesystem error. Every planned chapter must be audited with no hard issues before review_bundle.md is created. It remains a human-review document. Existing runs require --resume; choose a new --out for a fresh run.

CLI settings override explicit JSON config, then process model environment, .env and defaults. Credentials never enter config/checkpoints. --help lists retrieval, context, timeout and revision controls. Limits are bounded independently; no whole-run deadline is claimed.

## Evidence and boundaries

Seven dependency-ordered chapter contracts live in config/chapters.json. Retrieval applies approval/corpus/chapter/jurisdiction/date/supersession/version filters, then TF-IDF, character-trigram and query-overlap ranking. Active conflicts, suspicious instruction-like text and inadequate results abstain. This is lightweight lexical/character hybrid search, not dense semantic retrieval.

sources/evidence.json contains clearly fictional exercise rules plus two WHO primary publication-overview records with exact paragraph locators. Legal-corpus ingestion/filtering is implemented, but real jurisdiction-specific laws and approved college policies are not invented. The user confirmed CMR Technical Campus, Telangana, India; its separate profile remains blocked pending verified legal/current institutional policy evidence. Human review must establish authority, currency, semantic support and local applicability; text matches and source approval flags cannot prove them.

The ten-parameter 100-point rubric reports reasons and measurable anchors. Hard issues override scores. Canonical role/data facts are checked across chapters; arbitrary contradictions hidden in prose still need human review. Prompt-injection pattern detection and synthetic flags are limited safeguards, not safety certification.

## Live provider and delivery

Gemini is verified live using `gemini-3.5-flash-lite`: all seven synthetic chapters passed generation and deterministic review on the first attempt, with score 100 and no mock fallback. [Actual live results](docs/live_gemini_verification.md) and artifacts are in `samples/gemini-live/`. Set GEMINI_API_KEY and GEMINI_MODEL in local .env; never commit the key. To start another live run, use `python scripts/verify_live.py --provider gemini --out runs/new-live-run`. [Gemini setup](docs/gemini.md) explains free-tier limits. The older 2.5 Flash-Lite example passed model discovery but was rejected for generation by this account; examples now use the verified replacement. No automatic model switch or billing upgrade occurs.

OpenAI and Anthropic adapters remain available; OpenAI live access is unverified and the earlier Anthropic probe returned HTTP 401. Context estimates include the provider response schema, a cushion and dynamic output cap. Truncation and exhausted retries fail visibly. A successful generation is reported separately from a successful deterministic review. Human semantic and institutional approval remain pending.

```powershell
python scripts/verify_engineering.py
python scripts/package_submission.py
```

The verifier exercises a fresh copy/venv and all lifecycle commands. Packaging produces a local ZIP with commit identity and SHA-256 manifest; nothing is published. Optional scripts/make_demo.py produces a captioned 150-second replay of actual verification results (Pillow/ffmpeg are optional presentation tools).

Read [architecture](docs/architecture.md), [operator manual](docs/operator_manual.md), [developer manual](docs/developer_manual.md), [decisions](docs/design_decisions.md), [requirements matrix](docs/requirements_matrix.md), [verification](docs/verification.md), and [submission/interview](docs/submission.md).

Codex-generated code/decisions are disclosed in ai_interaction_log/index.md, not attributed to the candidate. Actual privacy-redacted native conversation exports are indexed under ai_interaction_log. Shared/export URLs, external submission URLs and unseen form pages 4–5 remain handoff work. Draft form answers predate this implementation and need candidate review and updating.


Current verification: 62 automated tests, including real-failure regressions for unavailable generation models, schema overhead and review-required exit status. See [integration details](docs/integrations.md) for scoped evidence and human-review receipts.
