import re
from pathlib import Path
import pandas as pd
from playwright.sync_api import sync_playwright

URL = "https://international-halal.com/ecodes/"

# Direct dynamic path to dataset/ecodes_dataset.csv
CURRENT_DIR = Path(__file__).resolve().parent
OUTPUT_CSV = CURRENT_DIR.parent / "dataset" / "ecodes_dataset.csv"


def clean_ecode(value):
    """Normalize E-code text (e.g. INS 100, e100 -> E100)."""
    if not value:
        return ""
    value = str(value).strip().upper()
    value = value.replace("INS", "").replace("E", "").replace(" ", "")
    value = re.sub(r"[^0-9A-Z\-()]", "", value)
    
    if value.isdigit():
        return f"E{int(value)}"
    return f"E{value}" if value else ""


def scrape_ecodes():
    records = []

    with sync_playwright() as p:
        # headless=True runs quietly in the background
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        print("Opening website...")
        page.goto(URL, wait_until="networkidle", timeout=60000)

        # Set entries dropdown to 100 to reduce total pagination clicks
        length_dropdown = page.locator("select[name*='length']")
        if length_dropdown.count() > 0:
            length_dropdown.select_option("100")
            page.wait_for_timeout(1500)

        page_idx = 1
        while True:
            print(f"Scraping page {page_idx}...")
            page.wait_for_selector("table tbody tr")

            rows = page.locator("table tbody tr").all()
            for row in rows:
                cols = [td.inner_text().strip() for td in row.locator("td").all()]
                if len(cols) >= 4 and cols[0]:  # Ensure row has valid data
                    raw_code = cols[0]
                    records.append({
                        "e_code": clean_ecode(raw_code),
                        "raw_code": raw_code,
                        "name": cols[1],
                        "category": cols[2],
                        "halal_status": cols[3]
                    })

            # Check for next page button
            next_btn = page.locator("a.paginate_button.next, li.next:not(.disabled) a")
            if next_btn.count() > 0 and "disabled" not in (next_btn.get_attribute("class") or ""):
                next_btn.click()
                page.wait_for_timeout(1200)
                page_idx += 1
            else:
                break

        browser.close()

    df = pd.DataFrame(records)
    
    # Remove empty or duplicate entries
    df.dropna(subset=["e_code"], inplace=True)
    df.drop_duplicates(subset=["e_code"], inplace=True)

    # Save directly to dataset/ecodes_dataset.csv
    OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")

    print(f"\nDone! Saved {len(df)} entries to: {OUTPUT_CSV}")


if __name__ == "__main__":
    scrape_ecodes()