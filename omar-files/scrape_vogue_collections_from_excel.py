import os
import re
import time
from pathlib import Path
from urllib.parse import urlparse

import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


# =========================
# CONFIG - EDIT THESE ONLY
# =========================
INPUT_XLSX = os.environ.get(
    "VOGUE_INPUT_XLSX",
    r"D:\Omar\CSUEB - Academics\3rd Semeter - Spring 2026\CAPSTONE\AI_COPY_Temp_CV_Local\vogue_input_urls.xlsx",
)
OUTPUT_XLSX = os.environ.get(
    "VOGUE_OUTPUT_XLSX",
    r"D:\Omar\CSUEB - Academics\3rd Semeter - Spring 2026\CAPSTONE\AI_COPY_Temp_CV_Local\vogue_looks_scraped_output.xlsx",
)
URL_COLUMN = "collection_url"

CHROME_USER_DATA_DIR = os.environ.get(
    "CHROME_USER_DATA_DIR",
    r"D:\Omar\chrome_selenium_profile",
)
CHROME_PROFILE_DIRECTORY = "Default"

PAGE_WAIT_SECONDS = 6
POST_CLICK_WAIT_SECONDS = 5
SCROLL_ROUNDS = 10
TARGET_VOGUE_WIDTH = 2560


def clean_brand_name(slug: str) -> str:
    if not slug:
        return ""
    return " ".join(word.capitalize() for word in slug.replace("-", " ").split())


def parse_vogue_collection_metadata(collection_url: str) -> dict:
    parsed = urlparse(collection_url)
    path_parts = [p for p in parsed.path.split("/") if p]

    season_full = None
    designer_slug = None
    season = None
    year = None

    try:
        fs_idx = path_parts.index("fashion-shows")
        if len(path_parts) > fs_idx + 2:
            season_full_slug = path_parts[fs_idx + 1]
            designer_slug = path_parts[fs_idx + 2]

            season_full = season_full_slug.replace("-", " ").title()

            m = re.match(
                r"(?P<season>spring|fall|resort|pre-fall|pre-spring|menswear|couture)-(?P<year>\d{4})(?:-(?P<rest>.*))?$",
                season_full_slug,
                re.IGNORECASE,
            )

            if m:
                season = m.group("season").replace("-", " ").title()
                year = int(m.group("year"))
                rest = m.group("rest")
                if rest:
                    season_full = f"{season} {year} {rest.replace('-', ' ').title()}"
                else:
                    season_full = f"{season} {year}"

    except ValueError:
        pass

    return {
        "brand_name": clean_brand_name(designer_slug) if designer_slug else "",
        "designer_slug": designer_slug,
        "season": season,
        "year": year,
        "season_full": season_full,
    }


def normalize_vogue_image_url(src: str) -> str:
    if not src:
        return src

    src = src.replace("%2C", ",")

    # Replace width transforms like w_120,c_limit with w_2560,c_limit
    src = re.sub(
        r"w_\d+,c_limit",
        f"w_{TARGET_VOGUE_WIDTH},c_limit",
        src,
        flags=re.IGNORECASE,
    )

    # Fallback for generic master transform segment
    src = re.sub(
        r"/master/[^/]+/",
        f"/master/w_{TARGET_VOGUE_WIDTH},c_limit/",
        src,
        flags=re.IGNORECASE,
    )

    return src


def extract_look_number_from_image_url(image_url: str):
    if not image_url:
        return None

    m = re.search(r"/(\d{5})-[^/]+-credit-gorunway", image_url, re.IGNORECASE)
    if m:
        return int(m.group(1))

    m = re.search(r"/(\d{5})-[^/]+\.(jpg|jpeg|png|webp)(?:\?|$)", image_url, re.IGNORECASE)
    if m:
        return int(m.group(1))

    return None


