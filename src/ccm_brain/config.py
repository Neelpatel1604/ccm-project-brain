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
FEEDBACK_TOOLS = (
    ("search_project_documents", "Search project documents"),
    ("get_open_rfis", "Open RFIs"),
    ("get_submittal_status", "Submittal status"),
    ("get_deficiencies", "Deficiencies"),
    ("summarize_meeting", "Meeting summary"),
    ("draft_rfi", "Draft RFI"),
    ("review_draft", "Review draft"),
    ("submit_feedback", "Submit feedback"),
    ("trigger_flow", "Trigger flow"),
    ("get_job_cost_summary", "Job cost summary"),
)
FEEDBACK_TOOL_LABELS = dict(FEEDBACK_TOOLS)
