# CCM Project Brain - Product Horizon

Companion to `docs/PRD.md`.
Author: Neelkumar Patel, with additional product thinking for the proposal.
Status: Idea bank. V1 is defined in `docs/versions/V1.md`. Later versions live in `docs/versions/`. Pull a horizon idea into a version before building it.

The original PRD already covers the connection layer: one MCP server, connectors, skills, feedback, measurement, and governance. This note records extra product moves that would make the same posting look more complete, more construction-native, and more demoable, without changing the core idea.

Synthetic data only. No CCM data accessed. Do not claim live CCM systems.

## What the original PRD already does well

- It matches the missing seat in the posting: technical depth, not a new AI strategy.
- One MCP server for Copilot, Claude, and ChatGPT is the right architecture.
- Finance refusal is treated as a feature. That is the right demo instinct.
- Source citation, approval before writes, and audit logs sit in the product, not in a slide.
- Feedback and measurement are product surfaces, which the posting asks for directly.

## Product additions worth considering

These are extras on top of the original PRD. They are not a V1 scope.

### 1. Persona switcher as a first-class demo control

The permission wall only lands if the audience can feel it.

Build a visible signed-in user control:

- Project manager: RFIs, specs, meetings, drawings
- Site supervisor: daily reports, deficiencies, current drawing set
- Estimator: specs, contracts, submittal status
- New joiner: project explainer only
- Accounting: still blocked from general chat, and even when approved only sees a summary
- AI Committee: measurement, audit, tool allowlist, finance approvals

Same question, different user, different answer. That proves delegated permissions better than a paragraph about Graph.

### 2. Approval inbox, not just an approval flag

Write tools should land in a human queue:

- Draft RFI
- Daily report
- Planner task created from a meeting
- Power Automate trigger
- Finance summary request that needs AI Committee approval

Each card shows who asked, which AI client asked, the cited sources, and Approve / Edit / Reject. The demo then has a second screen besides chat.

### 3. Source-of-truth registry

The original PRD already says one source of truth per record type. Make that a named product object:

| Record type | Source of truth | Mirror | Rule |
| --- | --- | --- | --- |
| RFIs | Procore | SharePoint RFI list | Read Procore, cite Procore |
| Submittals | Procore | SharePoint submittal list | Read Procore |
| Drawings current set | SharePoint drawings library | Procore drawing register | Current revision from SharePoint metadata |
| Specs, contracts, permits | SharePoint | none | Excerpt plus link |
| Daily logs | Procore | SharePoint / Power Apps form | Draft in form, official log in Procore after approval |
| Job cost | Sage / Jonas | none | Restricted summary only |

If two systems disagree, the tool says so and cites both. Guessing is a failure.

### 4. Duplicate-and-drift detector

A construction-native skill beyond RFI triage:

- Spec already answers this RFI
- Drawing revision in the RFI does not match the current register
- Submittal spec section has no matching spec page
- Meeting action has no owner or due date
- Deficiency marked closed in one log and open in the other

This turns "errors reduced" into something a coordinator can see.

### 5. Ask-the-current-set, not ask-the-folder

Site staff do not want a search box. They want:

- Current drawing for this sheet, with superseded warning
- What changed on this sheet since last issued for construction
- Which spec section this drawing note points to
- Open deficiencies on this level

A drawing register tool plus revision awareness is more useful than generic document search.

### 6. Ball-in-court and SLA clocks

For RFIs and submittals, show:

- Who owes the next action
- Days open
- Hours until the 48-hour reminder
- Escalation owner if overdue

The AI answer and the Power Automate flow should read the same clock. One number, two surfaces.

### 7. Meeting memory that survives the call

`summarize_meeting` is the start. The product should also:

- Link each action to the transcript timestamp
- Carry unfinished actions into the next meeting brief
- Flag actions whose owner left the project
- Produce a Monday "what is still open from last week" digest

That is how coordinators actually use meeting notes.

### 8. New joiner pack with a permission filter

"Explain this project" should be generated from what the joiner can already open:

- Project snapshot
- Who owns what
- Where drawings, RFIs, and specs live
- Open items this role usually cares about
- What this role must not ask finance chat

If the joiner cannot open a contract, the explainer does not mention its contents.

### 9. Handover pack as a generated artifact

The posting requires handover of code and knowledge. Make the skill produce a pack:

- Tools shipped, with one-pagers
- Connector config and allowlist
- Open feedback and known limits
- Measurement snapshot
- Runbook for the next person

This is useful at end of term and at end of project.

### 10. Site photo to structured record, human confirms

A realistic construction workflow:

