import os
from pathlib import Path
from config import settings


def _resolve_default_rules_path() -> Path:
    env_path = os.getenv("RULES_PATH", "").strip()
    if env_path:
        p = Path(env_path)
        if p.exists():
            return p

    cfg_path = getattr(settings, "rules_path", None)
    if cfg_path:
        cp = Path(cfg_path)
        if cp.exists():
            return cp

    base_dir = Path(__file__).resolve().parent
    candidates = [
        Path("/app/gym-rules.md"),
        base_dir / "gym-rules.md",
        Path("gym-rules.md"),
        Path("/app/data/gym-rules.md"),
        base_dir / "data" / "gym-rules.md",
        Path("data/gym-rules.md"),
    ]
    for candidate in candidates:
        if candidate.exists() and candidate.is_file():
            return candidate

    return base_dir / "gym-rules.md"


def load_gym_rules(rules_path: Path | None = None) -> str:
    path = Path(rules_path) if rules_path else _resolve_default_rules_path()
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
