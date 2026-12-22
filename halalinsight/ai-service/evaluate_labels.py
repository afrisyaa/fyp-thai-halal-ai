"""Stage 5a: compare the NEW pipeline with the OLD folder labels. No DB, market or LLM.

The folder names come from the old pipeline, not from an expert, so a disagreement is something to REVIEW
(improvement or regression?), not automatically an error.

  python script\\evaluate_labels.py --root "dataset\\thai_ingredient_dataset" --per-folder 5
Run from the project ROOT. Sub-folders must be named HALAL / DOUBTFUL / NON-HALAL (or similar).
"""
import argparse
import csv
import sys
import time
from pathlib import Path

from config import get_settings
from workflow import adapters
from workflow.evaluation import evaluate_image, expected_from_folder, summarize

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp"}
COLUMNS = ["file", "old_label", "new_prediction", "agrees", "n_ingredients", "doubtful", "non_halal", "detail", "error",
           "raw_ocr", "translated", "llm_notes"]
RENAME = {"expected": "old_label", "predicted": "new_prediction", "match": "agrees"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--per-folder", type=int, default=5)
    ap.add_argument("--delay", type=float, default=3.5, help="seconds between images (Typhoon OCR limit)")
    ap.add_argument("--out", default="evaluation_results.csv")
    ap.add_argument("--reasoning", action="store_true",
                    help="also run the LLM ingredient review (one Typhoon call per label)")
    ap.add_argument("--names", default="",
                    help="CSV with 'file' and 'name' columns, to pass each label's product name (as in the app)")
    args = ap.parse_args()
    names = {}
    if args.names:
        names = {Path(r["file"]).name: r["name"] for r in csv.DictReader(open(args.names, encoding="utf-8-sig"))}

    root = Path(args.root)
    if not root.is_dir():
        sys.exit(f"Folder not found: {root.resolve()}")
    jobs, seen = [], []
    for sub in sorted(p for p in root.iterdir() if p.is_dir()):
        seen.append(sub.name)
        expected = expected_from_folder(sub.name)
        if expected is None:
            print(f"Skipping folder '{sub.name}' (name not recognised as halal/doubtful/non-halal)")
            continue
        images = sorted(f for f in sub.iterdir() if f.suffix.lower() in IMAGE_EXT)[: args.per_folder]
        jobs += [(f, expected) for f in images]
    if not jobs:
        sys.exit(f"No labelled images found. Sub-folders seen in {root}: {seen}")

    settings = get_settings()
    print(f"\nLoading models, then checking {len(jobs)} images...\n")
    ocr = adapters.make_ocr(settings)
    process = adapters.make_text_processor(settings)
    classify = adapters.make_classifier(settings)
    if args.reasoning:
        from workflow.reasoning import build_reasoner
        review = build_reasoner(settings)
        rule_classify = classify
        classify = lambda ingredients: review("", rule_classify(ingredients))   # noqa: E731

    rows = []
    for i, (path, expected) in enumerate(jobs, 1):
        name = names.get(path.name, "")
        row = evaluate_image(path, expected, ocr, lambda raw, n=name: process(raw, n), classify)
        rows.append(row)
        if row["error"]:
            print(f"[{i}/{len(jobs)}] {path.parent.name}/{path.name}  ERROR  {row['error']}", flush=True)
        else:
            flag = "" if row["match"] == "True" else "  <-- DIFFERS"
            print(f"[{i}/{len(jobs)}] {path.parent.name}/{path.name}  old={expected}  "
                  f"new={row['predicted']}{flag}  ingredients={row['n_ingredients']}  "
                  f"doubtful=[{row['doubtful']}]  non-halal=[{row['non_halal']}]", flush=True)
        time.sleep(args.delay)

    with open(args.out, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows([{RENAME.get(k, k): v for k, v in r.items()} for r in rows])

    s = summarize(rows)
    checked = s["images"] - s["errors"]
    print(f"\n===== SUMMARY =====\nimages: {s['images']}  errors: {s['errors']}  "
          f"agree with old folder label: {s['correct']}/{checked}")
    print(f"share of ingredients marked Doubtful: {s['doubtful_ingredient_rate']:.1%}")
    print("\nold label -> new prediction (count)")
    for (old, new), n in sorted(s["confusion"].items()):
        print(f"  {old:10} -> {new:10} {n}")
    diffs = [r for r in rows if not r["error"] and r["match"] != "True"]
    if diffs:
        print("\n===== TO REVIEW BY A HUMAN (new result differs from old folder) =====")
        for r in diffs:
            print(f"\n{Path(r['file']).parent.name}/{Path(r['file']).name}: old={r['expected']} new={r['predicted']}")
            print(f"  {r['detail']}")
    print(f"\nFull details saved to {Path(args.out).resolve()}")


if __name__ == "__main__":
    main()
