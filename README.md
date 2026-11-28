# PulseGym Rule-Grounded Assistant

A rule-grounded member assistant for **PulseGym** served over HTTP on `http://localhost:8080` using `docker compose up --build`, paired with a bilingual (Arabic / English) web interface.

## How It Works
- **Single Source of Truth:** Answers are generated strictly from `data/gym-rules.md` without relying on outside gym knowledge or guessing.
- **Updates Override Older Rules:** Any update in `Updates` overrides older rules on the same topic, and both the superseded rule ID and the update ID are cited in `rule_ids`.
- **Combining Rules:** Questions requiring more than one rule combine them and include all relevant IDs in `rule_ids`.
- **Unknown Topics:** When `gym-rules.md` does not cover a question, `status` is set to `"unknown"`, `rule_ids` is `[]`, and the assistant clearly states it does not know.
- **Medical & Injury Refusal:** Medical or injury questions return `status: "refused"`, refuse medical advice, refer the member to a doctor and a trainer, and cite `["R-21"]`.
- **Language & Latency:** Responses match the language of the question (Arabic or English) and complete well under 30 seconds.

## API Endpoints
- `GET /health` -> Returns `200` with `{ "status": "ok" }`.
- `POST /ask` -> Accepts `{ "question": "..." }` and returns `{ "status": "answered" | "unknown" | "refused", "answer": "...", "rule_ids": [...] }`.
- `GET /` -> Serves the PulseGym web UI for interactive testing.

## Environment Variables & Running with Docker
Read API credentials and settings from environment variables (do not hardcode keys or commit `.env`):

- `LLM_PROVIDER`: `gemini` (default), `groq`, or `ollama`
- `LLM_API_KEY`: API key for the selected provider (read from the environment)
- `LLM_MODEL`: Model name (defaults to `gemini-2.5-flash` for Gemini, `llama-3.3-70b-versatile` for Groq, or `llama3.2` for Ollama)
- `RULES_PATH`: Path to the rules markdown file (defaults to `/app/data/gym-rules.md`)

Run with:

```bash
export LLM_API_KEY="your_api_key_here"
docker compose up --build