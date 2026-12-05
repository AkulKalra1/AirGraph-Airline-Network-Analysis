# PROJECT DOCUMENTATION

## AirGraph: Interactive Visualization and Analysis of Airline Route Networks

**Course:** DSE3151 — Graph Visualization
**Programme:** B.Tech CSE (Data Science), V Semester
**Institution:** Manipal University Jaipur

---

## 1. Abstract

AirGraph is an interactive Streamlit dashboard that models an airline
route system as a graph, where airports are vertices and direct flight
routes are edges. The application uses NetworkX for all graph
computations (degree, isolated/pendent vertices, connected components,
density, shortest path, complement) and Matplotlib for all visual
output, rendered inside Streamlit. The project demonstrates how
fundamental graph-theory concepts and graph-visualization principles
(visual mapping, interaction techniques, information overload, Gestalt
principles, visual analytics) can be applied to a real-world network.

## 2. Introduction

Airline networks are a natural, intuitive example of a graph: airports
are distinct locations (vertices) and flight routes directly connect
pairs of them (edges). Understanding such a network — which airports
are major hubs, which are poorly connected, and how to travel between
two airports with the fewest connecting flights — is a practical
graph-visualization problem. AirGraph builds a small but realistic
airline network dataset and lets a user explore it visually and
interactively.

## 3. Problem Statement

Raw tabular flight-route data (a list of source/destination pairs) is
hard for a human to interpret directly. The relationships between
airports — which ones are hubs, which are isolated, and how airports
connect to each other — are not obvious from a spreadsheet. AirGraph
addresses this by turning the tabular data into a graph and visualizing
it, so structural patterns become visible at a glance.

## 4. Objectives

1. Represent an airline route network as a graph using NetworkX.
2. Visualize the network using NetworkX + Matplotlib inside a Streamlit
   dashboard.
3. Calculate and display core graph-theory properties (degree,
   isolated/pendent vertices, density, connected components).
4. Provide interactive features: filtering, airport-level analysis,
   and a shortest-path finder.
5. Explicitly connect each feature back to the DSE3151 syllabus.

## 5. Dataset Description

Two CSV files make up the dataset (real data from the "Air Routes" dataset, version 0.89, August 2022, by
Kelvin R. Lawrence, which builds on OpenFlights / Kaggle's "Flight Route Database"; filtered by the included
`build_dataset.py` script, so it is reproducible):

- **`data/airports.csv`** (47 rows) — columns: `airport_code`,
  `airport_name`, `city`, `country`, `latitude`, `longitude`,
  `airport_type` (Domestic / International).
- **`data/routes.csv`** (254 rows) — columns: `source`, `destination`,
  `route_type` (Domestic / International).

The dataset mainly contains Indian domestic airports (major hubs like
Delhi, Mumbai, Bengaluru, Chennai, Kolkata, Hyderabad, plus mid-size
airports) along with a handful of international gateway airports
(Dubai, Singapore, London, New York, Bangkok, Kathmandu, Dhaka,
Colombo). The routes are real (Air Routes, 2022 snapshot): only routes whose two airports are both in this list are kept,
and `airport_type` / `route_type` are derived from the real country of each airport. Because it is real data:

- A few hub airports have a high degree (Delhi 40, Mumbai 35, Kolkata 31, Hyderabad 29, Bengaluru 25).
- Many mid-size airports have a moderate degree.
- One airport (Gaya, `GAY`) has **zero** routes inside this selection (its only routes go to
  Bangkok Don Mueang and Paro, which are not in the list), making it an isolated vertex.
- Three small airports (Agatti `AGX`, Khajuraho `HJR`, Tirupati `TIR`) have
  **exactly one** route, making them pendent vertices.

All dashboard statistics are computed dynamically from these CSV files
at runtime — no numbers are hard-coded in the application code.

## 6. Graph Model

- **Type:** Undirected graph. Unweighted for the original pages; each edge also carries a
  `distance_km` weight (haversine distance) used by the Advanced Analysis page.
