# Gemini setup and free-tier limits

Gemini is supported by the same pipeline, schemas, review rules and mock fixtures. The official pricing page currently lists free input/output for selected models including gemini-3.5-flash-lite. Availability and rate limits depend on the model, account and project; an API key itself does not guarantee unlimited free usage. Keep your project on the free tier if avoiding charges. The code does not enable billing, upgrade tiers, select paid models automatically or substitute mock output after a live failure.

Create a key in [Google AI Studio](https://aistudio.google.com/apikey), then put these values in a local ignored .env (never in chat or Git):

```dotenv
GEMINI_API_KEY=your_actual_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

The .env.example contains placeholders only. The model is an example from the inspected free-tier table, not an account-access guarantee. The credential must be valid for the Gemini API. Only GEMINI_API_KEY is read by this adapter to avoid ambiguity with keys for unrelated Google services.

From project root:

```powershell
python scripts/verify_live.py --provider gemini --out runs/gemini-live
python -m wellness_sop.app --provider gemini --out runs/gemini-demo
```

The verifier checks the official model list before running all seven synthetic chapters and writes the observed result to samples/live-verification.json. Use a new output directory per new run. Configure an accessible free-tier model explicitly; model discovery is not proof of its billing tier.

The adapter uses the official generateContent REST endpoint, x-goog-api-key header (not a key in the URL), JSON MIME/schema, per-call output cap, explicit timeout and bounded transient retries. Python independently validates every chapter. Empty/blocked candidates, safety/truncation finish reasons, malformed JSON, authentication failures and exhausted quotas remain visible. A 429 does not trigger a billing upgrade or another provider.

Google's pricing documentation states free-tier content may be used to improve products. This project's live requests contain inspected synthetic scenarios and public/fictional source material only, never student/patient records. Exact tokenizer accounting and billing-tier status are not certified; generation/account compatibility for the recorded model is now live-verified.

Official references checked 11 December 2026: [pricing](https://ai.google.dev/gemini-api/docs/pricing), [API keys](https://ai.google.dev/gemini-api/docs/api-key), [generateContent](https://ai.google.dev/api/generate-content), [structured output](https://ai.google.dev/gemini-api/docs/structured-output). Adapter simulations remain in the offline suite; a real seven-chapter run is now verified in live_gemini_verification.md.


## Verified live Gemini update

A real gemini-3.5-flash-lite run now generated and passed deterministic review for all seven synthetic chapters (100/100, no findings, no mock fallback). See [actual live verification](live_gemini_verification.md). Earlier notes saying live Gemini was unverified describe the prior state and are superseded by this record. Human semantic/institutional approval is still pending.
