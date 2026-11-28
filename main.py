import inspect
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

import rules_loader as rules_loader_module
from config import settings
from llm_service import GymAssistantService
from schemas import AskRequest, AskResponse

app = FastAPI(
    title="PulseGym Assistant API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).resolve().parent
CANDIDATE_FRONTEND_DIRS = [
    Path("/app"),
    BASE_DIR,
    Path("/app/frontend"),
    Path("/app/backend/frontend"),
    BASE_DIR / "frontend",
    BASE_DIR.parent / "frontend",
]
frontend_dir = next(
    (p for p in CANDIDATE_FRONTEND_DIRS if (p / "index.html").exists()),
    BASE_DIR,
)

if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_dir)), name="static")


def _resolve_rules_path() -> Path:
    raw_cfg = getattr(settings, "rules_path", None) or os.getenv("RULES_PATH") or ""
    cfg_str = str(raw_cfg).strip()
    candidates = [
        Path(cfg_str) if cfg_str else None,
        Path("/app/gym-rules.md"),
        BASE_DIR / "gym-rules.md",
        Path("/app/data/gym-rules.md"),
        Path("/app/backend/data/gym-rules.md"),
        BASE_DIR / "data" / "gym-rules.md",
        BASE_DIR.parent / "data" / "gym-rules.md",
    ]
    for p in candidates:
        if p and p.exists() and p.is_file():
            return p
    return BASE_DIR / "gym-rules.md"


def _load_rules_safely() -> str:
    rules_path = _resolve_rules_path()
    for fn_name in ("load_rules_text", "load_rules", "get_rules_text", "read_rules"):
        fn = getattr(rules_loader_module, fn_name, None)
        if callable(fn):
            sig = inspect.signature(fn)
            params = [
                pr for pr in sig.parameters.values()
                if pr.kind in (pr.POSITIONAL_ONLY, pr.POSITIONAL_OR_KEYWORD)
                and pr.default is pr.empty
            ]
            res = fn(rules_path) if len(params) >= 1 else fn()
            if isinstance(res, str):
                return res
    return rules_path.read_text(encoding="utf-8")


rules_text = _load_rules_safely()
assistant_service = GymAssistantService(rules_text=rules_text)


@app.get("/", include_in_schema=False)
async def serve_frontend():
    index_file = frontend_dir / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return JSONResponse(
        status_code=404,
        content={
            "detail": "index.html not found",
            "searched_dirs": [str(p) for p in CANDIDATE_FRONTEND_DIRS],
        },
    )


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
async def ask(payload: AskRequest):
    question = str(payload.question or "").strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question must not be empty.")
    try:
        return assistant_service.ask(question)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
