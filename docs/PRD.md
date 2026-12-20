# CCM Project Brain - Detailed PRD

For: Clark Construction Management (CCM), AI Developer Student Co-op, Sheridan Works 63174
Term: Winter 2027, Mississauga, in-person
Author: Neelkumar Patel
Status: Proposal / demo design. Synthetic data only. No CCM data accessed.

This file is the full product PRD. It has no delivery timeline. What to build first lives in `docs/versions/V1.md`. Later cuts live in `docs/versions/`. Additional product thinking lives in `docs/PRD-horizon.md`. The job description lives in `docs/JD.md`.

## 1. Why this product exists

The posting says CCM's AI team has already mapped workflows and needs a developer to turn them into working tools. The team knows the business. The missing seat is technical depth: back-end services and integrations connecting AI tools (Claude, Microsoft Copilot, ChatGPT) to the systems CCM already uses (Procore, SharePoint, Microsoft 365, Sage, Jonas), with governance, documentation, measurement, and training.

CCM Project Brain is that connection layer, built as one product:

- One custom MCP server in front of CCM project data
- Connectors for Procore, SharePoint, Microsoft 365, Sage, and Jonas
- Reusable AI skills on top (RFI triage, submittal chase, meeting to actions)
- A feedback board where staff submit feedback on prototypes, triaged in the open
- Measurement built in: time saved, errors reduced, duplicate RFIs avoided
- Governance by design: delegated permissions, approved tools only, restricted data excluded, human approval before any write, full audit log

One MCP server serves Copilot, Claude, and ChatGPT, because MCP is the common plug. Microsoft 365 Copilot supports custom federated connectors pointing at your own MCP server with Entra SSO. Claude and ChatGPT connect to MCP servers directly. Build once, approved AIs all work.

## 2. Users

- AI Specialist and AI Committee lead: own mapped workflows, approve tools, read measurement reports
- Project managers and coordinators: RFIs, submittals, meeting actions, document search
- Site supervision: daily reports, deficiencies, drawings lookup
- Estimating and contract administration: specs, contracts, submittal status
- Accounting and finance: restricted. Sage and Jonas data only for approved tasks, never general chat access
- New joiners: "explain this project" from its SharePoint site

## 3. Systems to integrate

### 3.1 Microsoft 365 and SharePoint (core)

SharePoint Online: one site per project. Libraries for drawings, RFIs, submittals, contracts, permits, specs. Metadata: project, discipline, document type, approval status. Version history.

SharePoint Lists: RFI log, submittal log, deficiency log, inspection log. Ball-in-court, status, due date.

Teams: project channels, Files tab is the SharePoint library, meeting transcripts.

Outlook: email threads carrying RFI substance and approvals.

OneDrive: personal working files, sync is how the team already moves data.

Planner / To Do: tasks. Forms: checklists. Excel: logs and schedules.

Access path: Microsoft Graph API with delegated permissions. The AI sees only what the signed-in person can already open. Entra ID for identity and SSO. Purview labels respected.

### 3.2 Procore

RFIs, submittals, drawings, daily logs, punch/deficiency items, photos.

Access path: Procore REST API, OAuth. Read first: list open RFIs, submittal status, drawing register. Write later, approval-gated: draft RFI, log daily report.

Sync rule: Procore and SharePoint lists must not drift. One source of truth per record type, named in config. The MCP tool reads from the source of truth and cites it.

### 3.3 Sage and Jonas (finance / accounting)

Job cost, commitments, invoices, payroll-adjacent data.

Hard rule from the posting: confidential data such as payroll, HR, or finance is restricted unless approved for specific tasks.

Design: finance connectors ship disabled. Enabled per task, per role, with AI Committee approval recorded. Read-only summaries only, no raw payroll rows into chat. Every finance query is audit-logged with approver name.

Demo: synthetic Sage/Jonas-style tables with a visible permission wall. The AI refuses finance questions for a non-approved user and shows the refusal. That refusal is a feature to demonstrate, not hide.

### 3.4 BIM and 3D (asset in the posting)