- Photo plus short note from the Power Apps form
- AI proposes deficiency, trade, location, and matching drawing sheet
- Supervisor confirms
- Record is drafted, not auto-closed

Same pattern for daily report weather, labour, and work completed. Photos stay attached. The model does not invent a trade.

### 11. 4D look-ahead question

BIM clash lookup is the BIM foothold. A stronger Digital Construction question is:

"What is planned on level 12 next week, which drawings are current, and which clashes are still open?"

That joins schedule, drawing register, and clash table. Blender MCP is a later 3D view, configured rather than claimed as original work.

### 12. Permit, inspection, and expiry watchlist

Easy to demo from synthetic lists, high value on a live job:

- Permits expiring
- Failed inspections
- Hold points still open
- Insurance certificates near expiry, if that data is in scope and not finance-restricted

This is the kind of automation opportunity the posting asks the student to spot.

### 13. Contract and spec clause finder for changes

Estimating and contract admin live in specs and contracts. A cited clause finder helps change review:

- Which clause talks about notice periods
- Which spec section covers the disputed finish
- What the contract says about substitutions

Keep finance amounts out unless the user is approved. Clause text is not the same as job cost.

### 14. Cross-project "who has done this before"

For a coordinator:

"Has another CCM project already answered this RFI pattern?"

Only projects the signed-in person can open. Answers cite the other project record. This is a later connector idea, and a strong one once one project works.

### 15. AI Committee console

The committee is a named user in the original PRD. Give them a console:

- Approved AI tools allowlist
- Connector on/off, including finance
- Approval log with approver name
- Audit search: who asked, which tool, what came back
- Feedback digest
- Measurement one-pager export

Governance becomes something they can click.

### 16. Answer footer as training surface

Every tool answer should end with:

- Sources
- Limits ("this is a draft", "finance is restricted")
- Feedback link
- "What this tool will not do"

That trains people while they work, which matches the documentation duty.

### 17. Demo console for the two-minute script

A small operator page that can replay the six demo beats with the same synthetic project. Useful for interviews, training, and the recorded session. The live chat path still has to work without the console.

### 18. Honesty layer in the UI

Persistent labels:

- Synthetic demo data
- No CCM tenant connected
- Copilot federated connector needs licence and admin setup
- Claude and ChatGPT MCP path is the fallback
- SharePoint permission hygiene is the real-world blocker
- Sage and Jonas depth depends on CCM versions and API access

Trust is part of the product.

## Suggested product shape, if the horizon is kept

One product, four surfaces:

1. Chat through approved MCP clients
2. Approval inbox for writes and restricted reads
3. Staff board: feedback, plus later RFI / submittal / deficiency views if useful
4. AI Committee console: governance, audit, measurement

The MCP server stays the centre. The web surfaces exist so people who will not live in chat can still review, approve, measure, and train.

## Extra MCP tools implied by this horizon

Read:

- `get_current_drawing(project, sheet)`
- `get_drawing_changes(project, sheet, since)`
- `get_sla_clock(project, record_type, record_id)`
- `get_open_actions(project, owner)`
- `get_permit_watchlist(project)`
- `explain_project(project)` with the joiner's permissions
- `find_similar_rfis(project, question)`
- `get_source_of_truth(record_type)`

Write, still approval-gated:

- `propose_deficiency_from_photo(project, photo, note)`
- `queue_approval(action_id, decision)` for the inbox, human only
- `generate_handover_pack(project_or_term)`

Finance stays restricted. No new finance tool should return raw payroll, HR, or ledger rows to chat.

## What I would not add yet

- A custom chatbot UI that replaces Copilot, Claude, or ChatGPT. The posting wants those tools connected, not a fifth chat app as the main product.
- Auto-submit of RFIs, daily reports, or emails. Human send stays.
- Live Procore, SharePoint, Sage, or Jonas in the public demo.
- Claiming Blender MCP, Copilot admin setup, or CCM data access as already done.
- Payroll or HR search of any kind.

## Demo extras that would strengthen the original two-minute script

After the six original beats, three optional beats:

1. Same finance question as an approved accounting user: summary only, approver shown, raw rows still hidden.
2. Drawing question that cites a superseded sheet and warns the user.
3. Duplicate RFI check: "the spec already answers this, here is the clause."

## Where these ideas land

V1 comes from the author and is stored in `docs/versions/V1.md`. Horizon ideas that were pulled forward are parked in later versions:

- V2: drawing register, BIM clash lookup
- V4: approval inbox
- V5: persona switcher, committee console, source-of-truth registry, answer footer
- V7: SLA clocks, drift checks, drawing changes, permit watchlist, clause finder, 4D look-ahead
- V8: handover pack

This file stays the idea store for anything not yet pulled into a version.
