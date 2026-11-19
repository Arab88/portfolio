"""Collect public café listings from 2GIS search into a CSV file.

Drives a visible Chrome window (2GIS shows a captcha to headless browsers) and
reads the places that every search page keeps in `window.initialState`.

    python scraper.py                  # every page for "кафе" in Almaty
    python scraper.py --max-pages 3    # quick try
    python scraper.py --query пиццерия --out data/pizza.csv

Re-running continues from the last page already saved in the CSV.
"""
import argparse
import csv
import json
import random
import re
import time
from pathlib import Path
from urllib.parse import quote

FIELDS = [
    "id", "name", "kind", "address", "district", "lat", "lon",
    "rating", "review_count", "rating_count", "avg_bill", "branch_count",
    "photo_count", "primary_rubric", "rubrics", "attributes", "created_at", "page",
]

READ_PLACES_JS = (
    "return window.initialState"
    " ? JSON.stringify(Object.values(window.initialState.data.entity.profile))"
    " : null"
)


def flatten(place: dict) -> dict:
    """Turn one 2GIS place record into a flat row. Missing values stay empty."""
    d = place.get("data") or {}
    name = d.get("name_ex") or {}
    point = d.get("point") or {}
    reviews = d.get("reviews") or {}
    rubrics = d.get("rubrics") or []
    attributes = [a for g in d.get("attribute_groups") or [] for a in g.get("attributes") or []]

    # The average bill comes as text, e.g. "Чек 5000 ₸".
    bill_text = next((a["name"] for a in attributes if a.get("tag") == "food_service_avg_price"), "")
    bill_digits = re.sub(r"\D", "", bill_text)

    return {
        "id": d.get("id", ""),
        "name": name.get("primary") or d.get("name", ""),
        "kind": name.get("extension", ""),
        "address": d.get("address_name", ""),
        "district": next((a["name"] for a in d.get("adm_div") or [] if a.get("type") == "district"), ""),
        "lat": point.get("lat", ""),
        "lon": point.get("lon", ""),
        "rating": reviews.get("general_rating", ""),
        "review_count": reviews.get("general_review_count", ""),
        "rating_count": reviews.get("general_review_count_with_stars", ""),
        "avg_bill": int(bill_digits) if bill_digits else "",
        "branch_count": (d.get("org") or {}).get("branch_count", ""),
        "photo_count": sum(c.get("count", 0) for c in d.get("external_content") or [] if c.get("type") == "photo_album"),
        "primary_rubric": next((r["name"] for r in rubrics if r.get("kind") == "primary"), ""),
        "rubrics": ";".join(r["name"] for r in rubrics),
        "attributes": ";".join(a["tag"] for a in attributes if a.get("tag")),
        "created_at": (d.get("dates") or {}).get("created_at", ""),
    }


def read_places(driver, timeout: float = 40) -> list:
    """Wait for the search page and return its place records.

    If 2GIS shows a captcha, wait until a person solves it in the open window.
    """
    deadline = time.monotonic() + timeout
    warned = False
    while time.monotonic() < deadline:
        if "captcha" in driver.current_url:
            if not warned:
                print("  Captcha: solve it in the Chrome window, the scraper will continue.")
                warned = True
            deadline = time.monotonic() + 600
        else:
            raw = driver.execute_script(READ_PLACES_JS)
            if raw:
                return json.loads(raw)
        time.sleep(1)
    raise TimeoutError("The search page did not provide listing data in time")


def load_progress(out: Path):
    """Return (ids already saved, last saved page) so a re-run can continue."""
    if not out.exists():
        return set(), 0
    with out.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return {r["id"] for r in rows}, max((int(r["page"]) for r in rows), default=0)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--query", default="кафе")
    ap.add_argument("--city", default="almaty")
    ap.add_argument("--out", type=Path, default=Path("data/cafes_almaty.csv"))
    ap.add_argument("--max-pages", type=int, default=500)
    args = ap.parse_args()

    # imported here so the tests run without a browser
    from selenium import webdriver
    from selenium.common.exceptions import WebDriverException

    seen, last_page = load_progress(args.out)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    base = f"https://2gis.kz/{args.city}/search/{quote(args.query)}"

    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1300,900")
    options.add_argument("--blink-settings=imagesEnabled=false")
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(60)
    try:
        with args.out.open("a", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            if not seen:
                writer.writeheader()
            for page in range(last_page + 1, args.max_pages + 1):
                url = base if page == 1 else f"{base}/page/{page}"
                places = None
                for attempt in range(3):  # a page sometimes hangs; reload it instead of crashing
                    try:
                        driver.get(url)
                        places = read_places(driver)
                        break
                    except (WebDriverException, TimeoutError) as error:
                        print(f"page {page}: attempt {attempt + 1} failed ({type(error).__name__})")
                if places is None:  # a failure is not the end of the results: stop and let a re-run continue here
                    print(f"page {page}: failed 3 times, stopping. Run the script again to continue from this page.")
                    break
                rows = [flatten(p) for p in places]
                new = [r for r in rows if r["id"] and r["id"] not in seen]
                if not new:  # past the last page 2GIS returns nothing new
                    print(f"page {page}: nothing new, stopping")
                    break
                for row in new:
                    row["page"] = page
                    writer.writerow(row)
                    seen.add(row["id"])
                f.flush()
                print(f"page {page}: +{len(new)} (total {len(seen)})")
                time.sleep(random.uniform(2, 4))  # stay polite to the site
    finally:
        driver.quit()
    print(f"Saved {len(seen)} places to {args.out}")


if __name__ == "__main__":
    main()