Revit, Navisworks, AutoCAD, Fuzor 4D, OpenSpace 360 already in Digital Construction.

Product angle: model metadata lookup (element, level, discipline, clash status) through the same MCP server, and a path to connect Blender with MCP for 4D site model questions. Blender MCP already exists as a tool; the work is connecting and configuring it, not claiming to have built it.

Demo: synthetic element table, "which elements on level 12 have open clashes" with cited source.

### 3.5 Power Automate and Power Apps (asset in the posting)

Power Automate flows: RFI routing, 48-hour SLA reminders, approval escalation, submittal aging digest every Monday.

Power Apps: site forms for RFI submission with photos, daily report entry, deficiency logging.

Product angle: the MCP server triggers approved flows as tools, and flow results come back as cited records. Learn and build one flow and one app in the demo to prove the asset, not just name it.

## 4. MCP tools (full set)

Read tools, ship first:

- `search_project_documents(project, query, doc_type)` - specs, contracts, permits. Excerpts plus source links.
- `get_open_rfis(project, overdue_only)` - number, question, ball-in-court, due date, days open.
- `get_submittal_status(project, spec_section)` - pending approvals, aging.
- `get_deficiencies(project, trade)` - open items by discipline.
- `summarize_meeting(project, date)` - transcript to decisions, action items, owners.
- `find_person(topic)` - who owns what across project lists.
- `get_drawing_register(project, discipline)` - current revision, superseded flag.
- `get_model_clashes(project, level)` - BIM clash status, synthetic in demo.
- `get_job_cost_summary(project)` - Sage/Jonas, restricted, approval and role gated.

Write tools, approval-gated, every time:

- `draft_rfi(project, question, discipline)` - creates draft, human reviews and submits.
- `log_daily_report(project, notes)` - structured entry.
- `create_task(owner, title, due)` - Planner task from a meeting action.
- `submit_feedback(tool, rating, comment)` - writes to the feedback board.
- `trigger_flow(flow_name, payload)` - approved Power Automate flows only, allowlisted.

Every tool returns its source. "Not found" beats guessing. Every call is audit-logged: who asked, which tool, what data returned, timestamp.

## 5. Reusable AI skills (prompt packs)

- RFI triage: before a new RFI goes out, check if specs or drawings already answer it. Kills duplicate RFIs.
- Submittal chase: weekly aging report plus draft reminder emails, human sends.
- Meeting to actions: transcript to decisions, owners, due dates, Planner tasks, Teams post.
- New joiner: explain this project from its SharePoint site in one page.
- Handover: end-of-term and end-of-project knowledge pack. The posting requires handover; this skill makes it automatic.
- Daily report helper: site notes and photos to a structured daily log entry, human approves.

## 6. Feedback board

The posting asks to test and improve prototypes based on user feedback. So feedback is a product surface, not an afterthought.

- Separate page where staff submit feedback per tool: what they tried, what happened, rating, screenshot optional.
- Board view: new, triaged, in progress, shipped, with owner and date.
- Feedback also submittable from chat through `submit_feedback`, so it lands in the same board.
- Recurring digest to the AI Committee: top issues, tools with low ratings, fixes shipped.

Demo: working board on synthetic feedback, submit from the page and from chat, both appear.

## 7. Measurement

The posting asks to measure time saved and errors reduced and share findings with the AI Committee.

- Per tool: uses, unique users, median time to answer vs manual baseline, thumbs up/down.
- RFI cycle time, duplicate RFIs avoided, submittal aging, search time saved.
- One dashboard page, exportable one-page report for the AI Committee.
- Baseline first: measure manual search and RFI handling before pilot claims anything.

## 8. Governance, privacy, security

Directly from the posting, treated as requirements, not decoration:

- Only AI tools approved under CCM AI governance. Allowlist in config.
- Delegated permissions only. No god-mode app access. If a person cannot open the file, the AI cannot see it.
- Payroll, HR, finance restricted unless approved for specific tasks. Approval recorded.
- Responsible AI: transparency (cited sources), human oversight (approval before writes), bias risk noted in docs.
- Confidentiality: data stays in the CCM tenant, no training on CCM data, restricted sites excluded by allowlist.
- Ownership and handover: all code, skills, docs, and data belong to CCM, stored in CCM systems, handed over at end of placement. Repo, README, runbook, and this PRD are the handover pack.
- Audit log retained and reviewable.

