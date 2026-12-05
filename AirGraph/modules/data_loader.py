"""
data_loader.py
---------------
Simple functions for loading the airline dataset (CSV files) using Pandas.

Nothing in this file is hard-coded. Every value that ends up on the
Streamlit dashboard is computed from these two CSV files:
    data/airports.csv
    data/routes.csv
"""

import os
import pandas as pd

# Folder where this file lives -> used to build safe, relative paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AIRPORTS_CSV = os.path.join(BASE_DIR, "data", "airports.csv")
ROUTES_CSV = os.path.join(BASE_DIR, "data", "routes.csv")


def load_airports():
    """
    Reads data/airports.csv into a Pandas DataFrame.

    Returns:
        pandas.DataFrame with columns:
        airport_code, airport_name, city, country,
        latitude, longitude, airport_type
    """
    if not os.path.exists(AIRPORTS_CSV):
        raise FileNotFoundError(
            f"Could not find airports.csv at {AIRPORTS_CSV}. "
            "Make sure the data/ folder is in the same place as app.py."
        )
    df = pd.read_csv(AIRPORTS_CSV)
    # Basic cleaning: remove extra spaces from text columns
    text_cols = ["airport_code", "airport_name", "city", "country", "airport_type"]
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()
    return df


def load_routes():
    """
    Reads data/routes.csv into a Pandas DataFrame.

    Returns:
        pandas.DataFrame with columns:
        source, destination, route_type
    """
    if not os.path.exists(ROUTES_CSV):
        raise FileNotFoundError(
            f"Could not find routes.csv at {ROUTES_CSV}. "
            "Make sure the data/ folder is in the same place as app.py."
        )
    df = pd.read_csv(ROUTES_CSV)
    for col in ["source", "destination", "route_type"]:
        df[col] = df[col].astype(str).str.strip()
    return df


def get_airport_label(airports_df, airport_code):
    """
    Builds a human-friendly label for a dropdown, e.g.:
    'DEL - Indira Gandhi International (Delhi)'
    """
    row = airports_df[airports_df["airport_code"] == airport_code]
    if row.empty:
        return airport_code
    row = row.iloc[0]
    return f"{row['airport_code']} - {row['airport_name']} ({row['city']})"


def build_code_to_label_map(airports_df):
    """
    Returns a dictionary { airport_code: friendly_label } for use in
    Streamlit selectboxes.
    """
    mapping = {}
    for _, row in airports_df.iterrows():
        mapping[row["airport_code"]] = (
            f"{row['airport_code']} - {row['airport_name']} ({row['city']})"
        )
    return mapping
