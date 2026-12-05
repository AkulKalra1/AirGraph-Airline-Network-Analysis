"""
graph_utils.py
---------------
All graph-related operations for AirGraph, built using NetworkX.

Airport  = Vertex / Node
Route    = Edge (undirected: if DEL-BOM is a route, you can fly both ways)

Every function here is intentionally simple and uses NetworkX's
built-in graph functions instead of reimplementing them manually,
except where a manual version helps explain a concept (isolated /
pendent vertices are simple enough that we compute them directly
from the degree, which is what the syllabus defines).
"""

import networkx as nx


def create_graph(airports_df, routes_df):
    """
    Builds an undirected NetworkX graph from the airports and routes data.

    - Every airport becomes a node (even if it has zero routes,
      so isolated airports still show up in the graph).
    - Every row in routes_df becomes an edge between two airports.

    Returns:
        networkx.Graph
    """
    G = nx.Graph()

    # Add every airport as a node, with its details stored as attributes
    for _, row in airports_df.iterrows():
        G.add_node(
            row["airport_code"],
            name=row["airport_name"],
            city=row["city"],
            country=row["country"],
            latitude=row["latitude"],
            longitude=row["longitude"],
            airport_type=row["airport_type"],
        )

    # Add every route as an edge
    for _, row in routes_df.iterrows():
        source = row["source"]
        destination = row["destination"]
        route_type = row["route_type"]
        # Only add the edge if both airports actually exist as nodes
        if source in G.nodes and destination in G.nodes:
            G.add_edge(source, destination, route_type=route_type)

    return G


def calculate_degrees(G):
    """
    Returns a dictionary { airport_code: degree } for every airport.

    Degree of a vertex = number of edges connected to it.
    In this project: Degree of an airport = number of direct flight routes.
    """
    return dict(G.degree())


def find_isolated_airports(G):
    """
    Isolated vertex = a vertex with degree 0 (no routes at all).
    Returns a list of airport codes.
    """
    return [node for node, degree in G.degree() if degree == 0]


def find_pendent_airports(G):
    """
    Pendent vertex = a vertex with degree exactly 1
    (only ONE direct route connects it to the rest of the network).
    Returns a list of airport codes.
    """
    return [node for node, degree in G.degree() if degree == 1]


def calculate_graph_statistics(G):
    """
    Calculates the core graph-theory statistics used across the dashboard.

    Returns a dictionary of basic properties:
        num_vertices, num_edges, avg_degree, max_degree, min_degree,
        density, num_components, num_isolated, num_pendent
    """
    degrees = calculate_degrees(G)
    degree_values = list(degrees.values())

    num_vertices = G.number_of_nodes()
    num_edges = G.number_of_edges()
    avg_degree = (sum(degree_values) / num_vertices) if num_vertices > 0 else 0
    max_degree = max(degree_values) if degree_values else 0
    min_degree = min(degree_values) if degree_values else 0

    density = nx.density(G)
    num_components = nx.number_connected_components(G)

    isolated = find_isolated_airports(G)
    pendent = find_pendent_airports(G)

    return {
        "num_vertices": num_vertices,
        "num_edges": num_edges,
        "avg_degree": round(avg_degree, 2),
        "max_degree": max_degree,
        "min_degree": min_degree,
        "density": round(density, 4),
        "num_components": num_components,
        "num_isolated": len(isolated),
        "num_pendent": len(pendent),
    }


def most_connected_airport(G):
    """
    Returns the (airport_code, degree) tuple for the airport with the
    highest degree (the biggest hub in the network).
    """
    degrees = calculate_degrees(G)
    if not degrees:
        return None, 0
    busiest = max(degrees, key=degrees.get)
    return busiest, degrees[busiest]


def top_n_connected_airports(G, n=10):
    """
    Returns a list of (airport_code, degree) tuples for the top-n
    most connected airports, sorted from highest to lowest degree.
    """
    degrees = calculate_degrees(G)
    sorted_airports = sorted(degrees.items(), key=lambda item: item[1], reverse=True)
    return sorted_airports[:n]


