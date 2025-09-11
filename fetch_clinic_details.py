import os
import csv
import json
from read_selectors import selectors
from selectolax.parser import HTMLParser
from helper_functions import extract_services, fetch_html, create_session

LINKS_DIR = "links"
OUTPUT_FILE = "clinic_details.json"

def get_links_from_csv(csv_path):
    """Opens a CSV file with columns 'name' and 'link', and returns a list of all links."""

    with open(csv_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        return [row.get('Clinic_URL') for row in reader if row.get('Clinic_URL')]

def extract_details_from_html(html: str) -> dict:
    """
    Extracts details from the HTML.
    Returns a dictionary with the extracted details.
    """
    tree = HTMLParser(html)
    details = {}

    clinic_info = tree.css_first(selectors.clinic_info)
    # Clinic name
    details["clinic_name"] = clinic_info.css_first(selectors.clinic_name).text(strip=True) if clinic_info and clinic_info.css_first(selectors.clinic_name) else None
    # Address
    details["address"] = clinic_info.css_first(selectors.address).text(strip=True) if clinic_info and clinic_info.css_first(selectors.address) else None
    # Phone
    details["phone"] = clinic_info.css_first(selectors.phone).text(strip=True) if clinic_info and clinic_info.css_first(selectors.phone) else None
    # Email
    email_node = clinic_info.css_first(selectors.email) if clinic_info else None
    details["email"] = email_node.attributes.get("href") if email_node else None
    # Website
    website_node = clinic_info.css_first(selectors.website) if clinic_info else None
    details["website"] = website_node.attributes.get("href") if website_node else None
    # About
    about_nodes = tree.css(selectors.about_section)
    details["about"] = "\n".join(n.text(strip=True) for n in about_nodes).strip() if about_nodes else None
    # Languages
    lang_nodes = tree.css(selectors.languages_section)
    details["languages"] = [n.text(strip=True) for n in lang_nodes] if lang_nodes else None
    # Specializations
    spec_nodes = tree.css(selectors.specializations_section)
    details["specializations"] = [n.text(strip=True) for n in spec_nodes] if spec_nodes else None
    # Services (using the new function)
    details["services"] = extract_services(tree, selectors)

    return details


if __name__ == "__main__":
    if not os.path.isdir(LINKS_DIR):
        raise SystemExit(f"Folder not found: {LINKS_DIR}")

    csv_files = [os.path.join(LINKS_DIR, f) for f in sorted(os.listdir(LINKS_DIR)) if f.lower().endswith(".csv")]
    if not csv_files:
        raise SystemExit(f"No CSV files found in {LINKS_DIR}")

    all_results = []  # store details

    session = create_session()
    try:
        for csv_path in csv_files:
            print(f"\n➡️ Processing CSV: {csv_path}")
            links = get_links_from_csv(csv_path)
            urls = links[:20]  # first 20 only

            if not urls:
                print("  ⚠️ No URLs found in this file. Skipping.")
                continue

            for url in urls:
                html = fetch_html(session, url)
                if not html:
                    print(f"  ⚠️ Failed to fetch {url}")
                    continue

                details = extract_details_from_html(html)
                details["source_file"] = os.path.basename(csv_path)
                details["url"] = url
                all_results.append(details)

    finally:
        session.close()

    # Save everything to JSON file
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)

    print(f"\n✅ Saved {len(all_results)} clinic details to {OUTPUT_FILE}")