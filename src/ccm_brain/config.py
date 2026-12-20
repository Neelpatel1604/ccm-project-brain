from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
PROJECTS_DIR = DATA_DIR / "projects"
USERS_PATH = DATA_DIR / "demo-users.json"
FEEDBACK_SEED_PATH = DATA_DIR / "feedback" / "seed.json"
RUNTIME_DIR = DATA_DIR / "runtime"
DB_PATH = RUNTIME_DIR / "brain.db"
DEFAULT_PROJECT = "pier-12-tower"
DEFAULT_USER = "maya.chen"
AS_OF = "2026-12-19"
HONESTY = "Synthetic data only. No CCM data accessed."
ALLOWED_FLOWS = ("rfi_sla_reminder",)
