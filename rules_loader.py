from pathlib import Path
from app.config import settings


def load_gym_rules(rules_path: Path | None = None) -> str:
    path = rules_path or settings.rules_path
    if not path.exists():
        raise FileNotFoundError(f"Rules file not found at: {path}")

    content = path.read_text(encoding="utf-8").strip()
    if not content:
        raise ValueError(f"Rules file is empty at: {path}")

    return (
        "=== PULSEGym OFFICIAL RULES & UPDATES ===\n"
        "IMPORTANT: Any Update overrides older rules on the same topic. "
        "When an Update overrides an older rule, cite BOTH the old rule ID and the Update ID.\n\n"
        f"{content}\n"
        "=== END OF RULES ==="
    )