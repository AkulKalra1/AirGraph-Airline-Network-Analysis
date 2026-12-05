"""
build_dataset.py
-----------------
One-off script used to GENERATE the dataset files
(data/airports.csv and data/routes.csv) for the AirGraph project.

DATA SOURCE (real-world data):
    "Air Routes" dataset (version 0.89, generated 2022-08-29)
    by Kelvin R. Lawrence  ->  https://github.com/krlawrence/graph/tree/master/sample-data
    It is built on top of the OpenFlights airport/route data (also on Kaggle) with
    later additions and corrections, so it is newer than the original 2014 OpenFlights files.

This script is NOT part of the running Streamlit app. It only filters the big real
dataset (3,500+ airports, 25,000+ routes) down to the airports we want to show, and
writes the same two CSV files the app already reads.

Usage:
    python build_dataset.py
(If the two Air Routes files are not in a folder called raw_data/, they are
downloaded automatically.)
"""

import csv
import os
import urllib.request

import pandas as pd

RAW_DIR = "raw_data"
BASE_URL = "https://raw.githubusercontent.com/krlawrence/graph/master/sample-data/"
FILES = ["air-routes-latest-nodes.csv", "air-routes-latest-edges.csv"]

# ---------------------------------------------------------------
# 0. Get the raw Air Routes files
# ---------------------------------------------------------------
os.makedirs(RAW_DIR, exist_ok=True)
for fname in FILES:
    path = os.path.join(RAW_DIR, fname)
    if not os.path.exists(path):
        print(f"Downloading {fname} ...")
        urllib.request.urlretrieve(BASE_URL + fname, path)

nodes = pd.read_csv(os.path.join(RAW_DIR, FILES[0]), low_memory=False)
edges_raw = pd.read_csv(os.path.join(RAW_DIR, FILES[1]))

airports_raw = nodes[nodes["~label"] == "airport"].rename(columns={
    "~id": "id", "code:string": "code", "desc:string": "name", "city:string": "city",
    "country:string": "country_code", "lat:double": "lat", "lon:double": "lon",
})
airports_raw = airports_raw[["id", "code", "name", "city", "country_code", "lat", "lon"]]
id_to_code = dict(zip(airports_raw["id"], airports_raw["code"]))
country_code_of = dict(zip(airports_raw["code"], airports_raw["country_code"]))

# The dataset stores 2-letter country codes; these are the ones we need, as full names
COUNTRY_NAMES = {
    "IN": "India", "AE": "United Arab Emirates", "SG": "Singapore", "UK": "United Kingdom",
    "US": "United States", "TH": "Thailand", "NP": "Nepal", "BD": "Bangladesh", "LK": "Sri Lanka",
}

route_rows = edges_raw[edges_raw["~label"] == "route"]
all_pairs = {
    tuple(sorted((id_to_code[a], id_to_code[b])))
    for a, b in zip(route_rows["~from"], route_rows["~to"])
    if a in id_to_code and b in id_to_code and a != b
}

# ---------------------------------------------------------------
# 1. WHICH AIRPORTS TO SHOW
# ---------------------------------------------------------------
# Indian airports + 8 big international gateways (same list as before), with
# Shimla (SLV) swapped for Gaya (GAY) because SLV is not in this newer dataset.
# AGX, HJR, TIR and GAY are small real airports that are pendent / isolated
# inside this selection (GAY's only routes go to DMK and PBH, which are not in the list).
selected_codes = [
    # 6 big hubs
    "DEL", "BOM", "BLR", "MAA", "CCU", "HYD",
    # mid-size / smaller Indian airports
    "AMD", "PNQ", "GOI", "COK", "JAI", "LKO", "IXC", "PAT", "GAU", "IXR",
    "VNS", "IDR", "NAG", "TRV", "BBI", "RPR", "IXB", "IXM", "VTZ", "IXA",
    "IXJ", "SXR", "IXL", "ATQ", "UDR", "DED", "IXZ", "STV", "BHO",
    # international gateways
    "DXB", "SIN", "LHR", "JFK", "BKK", "KTM", "DAC", "CMB",
    # small real airports (naturally pendent / isolated in the data)
    "AGX", "HJR", "TIR", "GAY",
]

# ---------------------------------------------------------------
# 2. AIRPORTS  ->  data/airports.csv
# ---------------------------------------------------------------
ap = airports_raw.drop_duplicates("code").set_index("code")

# An airport is "International" if, in the FULL real routes data, it has at least
# one route to an airport in another country; otherwise "Domestic".
intl_airports = set()
for a, b in all_pairs:
    if country_code_of[a] != country_code_of[b]:
        intl_airports.update([a, b])

CITY_FIXES = {"Naqpur": "Nagpur"}   # typo in the source data


def clean_name(name, city):
    """Drop a leading 'City, ' or 'City / ' from the airport name (e.g. 'Mumbai, Chhatrapati ...')."""
    for sep in (", ", " / "):
        if name.startswith(city + sep):
            return name[len(city) + len(sep):]
    return name


airport_rows = []
for code in selected_codes:
    r = ap.loc[code]
    city = CITY_FIXES.get(r["city"], r["city"])
    airport_rows.append((
        code, clean_name(r["name"], city), city,
        COUNTRY_NAMES.get(r["country_code"], r["country_code"]),
        round(float(r["lat"]), 4), round(float(r["lon"]), 4),
        "International" if code in intl_airports else "Domestic",
    ))

with open("data/airports.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["airport_code", "airport_name", "city", "country",
                     "latitude", "longitude", "airport_type"])
    writer.writerows(airport_rows)

# ---------------------------------------------------------------
# 3. ROUTES  ->  data/routes.csv
# ---------------------------------------------------------------
# Keep only real routes whose BOTH ends are in our airport list.
# Routes are treated as undirected: DEL->BOM and BOM->DEL are one edge.
sel = set(selected_codes)
edges = sorted(p for p in all_pairs if p[0] in sel and p[1] in sel)


def route_type_for(a, b):
    """Domestic if both airports are in India, otherwise International."""
    return "Domestic" if country_code_of[a] == "IN" and country_code_of[b] == "IN" \
        else "International"


with open("data/routes.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["source", "destination", "route_type"])
    for a, b in edges:
        writer.writerow([a, b, route_type_for(a, b)])

print(f"Airports written: {len(airport_rows)}")
print(f"Routes written:   {len(edges)}")
