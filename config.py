import os
from pathlib import Path


def resolve_rules_path() -> Path:
    env_path = os.getenv("RULES_PATH", "").strip()
    if env_path:
        p = Path(env_path)
        if p.exists():
            return p

    base_dir = Path(__file__).resolve().parent
    candidates = [
        Path("/app/gym-rules.md"),
        base_dir / "gym-rules.md",
        Path("gym-rules.md"),
        Path("/app/data/gym-rules.md"),
        Path("data/gym-rules.md"),
        base_dir / "data" / "gym-rules.md",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return base_dir / "gym-rules.md"


class Settings:
    def __init__(self) -> None:
        self.llm_provider: str = os.getenv("LLM_PROVIDER", "gemini").strip().lower()
        self.llm_api_key: str = os.getenv("LLM_API_KEY", "").strip()
        self.llm_model: str = os.getenv("LLM_MODEL", "").strip() or self._default_model()
        self.ollama_base_url: str = (
            os.getenv("OLLAMA_BASE_URL", "http://host.docker.internal:11434").strip().rstrip("/")
        )
        self.rules_path: Path = resolve_rules_path()
        self.request_timeout: float = float(os.getenv("LLM_TIMEOUT_SECONDS", "25.0"))

    def _default_model(self) -> str:
        if self.llm_provider == "groq":
            return "llama-3.3-70b-versatile"
        if self.llm_provider == "ollama":
            return "llama3.2"
        return "gemini-2.5-flash"


settings = Settings()