def is_main_runway_image(src: str) -> bool:
    if not src:
        return False

    s = src.lower()

    if "credit-" not in s:
        return False

    blocked_terms = [
        "details",
        "detail",
        "backstage",
        "beauty",
        "profile",
        "thumb",
        "thumbnail",
        "video",
        "advert",
        "promo",
        "logo",
    ]
    if any(term in s for term in blocked_terms):
        return False

    if not any(ext in s for ext in [".jpg", ".jpeg", ".png", ".webp"]):
        return False

    return True


def is_collection_image(src: str, meta: dict) -> bool:
    season = str(meta.get('season') or '').strip().lower().replace(' ', '-')
    year = meta.get('year')
    if not season or not year:
        return False

    src_lower = src.lower()
    if f'-{season}-{year}' not in src_lower or 'credit-' not in src_lower:
        return False

    # Prevent cross-collection assets that Vogue may preload in the same page source.
    designer_slug = str(meta.get('designer_slug') or '').strip().lower()
    designer_slugs = [designer_slug]
    if designer_slug == 'burberry-prorsum':
        designer_slugs.append('burberry')
    if designer_slugs and not any(f'-{slug}-' in src_lower for slug in designer_slugs if slug):
        return False
    return True


def setup_driver():
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument(f"--user-data-dir={CHROME_USER_DATA_DIR}")
    options.add_argument(f"--profile-directory={CHROME_PROFILE_DIRECTORY}")
    # Let Chrome choose an available debugging port; a fixed port can collide
    # with another Chrome process and cause immediate tab/session crashes.
    options.add_argument("--remote-debugging-port=0")
    options.add_argument("--no-first-run")
    options.add_argument("--no-default-browser-check")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-background-networking")
    options.add_argument("--disable-features=RendererCodeIntegrity")

    # Prefer a cached driver so scraping can resume when webdriver-manager's
    # external version lookup is unavailable. Fall back to webdriver-manager
    # for machines without a cached driver.
    cached_root = Path.home() / ".wdm" / "drivers" / "chromedriver" / "win64"
    cached_drivers = sorted(cached_root.glob("*/chromedriver-win32/chromedriver.exe"))
    driver_path = cached_drivers[-1] if cached_drivers else None
    service = Service(str(driver_path)) if driver_path else Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=options)


def extract_asset_urls_from_page_source(page_source: str):
    if not page_source:
        return []

    pattern = r"https://assets\.vogue\.com/photos/[^\"'\\\s>]+"
    matches = re.findall(pattern, page_source, flags=re.IGNORECASE)

    seen = set()
    out = []
    for m in matches:
        if m not in seen:
            seen.add(m)
            out.append(m)

    return out


def click_first_runway_view_all(driver):
    """
    Click the first 'View all' on the main show page.
    Vogue show pages list runway looks first, then Details/Beauty later,
    so the first 'View all' corresponds to the runway section.
    """
    wait = WebDriverWait(driver, 15)

    # Wait until at least one 'View all' is present
    wait.until(
        EC.presence_of_element_located(
            (By.XPATH, "//*[self::a or self::button][normalize-space()='View all']")
        )
    )

    elems = driver.find_elements(
        By.XPATH,
        "//*[self::a or self::button][normalize-space()='View all']"
    )

    if not elems:
        raise RuntimeError("No 'View all' element found on the show page.")

    first = elems[0]
    href_before = driver.current_url

    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", first)
    time.sleep(1)
    driver.execute_script("arguments[0].click();", first)

    # Wait for either URL change, or more runway assets to appear, or a stable page load
    time.sleep(POST_CLICK_WAIT_SECONDS)

    # Additional scrolling to force full-load in the collection view
    for _ in range(SCROLL_ROUNDS):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1.2)

    return href_before, driver.current_url