- **Vertex:** An airport, identified by its airport code.
- **Edge:** A direct route between two airports (if a route exists
  from A to B, travel is assumed possible in both directions).
- **Vertex attributes:** name, city, country, latitude, longitude,
  airport type.
- **Edge attributes:** route type (Domestic / International) and distance in km.

This is a simple, finite graph — every airport and route is fixed and
enumerable from the CSV files (as opposed to an infinite graph, which
is discussed conceptually on the Visualization Concepts page).

## 7. Methodology

1. **Data loading (`modules/data_loader.py`)** — Pandas reads and
   lightly cleans the two CSV files.
2. **Graph construction (`modules/graph_utils.py`)** — A NetworkX
   `Graph` object is built: every airport becomes a node (even with
   zero edges, so isolated airports are still represented), and every
   route becomes an edge.
3. **Graph analysis (`modules/graph_utils.py`)** — Functions compute
   degree, isolated/pendent vertices, density, connected components,
   the most-connected airport, shortest paths, and the graph
   complement — all using NetworkX's built-in algorithms.
4. **Visualization (`modules/visualization.py`)** — `spring_layout`
   from NetworkX computes 2D node positions; Matplotlib draws nodes
   (sized by degree), edges, and labels.
5. **Dashboard (`app.py`)** — Streamlit arranges the above into six
   pages, with sidebar controls for filtering and selection.

## 8. System Architecture

```
data/*.csv  --> data_loader.py  --> Pandas DataFrames
                                          |
                                          v
                                graph_utils.py (NetworkX)
                                          |
                                          v
                  visualization.py (Matplotlib)   map_view.py (Plotly map)
                                          |
                                          v
                                     app.py (Streamlit UI)
```

Each module has a single, clear responsibility, which keeps the code
easy to read, test, and explain during a viva.

## 9. Modules

| Module | Responsibility |
|---|---|
| `data_loader.py` | Load and clean the CSV dataset with Pandas |
| `graph_utils.py` | All NetworkX graph operations (degree, isolated/pendent vertices, density, shortest path, complement, filtering) |
| `visualization.py` | All Matplotlib drawing functions (network diagrams, bar charts, degree distribution, complement graph) |
| `map_view.py` | Plotly world-map drawing (real coordinates, great-circle arcs, offline country outlines) |
| `app.py` | Streamlit dashboard — eight pages that call the modules above |

## 10. Algorithms Used

- **Degree calculation** — `NetworkX Graph.degree()`.
- **Isolated / pendent vertex detection** — direct check on degree
  (`== 0` and `== 1` respectively); simple enough to compute directly
  rather than via a separate algorithm, per the syllabus definition.
- **Shortest path** — `networkx.shortest_path()`, which internally uses
  a breadth-first search for unweighted graphs, returning the path
  with the fewest edges.
- **Network density** — `networkx.density()`.
- **Connected components** — `networkx.number_connected_components()`.
- **Graph complement** — `networkx.complement()`.
- **Haversine distance** — great-circle distance (km) between two latitude/longitude points, stored as an edge weight.
- **Dijkstra shortest path** — `networkx.dijkstra_path()` with `weight="distance_km"`.
- **Centrality** — degree, `betweenness_centrality()` and `closeness_centrality()`.
- **Airport failure simulation** — remove nodes, then compare connected components, size of the main network and average shortest-path length before and after; repeating this for every airport gives a criticality ranking (single points of failure).
- **Minimum spanning tree** — `networkx.minimum_spanning_tree()` on distance weights (a forest if the graph is disconnected).
- **Community detection** — `networkx.community.louvain_communities()`.

No machine learning is used. All algorithms are standard NetworkX functions, except the haversine
distance and the failure simulation, which are short functions written for this project.

## 11. Visualization Techniques

- **Visual mapping:** node size ∝ degree; node color encodes role
  (highlighted / isolated / pendent / normal); edge color/width
  highlights the shortest path.