## 9. Documentation and training

- README: architecture, setup, connector config, governance page, pilot plan.
- Per-tool one-pager: what it does, example questions, limits.
- Training: short session per team, recorded, plus feedback board link in every tool answer footer.
- Knowledge does not sit with one person: docs are a deliverable, not a favour.

## 10. Architecture

User in Copilot, Claude, or ChatGPT
-> MCP client (Copilot federated connector, or Claude/ChatGPT MCP connector)
-> CCM MCP Server (Python, FastAPI, Azure App Service or Container Apps, Entra SSO)
-> Connectors: Microsoft Graph (SharePoint, Teams, Outlook, Planner, OneDrive), Procore API, Sage/Jonas restricted connector, BIM metadata, Power Automate allowlisted flows
-> Audit log, feedback board, measurement dashboard

Stack matches the posting: Python, HTML, CSS, JavaScript for the board and dashboard, SQL for logs and feedback, REST APIs throughout, Azure hosting, Power Automate and Power Apps as first-class citizens.

## 11. Demo plan (synthetic, no CCM data)

Synthetic project: one tower project, SharePoint-like folders, spec PDFs, RFI list, submittal log, deficiency log, meeting transcript, Procore-style records, Sage/Jonas-style finance tables behind the permission wall, BIM clash table, seeded feedback board.

Two-minute video script:

1. "Which RFIs are overdue and who owes the answer?" Cited list.
2. "What does the spec say about level 12 slab curing?" Cited excerpt with source link.
3. "Draft an RFI about the parkade ramp slope, structural." Draft created, approval step shown.
4. "Summarize yesterday's coordination meeting into action items." Owners and due dates.
5. Finance question as a non-approved user. Refused, with reason. Governance shown, not claimed.
6. Feedback submitted from chat, appears on the board. Measurement dashboard, time saved.

## 12. Pilot plan

A pilot is a sequence of capabilities, not a calendar.

- Review mapped workflows with the AI Specialist, pick one project, take a baseline measurement.
- SharePoint and Microsoft 365 connector, read tools, feedback board live.
- Procore connector, RFI triage and meeting skills, Power Automate SLA flow, Power Apps daily report form.
- Sage/Jonas restricted read for one approved task, BIM clash lookup, training sessions.
- Measurement report to the AI Committee, documentation, handover pack.

Success metrics: search time saved, RFI cycle time, duplicate RFIs avoided, feedback response time, staff trained.

Build cuts for the demo and later work live in `docs/versions/`. The PRD does not assign dates or week numbers.

## 13. Risks and honesty

- Synthetic data only in the demo. Never claim CCM data access.
- Copilot federated connectors need Copilot licences and admin setup. Claude and ChatGPT MCP path works without that. Present both.
- SharePoint permission hygiene is the real-world blocker. Name it early.
- Sage and Jonas integration depth depends on CCM's versions and API access. Restricted design holds either way.
- Procore and SharePoint overlap: pick one source of truth per record type before building sync.

## 14. How this maps to the posting, line by line

- Turn mapped workflows into working tools: sections 4, 5, 12 and `docs/versions/`
- Back-end integrations to Procore, SharePoint, Microsoft 365, Sage, Jonas: section 3
- Claude, Copilot, ChatGPT: section 1, one MCP server for all three
- Python, HTML, CSS, JavaScript: section 10
- SQL, REST APIs, Azure, Power Automate, Power Apps: sections 3.5, 10
- MCP and connectors: sections 4, 10
- Responsible AI, human oversight: sections 4, 8
- Privacy, restricted finance data: sections 3.3, 8
- Test and improve from user feedback: section 6
- Measure time saved, errors reduced: section 7
- Document and train: section 9
- Construction, BIM, 3D interest: section 3.4
- Ownership and handover: sections 8, 9
