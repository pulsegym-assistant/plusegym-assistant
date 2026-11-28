import json
import os
import re
from typing import Any, Literal

from google import genai
from google.genai import types

from app.config import settings
from app.schemas import AskResponse


def _extract_json_object(raw_text: str) -> dict[str, Any]:
    text = (raw_text or "").strip()
    if not text:
        raise ValueError("Empty response from LLM.")

    fenced = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text, re.IGNORECASE)
    if fenced:
        text = fenced.group(1).strip()

    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        parsed = json.loads(text[start : end + 1])
        if isinstance(parsed, dict):
            return parsed

    raise ValueError(f"Could not parse JSON object from LLM output: {raw_text[:300]}")


def _normalize_rule_ids(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    result: list[str] = []
    seen: set[str] = set()
    for item in value:
        if item is None:
            continue
        cleaned = str(item).strip()
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            result.append(cleaned)
    return result


class GymAssistantService:
    def __init__(self, rules_text: str) -> None:
        self.rules_text = rules_text
        self._resolved_model: str | None = None

    def _build_system_prompt(self) -> str:
        return f"""You are the official rule-grounded member assistant for PulseGym.
Answer strictly and exclusively using the PulseGym rules document below. Do NOT use outside gym knowledge or guess.

Follow these exact rules:
1. Match the user's language (Arabic or English).
2. If an Update in `Updates` applies to the same topic as an older rule, the Update overrides the older rule, and you MUST include BOTH the superseded rule ID and the update ID in `rule_ids`.
3. If answering requires multiple rules, combine them accurately and include all relevant IDs in `rule_ids`.
4. If the question is about medical advice, symptoms, illness, injury, pain, or medication, set `status` to `"refused"`, refuse to give medical advice, refer the member to a doctor and a trainer, and set `rule_ids` to `["R-21"]`.
5. If the question is not covered by the rules (and is not medical/injury), set `status` to `"unknown"`, set `rule_ids` to `[]`, and clearly state that you do not know based on the rules.
6. When covered by the rules, set `status` to `"answered"` and list all supporting rule/update IDs in `rule_ids`.

Respond ONLY with a valid JSON object matching this exact structure:
{{
  "status": "answered" | "unknown" | "refused",
  "answer": "string",
  "rule_ids": ["string"]
}}

=== PULSEGym RULES START ===
{self.rules_text}
=== PULSEGym RULES END ==="""

    def _discover_available_models(self, client: genai.Client) -> list[str]:
        candidates: list[str] = []
        configured = (
            getattr(settings, "llm_model", None)
            or os.getenv("LLM_MODEL")
            or ""
        ).strip()
        if configured:
            candidates.append(configured.removeprefix("models/"))

        try:
            listed_names: list[str] = []
            for m in client.models.list():
                name = (getattr(m, "name", None) or "").strip()
                if not name:
                    continue
                short = name.removeprefix("models/")
                supported = getattr(m, "supported_actions", None) or getattr(
                    m, "supported_generation_methods", None
                )
                if supported is not None:
                    supported_str = " ".join(str(x).lower() for x in supported)
                    if "generate" not in supported_str and "content" not in supported_str:
                        continue
                if "gemini" in short.lower() and "embedding" not in short.lower():
                    listed_names.append(short)

            listed_names.sort(
                key=lambda n: (
                    0 if "flash" in n.lower() else 1,
                    0 if "3.5" in n.lower() or "3" in n.lower() or "2.5" in n.lower() else 1,
                    n,
                )
            )
            for n in listed_names:
                if n not in candidates:
                    candidates.append(n)
        except Exception:
            pass

        for fallback in ("gemini-3.5-flash-lite", "gemini-2.5-flash-lite", "gemini-2.5-flash"):
            if fallback not in candidates:
                candidates.append(fallback)

        return candidates

    def _call_gemini(self, question: str) -> str:
        api_key = (
            getattr(settings, "llm_api_key", None)
            or os.getenv("LLM_API_KEY")
            or os.getenv("GEMINI_API_KEY")
            or ""
        ).strip()
        if not api_key:
            raise RuntimeError("Missing LLM_API_KEY in environment.")

        client = genai.Client(api_key=api_key)
        system_prompt = self._build_system_prompt()

        order: list[str] = []
        if self._resolved_model:
            order.append(self._resolved_model)
        for m in self._discover_available_models(client):
            if m not in order:
                order.append(m)

        errors: list[str] = []
        for model_name in order:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=question,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        temperature=0.0,
                        response_mime_type="application/json",
                    ),
                )
                if response and getattr(response, "text", None):
                    self._resolved_model = model_name
                    return response.text
                errors.append(f"{model_name}: empty response")
            except Exception as exc:
                errors.append(f"{model_name}: {exc}")

        raise RuntimeError(f"Failed to get answer from Gemini: {' | '.join(errors)}")

    def ask(self, question: str) -> AskResponse:
        raw = self._call_gemini(question)
        data = _extract_json_object(raw)

        status_raw = str(data.get("status", "unknown")).strip().lower()
        if status_raw not in ("answered", "unknown", "refused"):
            status_raw = "unknown"
        status: Literal["answered", "unknown", "refused"] = status_raw  # type: ignore[assignment]

        answer = str(data.get("answer", "")).strip()
        if not answer:
            answer = (
                "لا تتوفر لدي معلومات كافية في قواعد النادي للإجابة عن هذا السؤال."
                if re.search(r"[\u0600-\u06FF]", question)
                else "I do not have enough information in the gym rules to answer this question."
            )

        rule_ids = _normalize_rule_ids(data.get("rule_ids"))
        if status == "refused":
            rule_ids = ["R-21"]
        elif status == "unknown":
            rule_ids = []

        return AskResponse(
            status=status,
            answer=answer,
            rule_ids=rule_ids,
        )