def find_shortest_path(G, source, destination):
    """
    Finds the shortest path (minimum number of route-edges) between
    two airports using NetworkX's built-in BFS-based shortest_path.

    Returns:
        (path, error_message)
        - path is a list of airport codes if a path exists, else None
        - error_message is None if successful, otherwise a friendly string
    """
    if source not in G.nodes or destination not in G.nodes:
        return None, "One or both selected airports were not found in the network."

    if source == destination:
        return None, "Please select two different airports."

    try:
        path = nx.shortest_path(G, source=source, target=destination)
        return path, None
    except nx.NetworkXNoPath:
        return None, "No route exists between the selected airports."


def get_neighbors(G, airport_code):
    """
    Returns a list of airport codes directly connected to the given airport.
    """
    if airport_code not in G.nodes:
        return []
    return list(G.neighbors(airport_code))


def filter_graph(G, route_type="All", min_degree=0):
    """
    Builds a filtered copy of the graph based on:
      - route_type: "All", "Domestic", or "International"
      - min_degree: only keep nodes whose ORIGINAL degree is >= min_degree

    This filtered graph is used by the Network Explorer page to reduce
    visual clutter (Information Overload) and let the user focus on
    the part of the network they care about (Visual Analytics).
    """
    original_degrees = calculate_degrees(G)

    # Step 1: filter edges by route type
    if route_type == "All":
        edges_to_keep = list(G.edges(data=True))
    else:
        edges_to_keep = [
            (u, v, d) for u, v, d in G.edges(data=True)
            if d.get("route_type") == route_type
        ]

    filtered = nx.Graph()
    filtered.add_nodes_from(G.nodes(data=True))
    filtered.add_edges_from(edges_to_keep)

    # Step 2: remove nodes whose ORIGINAL degree is below the threshold
    nodes_to_remove = [
        node for node in filtered.nodes
        if original_degrees.get(node, 0) < min_degree
    ]
    filtered.remove_nodes_from(nodes_to_remove)

    return filtered


def get_graph_complement(G):
    """
    Returns the complement of graph G using NetworkX.

    Complement of a graph: contains an edge between two vertices
    if and only if the ORIGINAL graph does NOT contain that edge.
    """
    return nx.complement(G)


# =====================================================================
# EXTRA FEATURES (added later): distances, centrality, failure
# simulation, spanning tree and communities.
# Everything below only ADDS functions - nothing above was changed.
# =====================================================================
import math
import pandas as pd


def haversine_km(lat1, lon1, lat2, lon2):
    """
    Great-circle distance in kilometres between two latitude/longitude
    points (the 'haversine' formula, treats the Earth as a sphere).
    """
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = p2 - p1
    dlmb = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def add_distance_weights(G):
    """
    Gives every edge a 'distance_km' attribute computed from the two
    airports' latitude/longitude. This turns the unweighted graph into a
    WEIGHTED graph (the original edges and attributes stay as they are).
    """
    for u, v, data in G.edges(data=True):
        a, b = G.nodes[u], G.nodes[v]
        data["distance_km"] = round(
            haversine_km(a["latitude"], a["longitude"], b["latitude"], b["longitude"])
        )
    return G


def path_distance_km(G, path):
    """Total distance (km) of a path given as a list of airport codes."""
    return sum(G[u][v]["distance_km"] for u, v in zip(path[:-1], path[1:]))


def find_shortest_distance_path(G, source, destination):
    """
    Dijkstra's algorithm on the distance-weighted graph.
    Returns (path, total_km, error_message) like find_shortest_path.
    """
    if source not in G.nodes or destination not in G.nodes:
        return None, None, "One or both selected airports were not found in the network."
    if source == destination:
        return None, None, "Please select two different airports."
    try:
        path = nx.dijkstra_path(G, source, destination, weight="distance_km")
        return path, path_distance_km(G, path), None
    except nx.NetworkXNoPath:
        return None, None, "No route exists between the selected airports."


