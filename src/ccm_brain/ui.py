"""Shared HTML layout for the local demo pages."""

from __future__ import annotations

from html import escape

from ccm_brain.auth import get_user, load_users
from ccm_brain.config import AS_OF
from ccm_brain.graph.settings import honesty_text

NAV = [
    ("/", "Overview"),
    ("/drafts", "RFI drafts"),
    ("/feedback", "Feedback"),
    ("/measurement", "Measurement"),
    ("/audit", "Audit log"),
    ("/power-apps/daily-report", "Daily report"),
]


def e(value: object) -> str:
    return escape("" if value is None else str(value), quote=True)


def page(title: str, body: str, active: str) -> str:
    user = get_user()
    nav = []
    for href, label in NAV:
        current = " is-active" if href == active else ""
        nav.append(f'<a class="nav-link{current}" href="{href}">{e(label)}</a>')
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)} · CCM Project Brain</title>
  <link rel="icon" href="/static/ccm-logo.png">
  <link rel="stylesheet" href="/static/app.css">
</head>
<body>
  <div class="shell">
    <aside class="sidebar">
      <div class="brand">
        <img class="brand-logo" src="/static/ccm-logo.png" alt="CCM logo">
        <div>
          <strong>Project Brain</strong>
          <small>Clark Construction demo</small>
        </div>
      </div>
      <nav class="nav">{''.join(nav)}</nav>
      <div class="sidebar-meta">
        <p class="meta-label">Demo project</p>
        <p>Pier 12 Tower</p>
        <p>Clock {e(AS_OF)}</p>
      </div>
    </aside>
    <div class="main">
      <header class="topbar">
        <div>
          <p class="eyebrow">Synthetic project workspace</p>
          <h1>{e(title)}</h1>
        </div>
        <form class="user-switch" method="post" action="/session/user">
          <input type="hidden" name="next" value="{e(active)}">
          <label>
            Demo user
            <select name="user_id" onchange="this.form.submit()">
              {''.join(_user_option(row, user['id']) for row in load_users())}
            </select>
          </label>
          <small>{e(user.get("role") or "demo user").replace("_", " ")}</small>
        </form>
      </header>
      <p class="honesty">{e(honesty_text())}</p>
      {body}
    </div>
  </div>
</body>
</html>
"""


def _user_option(user: dict, current_id: str) -> str:
    selected = " selected" if user["id"] == current_id else ""
    label = f"{user.get('name') or user['id']} ({user['id']})"
    return f'<option value="{e(user["id"])}"{selected}>{e(label)}</option>'


def status_pill(status: str) -> str:
    label = status.replace("_", " ")
    kind = "neutral"
    if status in {"pending_approval", "new", "open"}:
        kind = "warn"
    elif status in {"approved_locally", "shipped", "ok"}:
        kind = "good"
    elif status in {"rejected", "overdue"}:
        kind = "bad"
    elif status in {"triaged", "in_progress"}:
        kind = "info"
    return f'<span class="pill pill-{kind}">{e(label)}</span>'
