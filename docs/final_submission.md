# Final submission review packet

## Disclosure refresh — 13 December 2026

Candidate-confirmed availability: **Immediate joining**. The actual redacted native transcript has been refreshed to 538 visible events through 2026-12-13T13:21:14.898Z, including prior implementation/publication and form preparation. See ai_interaction_log/index.md and its actual export metadata. Later maintenance events are outside this declared snapshot. The submission form remains unsubmitted with personal confirmation unchecked.

All five assessment pages have been read. Pages 4–5 add failure-analysis answers and a personal declaration, not a new UI or agent framework. See [verified final-page requirements](assessment_pages_4_5.md) and [proposed answers](failure_analysis.md). Nothing has been submitted.

## Short reviewer path

Python 3.11+; verified with Python 3.13.5 on Windows. Runtime and tests use the standard library; `requirements.txt` is intentionally empty. From an extracted ZIP or repository root:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install --no-index -r requirements.txt
.venv\Scripts\python -m wellness_sop.app --provider mock --mode both --out runs/reviewer-demo
.venv\Scripts\python -m unittest discover -s tests -v
```

Open `runs/reviewer-demo/sop.md`, then `citations.json` and `review.json`. Trace the response handoff with:

```powershell
.venv\Scripts\python -m wellness_sop.app --mode audit --out runs/reviewer-demo --trace C04-S2
```

Exit 0 means deterministic review readiness; 2 means human-review findings; 1 means execution/configuration/incomplete-run failure. Existing run directories require explicit resume; use a fresh output path for a fresh demo. No credentials or network are needed for mock mode. See the full [operator manual](operator_manual.md) and [developer manual](developer_manual.md).

## SOP scope and design decisions to review

The seven chapters cover governance, local authority prerequisites, concern intake, human escalation and receiving handoff, controlled communication and follow-up, privacy, and after-action/version review. The source protocol is a proposed **fictional engineering-college tabletop procedure**, not adopted CMR policy. Synthetic role actions provide substantive response-process content while preserving the user's exclusions: no model triage, emergency sequencing decisions, patient advice or automated outreach.

`scenarios/college.json` contains the scripted event and canonical human-led sequencing boundary. `sources/exercise_protocol.md` exercise-v5 provides exact section/paragraph evidence for proposed procedures. External WHO context retains its original provenance; it is not proof of local legal authority. The optional India/Telangana/CMR profile remains separately blocked where approved local evidence is missing. CMR is not required for the fictional main demo.

The authoring agent composes curated text under strict contracts; Gemini actions are constrained to supplied evidence strings. This deliberately narrows free-form generation and makes audit repeatable. Exact text matching detects unsupported alteration, not semantic entailment or completeness of institutional policy. Global deterministic contradiction checks compare canonical facts, not arbitrary natural language. A trained reviewer must judge substantive correctness.

## Verified evidence

- 64 acceptance/unit tests, including a combined page-4 failure exercise, full response-content trace, offline determinism, malformed responses, unknown IDs, missing evidence despite high score, source conflicts/scope/injection, timeout, resume, repair and publication gates.
- `samples/engineering-verification.json`: actual fresh-copy/venv test and 12-command lifecycle results.
- `samples/engineering/demo`: complete mock SOP, exact citations, checkpoints and review. `policy-gap` demonstrates score 100 with human review required and no publishable bundle.
- `samples/gemini-live`: actual Gemini generation of all seven exercise-v5 chapters; score 100, no deterministic findings, no mock substitution. Requested model `gemini-3.5-flash-lite`; backend build unspecified. `samples/live-verification.json` is the actual verifier result.
- Extracted-release provenance, hashes, tests, mock and audit are checked by `scripts/verify_release.py`; final verification is included alongside release assets.

## Form checklist

| Form | Prepared artifact | Candidate action before submission |
|---|---|---|
| Page 1 identity/contributions/AI | `ai_interaction_log/index.md`, actual redacted native export and Gemini artifacts | Verify personal answers and availability; describe only actual personal contributions |
| Page 2 design, 30 points | `config/chapters.json`, architecture, design decisions, manuals, requirements matrix | Review proposed choices; replace stale form answers with current behavior |
| 2.1 faults | `tests/test_system.py`, `test_final_brief.py`, provider tests | Inspect passing evidence; distinguish fixtures from live observations |
| 2.2 repository | Public GitHub repository | Verify accessible source and full source SHA |
| 2.3 source ZIP / 2.4 SHA | Release `assessment-review.zip`, `COMMIT.txt`, `SHA256SUMS.json` | Use the SHA actually packaged; tag/bootstrap SHA may differ for preliminary snapshots |
| 2.5 demo | 150-second captioned replay of actual verification | Watch; optional personal narration; do not claim it is a live screen recording |
| 2.6/2.7 commands/results | README, manuals, actual verification JSON | Copy current commands and observed results |
| 2.8 limitations | This document and live verification record | Retain scope and semantic limitations honestly |
| 2.9 AI tools | Actual transcript index, model provenance, live Gemini evidence | Disclose Codex-generated implementation and the candidate's actual review |
| Page 4, 25 points | `docs/failure_analysis.md`, four draft form answers | Review and edit; answers are AI-assisted proposals |
| Page 5 confirmation | Personal attestation | Candidate alone checks after understanding; submit manually |

## Remaining human inputs and limitations

The code and assessment packet are a review prototype. Human semantic approval, real legal applicability and current college-policy approval are not implementation gaps that a model can close. They remain explicit if adapting for institutional use. OpenAI live access is unverified; the earlier Anthropic authentication failure remains historical. Retrieval and prompt-injection screening are heuristic; context budgets are conservative byte estimates. No production distributed checkpoint store, clinical evaluation or general prose contradiction detector is claimed.

Actual redacted chat exports are included with a cutoff and recorded model metadata. A public export-file link is an export link, not a fabricated native share-chat link. Later exchanges beyond the cutoff require another real export if included in the final disclosure. Review all public artifacts for personal information and credentials before adding anything further.

## Interview practice

Start: “Codex generated the implementation, tests and proposed design. I supplied the brief and direction and reviewed/changed [state only what happened].” Run the mock, trace C04-S2, show the high-score policy-gap gate, and explain immutable checkpoints and targeted repair.

Practice: Why explicit Python orchestration rather than a framework? What does deterministic mock mode prove, and what does it leave unverified? Why is exact citation matching insufficient for semantic approval? What happens to a plausible draft with weak evidence? Why can a local pass still fail globally? How do missing chapters affect coverage and aggregate score? Which workflow choices have you personally reviewed and why?
