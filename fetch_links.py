import os
import time
import random
from read_selectors import selectors
from selectolax.parser import HTMLParser
from helper_functions import fetch_html, create_session, save_results_to_csv

OUTPUT_DIR = "links"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def extract_links(html: str) -> list[list[str]]:
    """Extract all clinic names and links from the page."""
    tree = HTMLParser(html)
    results = []

    links = tree.css(selectors.clinic_namee) 
    for link in links:
        clink_name = link.text(strip=True)
        clink_link = link.attributes.get("href", "")
        results.append([clink_name, clink_link])

    return results


def scrape_all_categories(max_pages: int = 100):
    """Scrape ordinacija, poliklinika, and apoteke with session rotation."""
    categories = {
        "poliklinika": "https://poliklinike.rs/kategorija/poliklinika/",
        "ordinacija": "https://poliklinike.rs/kategorija/ordinacija/page/{page}/",
        "apoteke": "https://poliklinike.rs/kategorija/apoteke/page/{page}/",
    }

    for category, url_template in categories.items():
        print(f"\n=== Scraping category: {category} ===")
        results = []
        session = None

        # Decide how many pages to scrape
        total_pages = max_pages if "{page}" in url_template else 1

        for page_num in range(1, total_pages + 1):
            # rotate session every 50 requests (or at the start)
            if page_num == 1 or page_num % 50 == 0:
                if session:
                    session.close()
                session = create_session()
                print(f"[INFO] New session started for {category}, page {page_num}")

            url = url_template.format(page=page_num) if "{page}" in url_template else url_template
            print(f"Scraping page {page_num} -> {url}")

            # ✅ pass session here
            html = fetch_html(session, url)
            if not html:
                continue

            articles = extract_links(html)
            if not articles:
                print(f"No articles found on page {page_num}, stopping.")
                break

            results.extend(articles)
            time.sleep(random.uniform(5, 21))  

        file_path = os.path.join(OUTPUT_DIR, f"{category}.csv")
        save_results_to_csv(results, file_path, header=["Name", "URL"])

        if session:
            session.close()

if __name__ == "__main__":
    scrape_all_categories()