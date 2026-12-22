"""CLI entry point.

  python main.py submit --distributor-id 1 --name "Thai chips" --image "C:\\path\\label.jpg"
  python main.py pending
  python main.py review --product-id 5
  python main.py decide --product-id 5 --staff-id 2 --decision approved --remarks "Checked supplier cert"
"""
import argparse
import json
import sqlite3


def build_service():
    from langgraph.checkpoint.sqlite import SqliteSaver
    from config import get_settings
    from database.repository import Repository
    from workflow import adapters
    from workflow.api import HalalInsightService
    from workflow.graph import build_graph
    from workflow.nodes import Services
    from workflow.reasoning import build_reasoner
    from workflow.recommendation import build_recommender

    settings = get_settings()
    repo = Repository(settings)
    # Models/modules load lazily: `pending` and `review` load nothing; a resumed workflow loads only what it needs.
    services = Services(
        ocr=adapters.lazy(lambda: adapters.make_ocr(settings)),
        process_text=adapters.lazy(lambda: adapters.make_text_processor(settings)),
        classify=adapters.lazy(lambda: adapters.make_classifier(settings)),
        categorize=adapters.lazy(adapters.make_categorizer),
        analyze_market=adapters.lazy(adapters.make_market_analyzer),
        reason=(adapters.lazy(lambda: build_reasoner(settings)) if settings.reasoning_enabled else None),
    )
    # SQLite file persists paused workflows across restarts (thread_id = products.thread_id)
    saver = SqliteSaver(sqlite3.connect(settings.checkpoint_db_path, check_same_thread=False))
    graph = build_graph(services, repo, adapters.lazy(lambda: build_recommender(settings)), saver)
    return HalalInsightService(graph, repo)


def main():
    ap = argparse.ArgumentParser(description="HalalInsight backend")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("submit"); s.add_argument("--distributor-id", type=int, required=True)
    s.add_argument("--name", required=True); s.add_argument("--image", required=True)
    sub.add_parser("pending")
    r = sub.add_parser("review"); r.add_argument("--product-id", type=int, required=True)
    d = sub.add_parser("decide"); d.add_argument("--product-id", type=int, required=True)
    d.add_argument("--staff-id", type=int, required=True)
    d.add_argument("--decision", required=True, choices=["approved", "rejected", "Approved", "Rejected"])
    d.add_argument("--remarks", default="")
    args = ap.parse_args()

    svc = build_service()
    if args.cmd == "submit":
        out = svc.submit_product(args.distributor_id, args.name, args.image.strip('"').strip("'"))
    elif args.cmd == "pending":
        out = svc.pending_verifications()
    elif args.cmd == "review":
        out = svc.review_details(args.product_id)
    else:
        out = svc.submit_staff_decision(args.product_id, args.staff_id, args.decision, args.remarks)
    print(json.dumps(out, indent=2, default=str))


if __name__ == "__main__":
    main()
