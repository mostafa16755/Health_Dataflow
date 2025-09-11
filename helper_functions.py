import csv
import httpx
from typing import List
from fake_useragent import UserAgent

ua = UserAgent()

def create_session() -> httpx.Client:
    """Creates and returns an HTTP client session with a random User-Agent header."""
    headers = {"User-Agent": ua.random}
    return httpx.Client(headers=headers, timeout=10.0)


def fetch_html(session: httpx.Client, url: str, referer: str="") -> str:
    """Fetch HTML with detailed error handling using a persistent session."""
    headers = {}
    if referer:
        headers["Referer"] = referer
    try:
        response = session.get(url, headers=headers, follow_redirects=True)
        response.raise_for_status()
        return response.text
    
    except httpx.HTTPStatusError as e:
        print(f"HTTP Error {e.response.status_code} while fetching {url}: {e}")
    except httpx.RequestError as e:
        print(f"Request Error while fetching {url}: {e}")
    except Exception as e:
        print(f"Unexpected Error while fetching {url}: {e}")

    return ""

def extract_services(tree, selectors) -> list | None:
    """
    Extracts the list of services from the HTML tree.
    Returns a list of dictionaries with service details or None if no services found.
    """
    services = []

    for panel in tree.css(selectors.services_section):
        name_node = panel.css_first(selectors.service_name)
        price_node = panel.css_first(selectors.service_price)
        desc_node = panel.css_first(selectors.service_description)

        name = name_node.text(strip=True) if name_node else None
        price = price_node.text(strip=True) if price_node else None
        description = desc_node.text(strip=True) if desc_node and desc_node.text(strip=True) else None

        if name or price or description:
            services.append({
                "name": name,
                "price": price,
                "description": description
            })

    return services if services else None

def save_results_to_csv(results: List[List], filename: str, header: List[str]):
    """Save results to CSV file with a given header."""
    if not results:
        print(f"⚠️ No data to save in {filename}")
        return

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(results)

    print(f"✅ Saved {len(results)} records to {filename}")