"""Find Thai products in Open Food Facts whose ingredients contain pork / lard / alcohol, to get real labels
for TESTING the Non-Halal path (and later the gold set). These photos are test data: never train on them.

Uses the Open Food Facts search API: a handful of requests, filtered on their server. Their rule is
"1 API call = 1 real scan", so this script stays small (a few pages, a pause between calls). For hundreds of
images use their bulk image export (AWS Open Data) instead of the API.

Run from the project root:
  python script\\fetch\\find_haram_off.py                    # list candidates -> off_haram_candidates.csv
  python script\\fetch\\find_haram_off.py --download 8        # also save up to 8 ingredient photos

Data: Open Food Facts, ODbL (database) / CC-BY-SA (images). Credit it in the report and the app:
"Contains data from Open Food Facts, available under the Open Database License."
"""
import argparse
import csv
import time
from pathlib import Path

import requests

SEARCH_URL = "https://world.openfoodfacts.org/api/v2/search"
IMAGE_BASE = "https://images.openfoodfacts.org/images/products"
HEADERS = {"User-Agent": "HalalInsight-FYP/1.0 (IIUM student project)"}
# OFF ingredient taxonomy tags; '|' means OR in the search API
HARAM_TAGS = "en:pork|en:lard|en:pork-fat|en:bacon|en:ham|en:pork-meat|en:wine|en:alcohol|en:rum"
FIELDS = "code,product_name,product_name_th,ingredients_text_th,ingredients_text,ingredients_tags,images"
# separate test root, so evaluate_labels.py --root dataset\off_test reads the folder name HARAM as the label
OUT_DIR = Path("dataset") / "off_test" / "HARAM"


def image_folder(code: str) -> str:
    """OFF splits 13-digit barcodes into folders: 8850123110115 -> 885/012/311/0115."""
    return f"{code[:3]}/{code[3:6]}/{code[6:9]}/{code[9:]}" if len(code) > 8 else code


def ingredient_image_url(code: str, images: dict) -> str:
    """Full-size URL of the selected ingredients photo (Thai first), or '' if the product has none."""
    selected = {k: v for k, v in (images or {}).items() if k.startswith("ingredients") and v.get("rev")}
    for key in ("ingredients_th", "ingredients_en", "ingredients", *selected):
        if key in selected:
            return f"{IMAGE_BASE}/{image_folder(code)}/{key}.{selected[key]['rev']}.full.jpg"
    return ""


def search(pages: int, page_size: int):
    products = []
    for page in range(1, pages + 1):
        resp = requests.get(SEARCH_URL, headers=HEADERS, timeout=60, params={
            "countries_tags_en": "thailand", "ingredients_tags": HARAM_TAGS,
            "fields": FIELDS, "page_size": page_size, "page": page})
        resp.raise_for_status()
        batch = resp.json().get("products", [])
        products += batch
        if len(batch) < page_size:
            break
        time.sleep(2)                                   # be gentle: this is a shared, free service
    return products


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", type=int, default=2)
    ap.add_argument("--page-size", type=int, default=50)
    ap.add_argument("--download", type=int, default=0, help="save up to N ingredient photos")
    ap.add_argument("--out", default="off_haram_candidates.csv")
    args = ap.parse_args()

    print("Searching Open Food Facts: Thailand + pork/lard/alcohol ingredients ...")
    found = []
    for p in search(args.pages, args.page_size):
        code = p.get("code", "")
        haram = [t for t in p.get("ingredients_tags") or [] if t in HARAM_TAGS.split("|")]
        found.append({
            "code": code, "name": p.get("product_name_th") or p.get("product_name") or "",
            "haram_tags": ", ".join(haram), "image_url": ingredient_image_url(code, p.get("images")),
            "product_page": f"https://world.openfoodfacts.org/product/{code}",
            "ingredients": (p.get("ingredients_text_th") or p.get("ingredients_text") or "")[:500]})

    with open(args.out, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(found[0]) if found else ["code"])
        writer.writeheader()
        writer.writerows(found)

    with_photo = [r for r in found if r["image_url"]]
    print(f"\n{len(found)} products found, {len(with_photo)} with an ingredients photo. Saved to {args.out}\n")
    for r in found:
        print(f"{r['code']}  {r['name'][:40]:40}  [{r['haram_tags']}]  {'photo' if r['image_url'] else 'no photo'}")

    if args.download:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        saved, failed = 0, []
        for r in with_photo[: args.download]:
            target = OUT_DIR / f"{r['code']}.jpg"
            if target.exists():                         # re-running only fetches what is still missing
                continue
            try:
                resp = requests.get(r["image_url"], headers=HEADERS, timeout=60)
                if resp.ok and resp.headers.get("content-type", "").startswith("image/"):
                    target.write_bytes(resp.content)
                    saved += 1
                    print(f"saved {target}")
                else:
                    failed.append(r["code"])
            except requests.RequestException as exc:    # one slow photo must not stop the rest
                print(f"failed {r['code']}: {type(exc).__name__}")
                failed.append(r["code"])
            time.sleep(1)
        print(f"\n{saved} new photos saved in {OUT_DIR}. Open each one: the haram word must really be on the label.")
        if failed:
            print(f"{len(failed)} failed ({', '.join(failed)}); run the same command again later to retry them.")


if __name__ == "__main__":
    main()
