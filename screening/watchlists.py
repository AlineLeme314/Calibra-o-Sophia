import pandas as pd
import requests
import io
import streamlit as st

# OFAC SDN List URL
OFAC_SDN_URL = "https://sanctionslistservice.ofac.treas.gov/api/publicationpreview/exports/sdn.csv"

@st.cache_data(ttl=3600)
def download_ofac_sdn():
    """Download and parse the OFAC SDN list."""
    try:
        response = requests.get(OFAC_SDN_URL)
        response.raise_for_status()

        # OFAC CSV doesn't have headers. Based on our verification:
        # 0: UID, 1: Name, 2: Type, 3: Program, 11: Info
        df = pd.read_csv(io.StringIO(response.text), header=None)

        # Select and rename relevant columns
        df = df[[0, 1, 2, 3, 11]]
        df.columns = ['uid', 'name', 'type', 'program', 'info']

        # Clean up "-0-" values which represent nulls in OFAC data
        df = df.replace("-0- ", None).replace("-0-", None)

        return df
    except Exception as e:
        st.error(f"Error downloading OFAC SDN list: {e}")
        return pd.DataFrame(columns=['uid', 'name', 'type', 'program', 'info'])

@st.cache_data(ttl=3600)
def get_pep_data():
    """
    Get Brazilian PEP (Politically Exposed Persons) data.
    Using mock data as a direct CSV link is not reliably available via search.
    """
    mock_pep = [
        {"cpf": "000.000.000-01", "name": "LUIZ INACIO LULA DA SILVA", "role": "Presidente da República", "org": "Presidência da República"},
        {"cpf": "000.000.000-02", "name": "GERALDO JOSE RODRIGUES ALCKMIN FILHO", "role": "Vice-Presidente da República", "org": "Presidência da República"},
        {"cpf": "111.111.111-11", "name": "JOÃO SILVA PEP", "role": "Deputado Federal", "org": "Câmara dos Deputados"},
        {"cpf": "222.222.222-22", "name": "MARIA SOUZA PEP", "role": "Senadora", "org": "Senado Federal"},
    ]
    return pd.DataFrame(mock_pep)

def check_cadin(identifier):
    """
    Simulate CADIN (Inadimplentes) verification.
    In a real scenario, this might involve a database lookup or an API call.
    """
    # Mock CADIN dataset
    blacklisted_cpfs = ["123.456.789-00", "987.654.321-99", "111.222.333-44"]

    clean_id = str(identifier).strip()
    if clean_id in blacklisted_cpfs:
        return {"status": "RESTRICTED", "reason": "Registered in CADIN (Mock Data)"}
    return {"status": "CLEAR", "reason": "Not found in CADIN (Mock Data)"}

import json
import os
from pathlib import Path

WATCHLIST_FILE = Path("data/local_watchlist.json")

def load_local_watchlist():
    """Load the local watchlist from a JSON file."""
    if not WATCHLIST_FILE.exists():
        return pd.DataFrame(columns=['name', 'identifier', 'category', 'notes'])
    try:
        with open(WATCHLIST_FILE, 'r') as f:
            data = json.load(f)
            return pd.DataFrame(data)
    except Exception as e:
        st.error(f"Error loading local watchlist: {e}")
        return pd.DataFrame(columns=['name', 'identifier', 'category', 'notes'])

def save_local_watchlist(df):
    """Save the local watchlist to a JSON file."""
    try:
        os.makedirs(WATCHLIST_FILE.parent, exist_ok=True)
        df.to_json(WATCHLIST_FILE, orient='records', indent=4)
        return True
    except Exception as e:
        st.error(f"Error saving local watchlist: {e}")
        return False

def add_to_watchlist(name, identifier, category, notes):
    """Add a new entry to the local watchlist."""
    df = load_local_watchlist()
    new_entry = {
        "name": name.strip().upper(),
        "identifier": identifier.strip(),
        "category": category,
        "notes": notes
    }
    # Avoid duplicates based on name and identifier
    if not ((df['name'] == new_entry['name']) & (df['identifier'] == new_entry['identifier'])).any():
        df = pd.concat([df, pd.DataFrame([new_entry])], ignore_index=True)
        return save_local_watchlist(df)
    return False

def remove_from_watchlist(index):
    """Remove an entry from the local watchlist by index."""
    df = load_local_watchlist()
    if 0 <= index < len(df):
        df = df.drop(index).reset_index(drop=True)
        return save_local_watchlist(df)
    return False
