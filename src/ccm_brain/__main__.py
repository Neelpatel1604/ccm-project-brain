import argparse
import json
import sys

from ccm_brain import tools


def main() -> None:
    parser = argparse.ArgumentParser(description="CCM Project Brain local demo")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("serve", help="Run the MCP server on stdio")
    sub.add_parser("api", help="Run the FastAPI wrapper on http://127.0.0.1:8000")
    sub.add_parser("chat-check", help="Call the five V1 chat questions through an MCP client")
    sub.add_parser("measure", help="Print the measurement snapshot")
    sub.add_parser("demo-run", help="Print the V1 demo beats")
    sub.add_parser("graph-login", help="Sign in to Microsoft Graph with a device code")
    sub.add_parser("graph-status", help="Print Microsoft Graph connector status")
    sub.add_parser("graph-seed", help="Upload synthetic Pier 12 files to the signed-in drive")
    sub.add_parser("graph-logout", help="Clear the local Microsoft Graph token cache")

    call = sub.add_parser("call", help="Call one read tool and print JSON")
    call.add_argument("tool")
    call.add_argument("--project", default="pier-12-tower")
    call.add_argument("--query")
    call.add_argument("--doc-type")
    call.add_argument("--overdue-only", action="store_true")
    call.add_argument("--spec-section")
    call.add_argument("--trade")
    call.add_argument("--date", default="2026-12-18")
    call.add_argument("--question")
    call.add_argument("--discipline")
    call.add_argument("--draft-id")
    call.add_argument("--decision")
    call.add_argument("--note")
    call.add_argument("--tool-name")
    call.add_argument("--rating", type=int)
    call.add_argument("--comment")
    call.add_argument("--flow-name")

    args = parser.parse_args()

    if args.command == "serve":
        from ccm_brain.server import run

        run()
        return

    if args.command == "api":
        import uvicorn

        uvicorn.run("ccm_brain.api:app", host="127.0.0.1", port=8000, reload=False)
        return

    if args.command == "measure":
        from ccm_brain.measurement import snapshot

        json.dump(snapshot(), sys.stdout, indent=2)
        sys.stdout.write("\n")
        return

    if args.command == "chat-check":
        import anyio

        from ccm_brain.chat_check import run_chat_check

        report = anyio.run(run_chat_check)
        json.dump(report, sys.stdout, indent=2)
        sys.stdout.write("\n")
        raise SystemExit(0 if report["passed"] else 1)

    if args.command == "graph-login":
        from ccm_brain.graph.auth import GraphAuthError, device_login

        try:
            result = device_login()
        except GraphAuthError as exc:
            json.dump({"signed_in": False, "message": str(exc)}, sys.stdout, indent=2)
            sys.stdout.write("\n")
            raise SystemExit(1)
        json.dump(
            {"signed_in": True, "account": result.get("id_token_claims", {}).get("preferred_username")},
            sys.stdout,
            indent=2,
        )
        sys.stdout.write("\n")
        return

    if args.command == "graph-status":
        from ccm_brain.graph.status import graph_status

        json.dump(graph_status(), sys.stdout, indent=2)
        sys.stdout.write("\n")
        return

    if args.command == "graph-seed":
        from ccm_brain.graph.auth import GraphAuthError
        from ccm_brain.graph.client import GraphClientError
        from ccm_brain.graph.seed import seed_project_files

        try:
            result = seed_project_files()
        except (GraphAuthError, GraphClientError) as exc:
            json.dump({"uploaded": False, "message": str(exc)}, sys.stdout, indent=2)
            sys.stdout.write("\n")
            raise SystemExit(1)
        json.dump(result, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return

    if args.command == "graph-logout":
        from ccm_brain.graph.auth import logout

        logout()
        json.dump({"signed_in": False}, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return

    if args.command == "demo-run":
        from ccm_brain.demo_run import format_demo, run_demo

        report = run_demo()
        sys.stdout.write(format_demo(report))
        raise SystemExit(0 if report["passed"] else 1)

    result = _dispatch(args)
    json.dump(result, sys.stdout, indent=2)
    sys.stdout.write("\n")


def _dispatch(args: argparse.Namespace) -> dict:
    if args.tool == "search_project_documents":
        return tools.search_project_documents(
            project=args.project, query=args.query or "", doc_type=args.doc_type
        )
    if args.tool == "get_open_rfis":
        return tools.get_open_rfis(project=args.project, overdue_only=args.overdue_only)
    if args.tool == "get_submittal_status":
        return tools.get_submittal_status(
            project=args.project, spec_section=args.spec_section
        )
    if args.tool == "get_deficiencies":
        return tools.get_deficiencies(project=args.project, trade=args.trade)
    if args.tool == "summarize_meeting":
        return tools.summarize_meeting(project=args.project, date=args.date)
    if args.tool == "draft_rfi":
        return tools.draft_rfi(
            project=args.project,
            question=args.question or "",
            discipline=args.discipline or "",
        )
    if args.tool == "submit_feedback":
        return tools.submit_feedback(
            tool=args.tool_name or "",
            rating=args.rating or 0,
            comment=args.comment or "",
            source="chat",
        )
    if args.tool == "trigger_flow":
        return tools.trigger_flow(
            flow_name=args.flow_name or "",
            project=args.project,
        )
    if args.tool == "get_job_cost_summary":
        return tools.get_job_cost_summary(project=args.project)
    if args.tool == "review_draft":
        return tools.review_draft(
            draft_id=args.draft_id or "",
            decision=args.decision or "",
            question=args.question,
            note=args.note,
        )
    return {"found": False, "message": "Not found", "data": {"tool": args.tool}}


if __name__ == "__main__":
    main()
