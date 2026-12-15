"""Build training data for the CATEGORY model from Open Food Facts (supervisor follow-up, Nov 2026).

Why: the category SVM scored 93.75% in cross-validation on dataset/product.csv (160 Shopee listings) but only
about 35-45% on real uploaded labels (category_realtest.csv). Shopee listings do not look like label text.
Open Food Facts has many products whose ingredient text was typed from the real label, each with a category.

Uses the Open Food Facts BULK export (Parquet on Hugging Face), which is the officially recommended way to
reuse their data; the per-product API is for one-off lookups only. Read with DuckDB: only the needed columns,
the whole file is not downloaded, but the scan still takes a while (10-30 minutes).

  python script\\fetch\\build_category_training.py            -> dataset/category_training_off.csv

Data: Open Food Facts, ODbL. Credit it in the report: "Contains data from Open Food Facts, available under the
Open Database License."
"""
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PARQUET = "https://huggingface.co/datasets/openfoodfacts/product-database/resolve/main/food.parquet"
OUT = ROOT / "dataset" / "category_training_off.csv"

# Our 8 categories <- Open Food Facts category tags. Checked in this order, so a "canned" or "frozen" product
# goes to Canned Food / Frozen Food even if it is also tagged as meat or meals.
CATEGORY_MAP = [
    ("Canned Food", ["en:canned-foods"]),
    ("Frozen Food", ["en:frozen-foods"]),
    ("Instant Food", ["en:instant-noodles", "en:dried-products-to-be-rehydrated", "en:instant-soups",
                      "en:instant-porridges"]),
    ("Drinks", ["en:beverages", "en:plant-based-milk-alternatives", "en:dairy-drinks", "en:yogurt-drinks"]),
    ("Bread", ["en:breads", "en:sandwiches", "en:buns"]),
    ("Candy", ["en:confectioneries", "en:candies", "en:chocolates", "en:gummies"]),
    ("Snack", ["en:salty-snacks", "en:crisps", "en:crackers", "en:appetizers"]),
    ("Raw Meat", ["en:meats", "en:poultries", "en:fresh-meats"]),
]
SEA = ["en:thailand", "en:malaysia", "en:singapore", "en:indonesia", "en:vietnam", "en:philippines"]


def our_category(tags):
    tags = set(tags or [])
    return next((ours for ours, off_tags in CATEGORY_MAP if tags.intersection(off_tags)), None)


def english(texts):
    """The English entry of a [{lang, text}] list, or ''."""
    for t in texts or []:
        if t["lang"] in ("en", "main") and t["text"] and re.search(r"[A-Za-z]{3}", t["text"]) \
                and not re.search(r"[฀-๿]", t["text"]):
            return t["text"].strip()
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-category", type=int, default=150, help="products kept per category")
    ap.add_argument("--exclude", default=str(ROOT / "category_realtest.csv"),
                    help="CSV whose barcodes (file column) must NOT be used for training: the test labels")
    args = ap.parse_args()

    import duckdb

    def quoted(values):
        return ", ".join(f"'{v}'" for v in values)

    all_tags = sorted({t for _, tags in CATEGORY_MAP for t in tags})
    # our category, decided inside DuckDB with the same priority as our_category()
    case = " ".join(f"WHEN list_has_any(categories_tags, [{quoted(tags)}]) THEN '{cat}'" for cat, tags in CATEGORY_MAP)
    english_text = "list_extract(list_filter({col}, lambda x: x.lang IN ('en', 'main')), 1).text"
    con = duckdb.connect()
    # a laptop has little RAM: keep DuckDB under 3 GB and let it spill to disk instead of crashing
    con.execute("INSTALL httpfs; LOAD httpfs; SET memory_limit='3GB'; SET preserve_insertion_order=false;")
    print("Scanning Open Food Facts (this takes a while) ...", flush=True)
    rows = con.execute(f"""
        WITH base AS (
            SELECT code,
                   {english_text.format(col="product_name")} AS name,
                   {english_text.format(col="ingredients_text")} AS ing,
                   CASE {case} END AS cat,
                   list_has_any(countries_tags, [{quoted(SEA)}]) AS sea
            FROM read_parquet('{PARQUET}')
            WHERE list_has_any(categories_tags, [{quoted(all_tags)}])
        )
        SELECT code, name, ing, cat, sea FROM base
        WHERE cat IS NOT NULL AND ing IS NOT NULL AND name IS NOT NULL AND length(ing) >= 15
        -- keep a few hundred per category (South-East Asian first), not every product in the world
        QUALIFY row_number() OVER (PARTITION BY cat ORDER BY sea DESC, hash(code)) <= {args.per_category * 4}
    """).fetchall()
    print(f"{len(rows)} candidate products", flush=True)

    excluded = set()
    if Path(args.exclude).exists():
        excluded = {Path(r["file"]).stem for r in csv.DictReader(open(args.exclude, encoding="utf-8-sig"))}

    by_cat = {c: [] for c, _ in CATEGORY_MAP}
    for code, name, ing, cat, sea in rows:
        ing, name = english([{"lang": "en", "text": ing}]), english([{"lang": "en", "text": name}])
        if not ing or not name or code in excluded:              # skips Thai-script text and the test labels
            continue
        by_cat[cat].append((not sea, code, name, ing))          # South-East Asian products first
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["code", "Product Title", "Ingredients", "Category Path", "south_east_asia"])
        for cat, items in by_cat.items():
            for not_sea, code, name, ing in sorted(items)[: args.per_category]:
                w.writerow([code, name[:200], ing[:1500], cat, not not_sea])
            print(f"{cat:13} {min(len(items), args.per_category):4} kept "
                  f"({sum(1 for i in items if not i[0])} from South-East Asia, {len(items)} available)")
    print(f"\nSaved {OUT}")


if __name__ == "__main__":
    main()
