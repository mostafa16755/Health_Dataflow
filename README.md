# 🏥 Health Dataflow
A Python web scraper for extracting Clinic, Pharmacies, and Polyclinic (multi-specialty clinic) from poliklinike.rs
The scraper collects:
- Element names and links (from category pages)
- Element details (address, phone, email, website, about, languages, specializations, services)
  (Element is Clinic, Pharmacies and Polyclinic)
- Results are stored in CSV and JSON formats.

## ⚙️ Installation
1. Clone this repository:
  git clone https://github.com/mostafa16755/Health_Dataflow.git
  cd clinic-scraper

3. Create a virtual environment and install dependencies:
  python -m venv venv
  source venv/bin/activate or venv\Scripts\activate in windows
  pip install -r requirements.txt

### Requirements
- httpx – for HTTP requests
- fake-useragent – for random User-Agent headers
- selectolax – for fast HTML parsing
- dataclasses (builtin in Python 3.7+)

## 🚀 Usage
1. Extract Links
  python fetch_links.py

- Scrapes categories (Ordinacija, Poliklinika, Apoteke)
- Saves results into links/{section}_links.csv

CSV format:
Clinic_Name        Clinic_URL
Example Clinic	    https://...

2. Extract Clinic Details
  python fetch_details.py
- Reads URLs from links/*.csv
- Visits each clinic page and extracts structured details
- Saves results into clinic_details.json


## 🛠 How It Works
- Selectors
  Stored in s_selectors.json
  Loaded into a Selectors dataclass in read_selectors.py

- Helper Functions (helper_functions.py)
  create_session() → Persistent HTTP session with random User-Agent
  fetch_html() → Fetches HTML with error handling
  extract_services() → Extracts structured services (name, price, description)
  save_results_to_csv() → Saves list data to CSV
  
- Fetch Elements Links (fetch_links.py)
  Iterates over paginated Website Sections URLs
  Extracts element name + URL
  Saves into CSV files
  
- Fetch Details (fetch_details.py)
  Reads elements URLs from CSVs
  Visits each element page
  Extracts details (info(clinic_name, website, email, address), about, languages, specializations, services)
  Saves all results into JSON

