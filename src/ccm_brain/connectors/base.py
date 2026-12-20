from pathlib import Path

from ccm_brain.config import PROJECTS_DIR


def project_dir(project: str) -> Path | None:
    slug = project.strip().lower().replace(" ", "-")
    path = PROJECTS_DIR / slug
    if path.is_dir():
        return path
    for candidate in PROJECTS_DIR.iterdir():
        meta = candidate / "project.json"
        if not meta.exists():
            continue
        name = meta.read_text(encoding="utf-8")
        if project.strip().lower() in name.lower():
            return candidate
    return None


def relative_data_path(path: Path) -> str:
    from ccm_brain.config import ROOT

    return path.resolve().relative_to(ROOT).as_posix()