def scrape_collection(driver, collection_url: str):
    meta = parse_vogue_collection_metadata(collection_url)

    print(f"\n[COLLECTION] {collection_url}")
    print(
        f"  brand={meta['brand_name']}, season={meta['season']}, "
        f"year={meta['year']}, designer_slug={meta['designer_slug']}"
    )

    driver.get(collection_url)
    time.sleep(PAGE_WAIT_SECONDS)

    print("Current URL:", driver.current_url)
    print("Page title:", driver.title)
    if "page not found" in driver.title.casefold():
        raise ValueError(f"Vogue collection page not found: {collection_url}")

    if "/slideshow/collection" in collection_url.lower():
        before_url, after_url = driver.current_url, driver.current_url
    else:
        before_url, after_url = click_first_runway_view_all(driver)
        print("After clicking View all:", after_url)

    page_source = driver.page_source
    raw_urls = extract_asset_urls_from_page_source(page_source)
    print(f"Found {len(raw_urls)} raw asset URLs in page source")

    filtered_rows = []
    for src in raw_urls:
        if not is_main_runway_image(src):
            continue
        if not is_collection_image(src, meta):
            continue

        hi_res_src = normalize_vogue_image_url(src)
        look_number = extract_look_number_from_image_url(hi_res_src)

        if look_number is None:
            continue

        filtered_rows.append(
            {
                "collection_url": collection_url,
                "look_page": after_url if after_url else None,
                "look_number": look_number,
                "image_url_scraped": src,
                "image_url_orig": hi_res_src,
                "alt_text": None,
                "brand_name": meta["brand_name"],
                "designer_slug": meta["designer_slug"],
                "season": meta["season"],
                "year": meta["year"],
                "season_full": meta["season_full"],
                "error": None,
            }
        )

    out_df = pd.DataFrame(filtered_rows)

    if out_df.empty:
        print("Filtered to 0 main runway image URLs")
        return []

    out_df = out_df.drop_duplicates(
        subset=["collection_url", "look_number"],
        keep="first",
    )

    out_df = out_df.sort_values(by=["look_number"])

    print(f"Final kept looks: {len(out_df)}")
    return out_df.to_dict(orient="records")


def main():
    df = pd.read_excel(INPUT_XLSX)

    if URL_COLUMN not in df.columns:
        raise ValueError(f"Column '{URL_COLUMN}' not found in {INPUT_XLSX}")

    collection_urls = (
        df[URL_COLUMN]
        .dropna()
        .astype(str)
        .str.strip()
        .tolist()
    )

    # Expect main show pages only
    collection_urls = [
        u for u in collection_urls
        if "/fashion-shows/" in u and "/slideshow/collection" not in u
    ]

    if not collection_urls:
        raise ValueError(
            f"No valid main show URLs found in column '{URL_COLUMN}'. "
            f"Use URLs like https://www.vogue.com/fashion-shows/spring-2025-ready-to-wear/chanel"
        )

    driver = setup_driver()
    all_rows = []

    try:
        for collection_url in collection_urls:
            try:
                rows = scrape_collection(driver, collection_url)
                all_rows.extend(rows)
            except Exception as exc:
                meta = parse_vogue_collection_metadata(collection_url)
                all_rows.append(
                    {
                        "collection_url": collection_url,
                        "look_page": None,
                        "look_number": None,
                        "image_url_scraped": None,
                        "image_url_orig": None,
                        "alt_text": None,
                        "brand_name": meta["brand_name"],
                        "designer_slug": meta["designer_slug"],
                        "season": meta["season"],
                        "year": meta["year"],
                        "season_full": meta["season_full"],
                        "error": str(exc),
                    }
                )
                print(f"[ERR] collection failed: {exc}")
    finally:
        driver.quit()

    out_df = pd.DataFrame(all_rows)

    if out_df.empty:
        print("No rows scraped.")
        out_df.to_excel(OUTPUT_XLSX, index=False)
        print(f"Saved empty output to: {OUTPUT_XLSX}")
        return

    out_df = out_df[out_df["image_url_orig"].notna()].copy()

    out_df = out_df.drop_duplicates(
        subset=["collection_url", "look_number"],
        keep="first",
    )

    out_df = out_df.sort_values(
        by=["brand_name", "year", "season", "look_number"],
        na_position="last",
    )

    out_df.to_excel(OUTPUT_XLSX, index=False)
    print(f"\nSaved output to: {OUTPUT_XLSX}")
    print(f"Total rows saved: {len(out_df)}")


if __name__ == "__main__":
    main()
