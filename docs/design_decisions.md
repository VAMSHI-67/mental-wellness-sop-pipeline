# Architecture decisions — generated proposals for candidate review

Codex proposed/implemented these choices. The candidate authorized continued building but has not individually endorsed or authored their rationale. Record actual review, edits and acceptance honestly. The first prototype preceded access to pages 2–3; this design revision does not pretend otherwise.

| Decision | Alternative considered | Tradeoff and reason |
|---|---|---|
| Explicit Python state machine | Agent framework orchestration | Few bounded stages favor inspectable control and offline tests; sacrifices framework integrations |
| Dependency-ordered chapter contracts | One full-SOP prompt | Smaller recoverable units, targeted repair and context control; needs global consistency audit |
| Strict hand-written validators/dataclasses | Pydantic/JSON Schema dependency | Zero runtime dependencies and no coercion; more maintenance and no generated schema tooling |
| Human-curated section manifests | Automatic web/PDF ingestion | Exact provenance and explicit approval; manual curation limits coverage and update speed |
| Lexical/character hybrid retrieval | Dense embeddings/vector store | Reproducible offline ranking and transparent features; weaker semantic matching, no claim of dense-RAG quality |
| Filter policy before ranking | Retrieve broadly then trust model | Scope/date/authority declarations are enforced deterministically; may abstain on usable material until reviewed |
| Canonical static pins vs dynamic scenario facts | Mix everything into free-text prompts | Prevents generated policy overrides and stale resumes; changed inputs require full new runs |
| Atomic local checkpoint plus immutable attempts | Database-backed workflow | Simple inspectable artifacts and low setup; no multi-host coordination or perfect power-loss guarantees |
| Repair target plus dependency descendants | Regenerate everything or only one chapter | Preserves unrelated work without overlooking dependencies; conservative descendant regeneration costs more |
| Fail one chapter, continue independent work | Fail-fast entire SOP | More useful diagnostics and batch progress; publication gate must prevent partial release |
| Exact curated action alignment plus human review | Model self-scored entailment/publication | Conservative evidence boundary; valid paraphrases can be blocked and copied text can still be wrong |
| Canonical fact contradiction checks | General prose contradiction model | Reliable declared-role/data checks; hidden prose contradictions still require human review |
| UTF-8 byte context estimate plus cushion | Provider-specific tokenizer | Offline/zero dependencies; estimate is not exact, model limits must be verified |
| Fixed OpenAI HTTPS adapter | SDK or arbitrary base URL | Small dependency-free seam and fewer credential-routing mistakes; manual transport maintenance |
| Review-bundle-only publication | Operational SOP approval/outreach | Keeps human ownership of safety/legal/institutional decisions; no production authorization functionality |

Automatic HTTP retries (1–3) and authoring revisions (0–2) are independent bounded budgets. Invalid schemas fail a chapter; audited authoring defects can request a correction. Missing/conflicting evidence is never repaired through model invention. All choices should be revisited if the remaining assessment pages impose different constraints.