- **2D layout:** `spring_layout` (a force-directed layout) is used
  throughout for readability and to naturally group well-connected
  clusters (Gestalt "proximity").
- **1D visualization:** the degree-distribution bar chart visualizes a
  single variable (degree) across all airports.
- **Interaction techniques:** dropdowns, sliders, checkboxes and a
  button drive every page — filtering, selection, and path-finding are
  all interactive rather than static.

## 12. Results

- The full network contains **47 airports** and **254 direct routes**.
- The busiest hub (highest degree) and overall network density are
  computed live and shown on the Overview and Graph Statistics pages.
- Exactly **1 isolated airport** (Gaya, `GAY`) and **3 pendent
  airports** (`AGX`, `HJR`, `TIR`) are correctly detected and highlighted.
- The Shortest Path Finder correctly returns a minimum-edge path (e.g.
  `HJR → VNS → BOM → COK → AGX`) or a friendly "no route exists" message for
  disconnected airports (e.g. anything to `GAY`), without crashing.
- Filtering by route type / minimum degree correctly reduces the graph
  shown, demonstrating information-overload reduction.

## 13. Syllabus Mapping

| Syllabus Topic | How AirGraph Implements It |
|---|---|
| Basic Graph Definitions | Airports as vertices, routes as edges |
| Finite Graphs | The dataset is a fixed, enumerable set of 47 airports and 254 routes |
| Degree of Vertices | `G.degree(airport_code)` via NetworkX |
| Isolated Vertices | Airports with degree 0 (e.g. `GAY`) |
| Pendent Vertices | Airports with degree 1 (e.g. `AGX`, `HJR`, `TIR`) |
| Complement of a Graph | Optional complement-graph feature on the Graph Statistics page |
| Visual Representation of Data | The entire dashboard — graphs, bar charts, tables |
| Gestalt Principles | Proximity (spring layout), similarity (consistent color coding), grouping (highlighted neighborhoods) |
| Information Overload | Filters, label toggles, and hub-only view on Network Explorer |
| Visualization Reference Model | Data (CSV) → graph model (NetworkX) → visual mapping → rendered view (Matplotlib/Streamlit) |
| Visual Mapping | Degree → node size; route → edge; airport code → label |
| Visual Analytics | Users interactively discover hubs, isolated airports, and paths |
| Design of Visualization Applications | Clean sidebar navigation, KPI cards, consistent color scheme |
| Interaction Techniques | Selectboxes, sliders, checkboxes, buttons across all pages |
| One-Dimensional Visualization | Degree-distribution bar chart |
| Two-Dimensional Visualization | The main network graph, drawn in a 2D spring layout |
| Visualization of Groups: Graphs | The full airline network graph |
| Visualization of Groups: Networks | Airline routes as a network structure |
| Evaluating Visualizations | Comparing full vs. filtered network readability (Network Explorer, Visualization Concepts page) |

## 14. Limitations

- The original pages treat all routes equally (fewest connecting flights); distances are
  straight-line (great-circle) distances, not real flight times or prices.
- The dataset is real (Air Routes) but a 2022 snapshot, filtered to 47 airports, not live
  flight data. Routes are undirected and do not include airline or frequency.
- The complement-graph feature is intentionally restricted to a small
  subset of airports, since the complement of a large, sparse graph
  becomes a dense, cluttered graph that is hard to read.

## 15. Future Scope

- Use flight duration or price as edge weights.
- Integrate a live or larger, more recent real-world flight dataset.
- Add an airline-wise filter using airline data from the OpenFlights files.

## 16. Conclusion

AirGraph demonstrates how core graph-theory concepts (vertices, edges,
degree, isolated/pendent vertices, complement) and graph-visualization
principles (visual mapping, interaction, reducing information overload,
Gestalt principles, visual analytics) can be applied together to build
a genuinely useful, interactive tool for exploring a real-world
network — using only Python, Pandas, NetworkX, Matplotlib, and
Streamlit.
