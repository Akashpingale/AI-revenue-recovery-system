from __future__ import annotations

import os
import subprocess
from functools import lru_cache
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = BACKEND_ROOT.parent
DATA_DIR = Path(os.getenv("RECLAIM_DATA_DIR", REPO_ROOT / "data"))
REPORTS_DIR = Path(os.getenv("RECLAIM_REPORTS_DIR", REPO_ROOT / "reports"))
MODELS_DIR = Path(os.getenv("RECLAIM_MODELS_DIR", BACKEND_ROOT / "models"))

DATA_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
MODELS_DIR.mkdir(parents=True, exist_ok=True)


def database_url() -> str:
    url = os.getenv("RECLAIM_DATABASE_URL")
    if url:
        return url
    return f"sqlite+pysqlite:///{(DATA_DIR / 'reclaim.db').as_posix()}"


POLICY_TOKEN_SECRET = os.getenv("RECLAIM_TOKEN_SECRET", "reclaim-dev-secret-not-for-production")
POLICY_TOKEN_TTL_SECONDS = int(os.getenv("RECLAIM_TOKEN_TTL_SECONDS", "60"))
EXPERIMENT_SALT = os.getenv("RECLAIM_EXPERIMENT_SALT", "reclaim-control-arm-v1")

LLM_PROVIDER = os.getenv("RECLAIM_LLM_PROVIDER", "deterministic_stub")
LLM_MODEL = os.getenv("RECLAIM_LLM_MODEL", "stub-diagnosis-1")
LLM_ENABLED = os.getenv("RECLAIM_LLM_ENABLED", "1") not in ("0", "false", "False")
LLM_TIMEOUT_SECONDS = float(os.getenv("RECLAIM_LLM_TIMEOUT_SECONDS", "8"))

DEFAULT_SEED = int(os.getenv("RECLAIM_SEED", "42"))


@lru_cache(maxsize=1)
def code_sha() -> str:
    env = os.getenv("RECLAIM_CODE_SHA")
    if env:
        return env[:12]
    try:
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            timeout=5,
        )
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout.strip()[:12]
    except Exception:
        pass
    return "nogit000000"
