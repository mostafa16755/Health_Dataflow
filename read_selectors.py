import os
import json
from pathlib import Path
from typing import Any, Optional
from dataclasses import dataclass

def read_data_from_json_file(file_name: str) -> Optional[dict[str, Any]]:
    """
    Reads data from a JSON file and returns it as a dictionary.
    Args:
        file_name (str): Path JSON file to read from.
    Returns: Parsed JSON data as a dictionary, or None if an error occurs.
    """
    file_path = Path(file_name)
    if not file_path.exists():
        print(f"File {file_name} does not exist.")
        return None
    
    with file_path.open(encoding="utf-8") as f:
        return json.load(f)
    
@dataclass
class Selectors:
    clinic_list_container: str
    clinic_link: str
    clinic_name: str
    clinic_namee: str
    clinic_info: str
    address: str
    phone: str
    email: str
    website: str
    about_section: str
    languages_section: str
    specializations_section: str
    services_section: str
    service_name: str
    service_price: str
    service_description: str
    
json_file_path = os.path.join(os.path.dirname(__file__), "s_selectors.json")
data = read_data_from_json_file(json_file_path)
selectors = Selectors = Selectors(**data["selectors"]) 