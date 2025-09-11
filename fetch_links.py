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

    clinics_container = tree.css_first(selectors.clinic_list_container)
    clinics_elements = clinics_container.css(selectors.clinic_namee) 

    for clinic in clinics_elements:
        clinic_name = clinic.text()
        clinic_url = clinic.attributes.get("href", "")

        results.append([clinic_name, clinic_url])
    
    return results 


def scrape_section(section: str, url: str, start_page=1):
    """ Scrape a single section (section name + url template with {page}) and return rows """
    session = create_session()
    results: list[list[str]] = []
    page = start_page

    print(f"⏳ Starting to fetch links from section: {section}")

    try:
        while True:
            print(f"⏳ Fetching page {page}...")
            html = fetch_html(session, url.format(page=page))
            if not html:
                break

            data = extract_links(html)
            if not data:
                break

            results.extend(data)
            page += 1
            time.sleep(random.uniform(3, 7))
    finally:
        session.close()

    return results


if __name__ == "__main__":
    website_sections = {
        "Ordinacija": "https://poliklinike.rs/kategorija/ordinacija/page/{page}/",
        "Poliklinika": "https://poliklinike.rs/kategorija/poliklinika/page/{page}/",
        "Apoteke": "https://poliklinike.rs/kategorija/apoteke/page/{page}/",
    }

    header = ["Clinic_Name", "Clinic_URL"]

    for section, url in website_sections.items():
        results = scrape_section(section, url)
        filename = os.path.join(OUTPUT_DIR, f"{section.lower()}_links.csv")
        save_results_to_csv(results, filename, header)
        print(f"✅ {section}: Extracted {len(results)} links. Saved to {filename}")