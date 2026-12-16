import json
import os
import time
from pathlib import Path

import httpx
from dotenv import load_dotenv

URL = "https://world.openfoodfacts.org/api/v2/search"
CATEGORIES = [
    "en:milks",
    "en:cheeses",
    "en:yogurts",
    "en:olive-oils",
    "en:pastas",
    "en:rices",
    "en:canned-tomatoes",
    "en:sodas",
    "en:beers",
    "en:waters",
]
COUNTRIES = ["en:spain", "en:portugal"]
FIELDS = "code,product_name,product_name_es,product_name_pt,brands,quantity"
PAGE_SIZE = 100
PAUSE_SECONDS = 7
RETRY_SECONDS = 30
MAX_ATTEMPTS = 5
OUTPUT = Path("data/raw/")


def main():
    load_dotenv()
    user_agent = os.environ.get("OFF_USER_AGENT")
    if not user_agent:
        raise SystemExit("OFF_USER_AGENT not set; add it to .env")

    OUTPUT.mkdir(parents=True, exist_ok=True)

    with httpx.Client(headers={"User-Agent": user_agent}, timeout=30) as client:
        for category in CATEGORIES:
            for country in COUNTRIES:
                name = f"{category.removeprefix('en:')}_{country.removeprefix('en:')}"
                path = OUTPUT / f"{name}.jsonl"
                if path.exists():
                    print(f"{category} {country}: skipped, {path} exists")
                    continue
                try:
                    products = fetch_with_retry(client, category, country)
                    lines = []
                    for product in products:
                        if not product.get("code"):
                            continue
                        product["_category"] = category
                        lines.append(json.dumps(product, ensure_ascii=False) + "\n")
                    # written only after a successful fetch, so a failed run leaves no half file
                    path.write_text("".join(lines), encoding="utf-8")
                    print(
                        f"{category} {country}: received={len(products)} saved={len(lines)}"
                    )
                    time.sleep(PAUSE_SECONDS)

                except httpx.HTTPStatusError as e:
                    print(e.request.url)
                    raise SystemExit(
                        f"Open Food Facts returned {e.response.status_code}; try again in a few minutes"
                    )
                except httpx.RequestError as e:
                    raise SystemExit(f"Could not reach Open Food Facts: {e}")


def fetch_page(
    client: httpx.Client, category: str, country: str, page: int = 1
) -> list[dict]:
    response = client.get(
        URL,
        params={
            "categories_tags_en": category,
            "countries_tags_en": country,
            "fields": FIELDS,
            "page_size": PAGE_SIZE,
            "page": page,
        },
    )
    response.raise_for_status()
    return response.json().get("products", [])


def fetch_with_retry(client: httpx.Client, category: str, country: str) -> list[dict]:
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            return fetch_page(client, category, country)
        except (httpx.HTTPStatusError, httpx.RequestError) as e:
            reason = type(e).__name__
            if isinstance(e, httpx.HTTPStatusError):
                status = e.response.status_code
                # 4xx other than 429 means a bad request: retrying won't fix it
                if status < 500 and status != 429:
                    raise
                reason = str(status)
            if attempt == MAX_ATTEMPTS:
                raise
            print(
                f"{category} {country}: attempt {attempt}/{MAX_ATTEMPTS} failed ({reason}), "
                f"retrying in {RETRY_SECONDS}s"
            )
            time.sleep(RETRY_SECONDS)


if __name__ == "__main__":
    main()
