# ✈️ AirGraph

**Interactive Visualization and Analysis of Airline Route Networks**

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)
![NetworkX](https://img.shields.io/badge/NetworkX-Graph%20Theory-4C72B0)
![License](https://img.shields.io/badge/License-MIT-green)

A DSE3151 (Graph Visualization) course project, B.Tech CSE (Data Science), Manipal University Jaipur.
AirGraph turns an airline route system into a graph and lets you explore it in a dark, interactive dashboard.

![Overview](screenshots/1_overview.png)

## Highlights

- Models **47 airports and 254 routes (real Air Routes data, 2022)** as an undirected graph (airport = node, route = edge).
- **8-page Streamlit dashboard** with KPI cards, filters, per-airport analysis, shortest-path finder and graph statistics.
- **Interactive world map** (real latitude/longitude, works offline) with route filters, airport highlighting and community colouring.
- **Advanced analysis:** distance-weighted shortest path (Dijkstra), betweenness/closeness centrality, airport-failure simulation, minimum spanning tree and Louvain community detection.
- Implements graph theory live: **degree, isolated and pendent vertices, connected components, density, complement graph, BFS shortest path**.
- Custom dark theme (CSS + Matplotlib styling): node size encodes degree, colours encode node type, path chips show routes.

## 1. Project Description

AirGraph models an airline route system as a graph and lets a user explore
it interactively. Every **airport** is a vertex (node) and every **direct
flight route** is an edge. The app is built with Streamlit, and all graph
computation and drawing is done with NetworkX and Matplotlib.

## 2. Objectives

- Represent a real-world network (airline routes) as a graph.
- Demonstrate core graph-theory concepts: degree, isolated/pendent
  vertices, connected components, density, complement of a graph.
- Apply graph-visualization principles: visual mapping, interaction
  techniques, reducing information overload, and visual analytics.
- Let a user find the shortest path between two airports.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core language |
| Pandas | Reading/cleaning the CSV dataset, building tables |
| NetworkX | Building the graph and all graph algorithms |
| Matplotlib | Charts and network drawings (spring layout) |
| Plotly | Interactive world map |
| Streamlit | The web dashboard / frontend |

No machine learning and no live API calls are used — the dataset is entirely local files
(country outlines for the map are bundled in `data/world_outline.json`, so the map works offline).

## 4. Graph Representation

- **Vertex (Node)** = Airport (identified by its 3-letter airport code, e.g. `DEL`)
- **Edge** = A direct flight route between two airports
- The graph is **undirected** (a route between two airports can be flown
  in either direction). The original pages treat it as **unweighted** (shortest path =
  fewest routes/edges); the Advanced Analysis page adds a **distance weight (km)** to every edge

## 5. Features

| Overview | Network Explorer |
|---|---|
| ![](screenshots/1_overview.png) | ![](screenshots/2_network_explorer.png) |
| **Airport Analysis** | **Shortest Path** |
| ![](screenshots/3_airport_analysis.png) | ![](screenshots/4_shortest_path.png) |
| **Graph Statistics** | **Visualization Concepts** |
| ![](screenshots/5_graph_statistics.png) | ![](screenshots/6_visualization_concepts.png) |
| **World Map** | **Centrality** |
| ![](screenshots/7_world_map.png) | ![](screenshots/8_centrality.png) |
| **Distance Path** | **Airport Failure Simulation** |
| ![](screenshots/10_distance_path.png) | ![](screenshots/9_airport_failure.png) |


1. **Overview** — KPI cards (total airports, total routes, average degree,
   density, busiest airport, isolated/pendent counts) + full network graph.
2. **Network Explorer** — Filter by route type, minimum degree, and toggle
   labels / isolated / pendent / hub-only airports.
3. **Airport Analysis** — Pick any airport and see its details, degree,
   direct connections, and a highlighted local network view.
4. **Shortest Path Finder** — Pick a source and destination airport and
   find the minimum-edge path between them, highlighted on the graph.
5. **Graph Statistics** — Full graph-theory statistics, top-10 most
   connected airports, degree distribution, isolated/pendent lists,
   and an optional complement-graph demo.
6. **World Map** — The network on a real map (wide view or India zoom). Filter by route type,
   highlight one airport's routes, and colour airports by status, airport type or
   detected community (Louvain clustering).
7. **Advanced Analysis** — four tabs:
   - **Distance Path:** Dijkstra on route distances (haversine, km), compared with the
     fewest-routes path (e.g. `TRV → DAC` is 2,231 km via Chennai vs 3,146 km via Mumbai).
   - **Centrality:** rank airports by degree, betweenness or closeness.
   - **Airport Failure:** close any airports and see routes lost, airports cut off,
     number of separate networks and change in average hops, plus a ranking of
     single points of failure.
   - **Minimum Spanning Tree:** the cheapest set of routes (by distance) that keeps
     every reachable airport connected.
8. **Visualization Concepts** — Explains how each syllabus topic maps to
   a feature in the app, including a syllabus mapping table.

## 6. Syllabus Topics Covered

Basic graph definitions, degree of vertices, isolated & pendent
vertices, complement of a graph, visual representation of data,
Gestalt principles, information overload, visual mapping, visual
analytics, interaction techniques, one-dimensional visualization,
two-dimensional visualization, visualization of graphs/networks, and
evaluating visualizations. (See the in-app **Visualization Concepts**
page for the full mapping table.)

## 7. Project Structure

```
AirGraph/
│
├── app.py                     # Main Streamlit application (all pages)
├── build_dataset.py           # One-off script used to generate the CSV dataset
├── data/
│   ├── airports.csv           # 47 airports
│   ├── routes.csv             # 254 routes
│   └── world_outline.json     # Country outlines for the offline map (Natural Earth, public domain)
│
├── modules/
│   ├── __init__.py
│   ├── data_loader.py         # Reads/cleans CSVs with Pandas
│   ├── graph_utils.py         # All NetworkX graph operations
│   ├── visualization.py       # All Matplotlib drawing functions
│   ├── map_view.py            # Plotly world-map drawing (offline)
│   └── style.py               # Dashboard CSS and UI helpers (look only)
│
├── requirements.txt
├── .streamlit/config.toml     # Dark theme
├── LICENSE
├── README.md
├── PROJECT_DOCUMENTATION.md
└── screenshots/
```

## 8. Installation

```bash
pip install -r requirements.txt
```

## 9. How to Run

```bash
streamlit run app.py
```

Then open the local URL Streamlit prints (usually `http://localhost:8501`).

## 10. Example Usage

1. Open the **Overview** page to see the whole network and top-level stats.
2. Go to **Shortest Path**, choose `DEL` as source and `IXZ` as
   destination, click **FIND SHORTEST PATH** — you'll see the path
   `DEL → IXZ` (a direct flight) highlighted; try `HJR` → `AGX` for a longer path (`HJR → VNS → BOM → COK → AGX`) on the graph.
3. Go to **Airport Analysis**, select `GAY` (Gaya) — it shows 0 direct
   connections, demonstrating an isolated vertex.
4. Go to **Graph Statistics** and enable **Show Complement Graph** for
   a small set of hub airports to see the complement-of-a-graph concept.

## Dataset Note

The dataset is **real-world data**: the *Air Routes* dataset (version 0.89, generated August 2022) by Kelvin R. Lawrence
([GitHub](https://github.com/krlawrence/graph/tree/master/sample-data)). It builds on the OpenFlights airport/route data
(also on Kaggle as *Flight Route Database*) and adds later routes, so it is newer than the original 2014 OpenFlights files.
`build_dataset.py` filters its 3,500+ airports and 25,000+ routes down to 47 airports (Indian airports plus 8 major
international gateways) and keeps every real route whose two ends are both in that list (254 routes, treated as
undirected). It is a **2022 snapshot**, not live data, so it illustrates graph analysis and should not be used as a current
airline timetable or for planning real travel. Gaya (`GAY`) shows as an isolated airport because its only routes in the
data go to Bangkok Don Mueang and Paro, which are not among the 47 airports.
Country outlines used by the map come from [Natural Earth](https://www.naturalearthdata.com/) (public domain).

## 11. Future Improvements

- Use flight duration or ticket price as edge weights, not just distance.
- Add a live flight-status or pricing data source.
- Use a newer or live route source (the current dataset is a 2022 snapshot).
- Add an airline-wise filter using airline data from the OpenFlights files.

## 12. Author

**Akul Kalra**, B.Tech CSE (Data Science), Manipal University Jaipur.

Licensed under the [MIT License](LICENSE).