def calculate_centrality(G):
    """
    Returns a DataFrame with three importance measures per airport:
      - Degree      : number of direct routes
      - Betweenness : how often the airport lies on shortest paths between
                      OTHER airports (a 'bridge' / transfer hub)
      - Closeness   : how close the airport is, on average, to all others
    """
    deg = dict(G.degree())
    bet = nx.betweenness_centrality(G)
    clo = nx.closeness_centrality(G)
    rows = [(n, G.nodes[n]["city"], deg[n], round(bet[n], 4), round(clo[n], 4)) for n in G.nodes]
    return pd.DataFrame(rows, columns=["Airport Code", "City", "Degree", "Betweenness", "Closeness"])


def _average_hops(G):
    """Average shortest-path length (in hops) inside the largest connected piece."""
    if G.number_of_nodes() < 2:
        return 0.0
    biggest = max(nx.connected_components(G), key=len)
    if len(biggest) < 2:
        return 0.0
    return nx.average_shortest_path_length(G.subgraph(biggest))


def simulate_airport_closure(G, closed_airports):
    """
    'What if these airports shut down?'  Removes them (and their routes)
    and compares the network before and after.

    Returns a dictionary with: components before/after, size of the main
    network before/after, average hops before/after, routes lost and the
    list of airports that got CUT OFF from the main network.
    """
    closed = [c for c in closed_airports if c in G.nodes]
    H = G.copy()
    H.remove_nodes_from(closed)

    main_before = max(nx.connected_components(G), key=len)
    comps_after = list(nx.connected_components(H))
    main_after = max(comps_after, key=len) if comps_after else set()

    cut_off = sorted(n for n in H.nodes if n in main_before and n not in main_after)
    return {
        "H": H,
        "closed": closed,
        "components_before": nx.number_connected_components(G),
        "components_after": len(comps_after),
        "main_before": len(main_before),
        "main_after": len(main_after),
        "avg_hops_before": _average_hops(G),
        "avg_hops_after": _average_hops(H),
        "routes_lost": G.number_of_edges() - H.number_of_edges(),
        "cut_off": cut_off,
    }


def criticality_table(G):
    """
    Closes every airport ONE AT A TIME and records the damage, so we can
    rank which airports the network depends on most.
    """
    base = _average_hops(G)
    rows = []
    for n in G.nodes:
        res = simulate_airport_closure(G, [n])
        rows.append((
            n, G.nodes[n]["city"], res["routes_lost"], len(res["cut_off"]),
            round(res["avg_hops_after"] - base, 3),
        ))
    df = pd.DataFrame(rows, columns=["Airport Code", "City", "Routes Lost",
                                     "Airports Cut Off", "Avg Hops Increase"])
    return df.sort_values(["Airports Cut Off", "Avg Hops Increase"], ascending=False) \
             .reset_index(drop=True)


def minimum_spanning_network(G):
    """
    Minimum spanning tree (forest, if the graph is disconnected) using the
    route distances: the cheapest set of routes that still connects every
    airport that can be connected.
    Returns (list_of_edges, total_km_of_tree, total_km_of_all_routes).
    """
    T = nx.minimum_spanning_tree(G, weight="distance_km")
    total_all = sum(d["distance_km"] for _, _, d in G.edges(data=True))
    total_tree = sum(d["distance_km"] for _, _, d in T.edges(data=True))
    return list(T.edges()), total_tree, total_all


def detect_communities(G):
    """
    Louvain community detection: groups airports that are much more
    densely connected to each other than to the rest of the network.
    Returns a list of sets, largest group first.
    """
    groups = nx.community.louvain_communities(G, seed=42)
    return sorted(groups, key=len, reverse=True)
