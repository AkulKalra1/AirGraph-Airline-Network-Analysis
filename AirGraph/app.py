"""
app.py
-------
Main Streamlit application for AirGraph.

Run with:
    streamlit run app.py

This file is intentionally kept as the "control panel" - it mostly
calls functions from the modules/ folder (data_loader, graph_utils,
visualization) and arranges them into pages. The actual graph logic
and drawing logic live in those modules so this file stays readable.
"""

import streamlit as st
import pandas as pd

from modules.data_loader import load_airports, load_routes, build_code_to_label_map
from modules.graph_utils import (
    create_graph, calculate_degrees, calculate_graph_statistics,
    find_isolated_airports, find_pendent_airports, most_connected_airport,
    top_n_connected_airports, find_shortest_path, get_neighbors,
    filter_graph, get_graph_complement,
    add_distance_weights, find_shortest_distance_path, path_distance_km,
    calculate_centrality, simulate_airport_closure, criticality_table,
    minimum_spanning_network, detect_communities,
)
from modules.map_view import draw_map, REGIONS
from modules.visualization import (
    draw_network, draw_bar_chart, draw_degree_distribution, draw_complement_graph,
)
from modules.style import (
    inject_css, sidebar_brand, hero, page_header, info_card, path_chips, footer,
)

# -----------------------------------------------------------------
# PAGE CONFIG
# -----------------------------------------------------------------
st.set_page_config(page_title="AirGraph", page_icon="✈️", layout="wide")
inject_css()   # dark dashboard theme (look only)


# -----------------------------------------------------------------
# LOAD DATA + BUILD GRAPH (cached so it only runs once, not on every click)
# -----------------------------------------------------------------
@st.cache_data
def load_data():
    airports_df = load_airports()
    routes_df = load_routes()
    return airports_df, routes_df


try:
    airports_df, routes_df = load_data()
except FileNotFoundError as e:
    st.error(str(e))
    st.stop()

G = create_graph(airports_df, routes_df)
add_distance_weights(G)   # adds a 'distance_km' weight to every route
code_to_label = build_code_to_label_map(airports_df)
all_codes_sorted = sorted(code_to_label.keys())


# -----------------------------------------------------------------
# SIDEBAR NAVIGATION
# -----------------------------------------------------------------
sidebar_brand()

page = st.sidebar.radio(
    "Navigate to:",
    [
        "Overview",
        "Network Explorer",
        "Airport Analysis",
        "Shortest Path",
        "Graph Statistics",
        "World Map",
        "Advanced Analysis",
        "Visualization Concepts",
    ],
)

st.sidebar.markdown("---")
st.sidebar.caption("DSE3151 - Graph Visualization")
st.sidebar.caption("B.Tech CSE (Data Science), Manipal University Jaipur")


# ===================================================================
# PAGE 1 - OVERVIEW
# ===================================================================
if page == "Overview":
    stats = calculate_graph_statistics(G)
    busiest_code, busiest_degree = most_connected_airport(G)

    hero(
        "AirGraph",
        "Interactive Visualization and Analysis of Airline Route Networks. "
        "This dashboard models an <b>airline route network as a graph</b>: "
        "each <b>airport is a node (vertex)</b> and each <b>direct flight route "
        "is an edge</b>. All numbers below are calculated live from the CSV "
        "dataset - nothing is hard-coded.",
        [("airports", stats["num_vertices"]), ("routes", stats["num_edges"]),
         ("busiest hub", busiest_code), ("avg degree", stats["avg_degree"])],
    )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Airports", stats["num_vertices"])
    col2.metric("Total Routes", stats["num_edges"])
    col3.metric("Average Degree", stats["avg_degree"])
    col4.metric("Network Density", stats["density"])

    col5, col6, col7 = st.columns(3)
    col5.metric("Most Connected Airport", f"{busiest_code} ({busiest_degree} routes)")
    col6.metric("Isolated Airports", stats["num_isolated"])
    col7.metric("Pendent Airports", stats["num_pendent"])

    st.markdown("### Airline Network Graph")
    st.caption(
        "Node size is proportional to degree - bigger circles represent "
        "busier airports with more direct routes (this is called **Visual Mapping**)."
    )

    isolated = find_isolated_airports(G)
    pendent = find_pendent_airports(G)
    fig = draw_network(
        G,
        title="Full Airline Route Network",
        isolated_nodes=isolated,
        pendent_nodes=pendent,
        show_labels=True,
        figsize=(12, 8),
    )
    st.pyplot(fig)

    st.markdown(
        "<div style='color:#A3ABB5;font-size:.85rem'>"
        "<span style='color:#FF5C7A'>&#9679;</span> Isolated airport (0 routes) &nbsp;&nbsp; "
        "<span style='color:#34D399'>&#9679;</span> Pendent airport (exactly 1 route) &nbsp;&nbsp; "
        "<span style='color:#E5E7EB'>&#9679;</span> All other airports</div>",
        unsafe_allow_html=True,
    )


# ===================================================================
# PAGE 2 - NETWORK EXPLORER
# ===================================================================
elif page == "Network Explorer":
    page_header("Network Explorer", "Filter the network to cut information overload")
    st.markdown(
        "Use the controls below to filter the network. Filtering reduces "
        "**Information Overload** and helps you focus on the connections "
        "that matter (this is an example of an **Interaction Technique**)."
    )

    st.sidebar.markdown("### Explorer Filters")
    route_type = st.sidebar.selectbox("Route type", ["All", "Domestic", "International"])
    min_degree = st.sidebar.slider("Minimum degree", 0, int(max(calculate_degrees(G).values())), 0)
    show_labels = st.sidebar.checkbox("Show airport labels", value=True)
    show_isolated = st.sidebar.checkbox("Show isolated airports", value=True)
    show_pendent = st.sidebar.checkbox("Show pendent airports", value=True)
    show_hubs_only = st.sidebar.checkbox("Show only major hubs (degree >= 10)", value=False)

    filtered_G = filter_graph(G, route_type=route_type, min_degree=min_degree)

    isolated_all = set(find_isolated_airports(G))
    pendent_all = set(find_pendent_airports(G))

    if not show_isolated:
        filtered_G.remove_nodes_from([n for n in isolated_all if n in filtered_G.nodes])
    if not show_pendent:
        filtered_G.remove_nodes_from([n for n in pendent_all if n in filtered_G.nodes])
    if show_hubs_only:
        original_degrees = calculate_degrees(G)
        low_degree_nodes = [n for n in filtered_G.nodes if original_degrees.get(n, 0) < 10]
        filtered_G.remove_nodes_from(low_degree_nodes)

    st.markdown(
        f"**Showing {filtered_G.number_of_nodes()} airports and "
        f"{filtered_G.number_of_edges()} routes** (out of "
        f"{G.number_of_nodes()} airports and {G.number_of_edges()} routes total)."
    )

    fig = draw_network(
        filtered_G,
        title=f"Filtered Network ({route_type} routes, min degree {min_degree})",
        isolated_nodes=isolated_all,
        pendent_nodes=pendent_all,
        show_labels=show_labels,
        figsize=(12, 8),
    )
    st.pyplot(fig)

    with st.expander("How does this page relate to the syllabus?"):
        st.markdown(
            "- **Interaction Techniques**: the sliders/checkboxes let you change "
            "what is displayed without touching any code.\n"
            "- **Visual Analytics**: filtering by degree lets you visually "
            "discover which airports are hubs versus minor airports.\n"
            "- **Information Overload**: showing all 47 airports and every label "
            "at once can be cluttered; filtering removes noise so the important "
            "structure is easier to read.\n"
            "- **Visual Mapping**: route type and degree threshold change which "
            "edges/nodes are mapped onto the picture."
        )


# ===================================================================
# PAGE 3 - AIRPORT ANALYSIS
# ===================================================================
elif page == "Airport Analysis":
    page_header("Airport Analysis", "Inspect any airport and its direct connections")

    selected_label = st.selectbox(
        "Select Airport:",
        [code_to_label[c] for c in all_codes_sorted],
    )
    selected_code = selected_label.split(" - ")[0]

    airport_row = airports_df[airports_df["airport_code"] == selected_code].iloc[0]
    degree = G.degree(selected_code)
    neighbors = get_neighbors(G, selected_code)

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("### Airport Details")
        # Count domestic vs international routes for this airport
        connected_routes = routes_df[
            (routes_df["source"] == selected_code) | (routes_df["destination"] == selected_code)
        ]
        num_domestic = (connected_routes["route_type"] == "Domestic").sum()
        num_international = (connected_routes["route_type"] == "International").sum()
        info_card([
            ("Name", airport_row['airport_name']),
            ("City", airport_row['city']),
            ("Country", airport_row['country']),
            ("Airport Code", airport_row['airport_code']),
            ("Type", airport_row['airport_type']),
            ("Degree (direct connections)", degree),
            ("Domestic routes", num_domestic),
            ("International routes", num_international),
        ])

    with col2:
        st.markdown("### Connected Airports")
        if neighbors:
            neighbor_rows = airports_df[airports_df["airport_code"].isin(neighbors)]
            neighbor_table = neighbor_rows[["airport_code", "airport_name", "city", "country"]]
            st.dataframe(neighbor_table, use_container_width=True, hide_index=True)
        else:
            st.info("This airport has no direct routes (it is an isolated airport).")

    st.markdown("### Network View (Selected Airport Highlighted)")
    # Build a small subgraph: the selected airport + its direct neighbors
    nodes_to_show = set([selected_code] + neighbors)
    sub_G = G.subgraph(nodes_to_show).copy()

    fig = draw_network(
        sub_G,
        title=f"{selected_code} and its Direct Connections",
        highlight_nodes=[selected_code],
        show_labels=True,
        figsize=(10, 7),
    )
    st.pyplot(fig)

    if neighbors:
        st.markdown("### Connections Bar Chart")
        neighbor_degrees = [G.degree(n) for n in neighbors]
        fig2 = draw_bar_chart(
            labels=neighbors,
            values=neighbor_degrees,
            title=f"Degree of Airports Connected to {selected_code}",
            xlabel="Airport Code",
            ylabel="Degree",
        )
        st.pyplot(fig2)


# ===================================================================
# PAGE 4 - SHORTEST PATH FINDER
# ===================================================================
elif page == "Shortest Path":
    page_header("Shortest Path Finder", "Fewest-route journey between two airports (BFS)")
    st.markdown(
        "The **shortest path** finds the minimum number of route-edges "
        "required to travel from a source airport to a destination airport, "
        "using NetworkX's built-in `shortest_path()` function."
    )

    col1, col2 = st.columns(2)
    with col1:
        source_label = st.selectbox("Source Airport:", [code_to_label[c] for c in all_codes_sorted], key="src")
    with col2:
        dest_label = st.selectbox(
            "Destination Airport:",
            [code_to_label[c] for c in all_codes_sorted],
            index=1,
            key="dst",
        )

    source_code = source_label.split(" - ")[0]
    dest_code = dest_label.split(" - ")[0]

    if st.button("FIND SHORTEST PATH"):
        path, error = find_shortest_path(G, source_code, dest_code)

        if error:
            st.warning(error)
        else:
            st.success("Path found!")
            colA, colB, colC = st.columns(3)
            colA.metric("Source", source_code)
            colB.metric("Destination", dest_code)
            colC.metric("Number of Routes (edges)", len(path) - 1)

            st.markdown("**Shortest Path:**")
            path_chips(path)

            path_edges = list(zip(path[:-1], path[1:]))
            fig = draw_network(
                G,
                title=f"Shortest Path: {source_code} → {dest_code}",
                highlight_nodes=path,
                highlight_edges=path_edges,
                show_labels=True,
                figsize=(12, 8),
            )
            st.pyplot(fig)

    st.info(
        "The shortest path finds the minimum number of edges required to "
        "travel from the source airport to the destination airport. "
        "Normal routes are shown in grey; the shortest path is highlighted "
        "in orange and slightly thicker."
    )


# ===================================================================
# PAGE 5 - GRAPH STATISTICS
# ===================================================================
elif page == "Graph Statistics":
    page_header("Graph Statistics", "Graph-theory measures computed live with NetworkX")

    stats = calculate_graph_statistics(G)

    st.markdown("### Basic Graph Properties")
    col1, col2, col3 = st.columns(3)
    col1.metric("Number of Vertices", stats["num_vertices"])
    col2.metric("Number of Edges", stats["num_edges"])
    col3.metric("Connected Components", stats["num_components"])

    col4, col5, col6 = st.columns(3)
    col4.metric("Average Degree", stats["avg_degree"])
    col5.metric("Maximum Degree", stats["max_degree"])
    col6.metric("Minimum Degree", stats["min_degree"])

    col7, col8, col9 = st.columns(3)
    col7.metric("Network Density", stats["density"])
    col8.metric("Isolated Vertices", stats["num_isolated"])
    col9.metric("Pendent Vertices", stats["num_pendent"])

    st.caption(
        "**Network density** indicates how connected the overall network is "
        "compared with the maximum possible number of connections (a value "
        "close to 1 means almost every pair of airports is directly connected; "
        "close to 0 means the network is sparse)."
    )

    st.markdown("---")
    st.markdown("### Top 10 Most Connected Airports")
    top10 = top_n_connected_airports(G, n=10)
    labels = [code for code, _ in top10]
    values = [deg for _, deg in top10]
    fig1 = draw_bar_chart(labels, values, "Top 10 Most Connected Airports",
                           "Airport Code", "Degree")
    st.pyplot(fig1)

    st.markdown("### Degree Distribution")
    st.caption("How many airports have each degree value (a one-dimensional visualization).")
    degree_values = list(calculate_degrees(G).values())
    fig2 = draw_degree_distribution(degree_values)
    st.pyplot(fig2)

    st.markdown("---")
    st.markdown("### Isolated and Pendent Airports")
    isolated = find_isolated_airports(G)
    pendent = find_pendent_airports(G)

    colI, colP = st.columns(2)
    with colI:
        st.markdown(f"**Isolated Airports (degree = 0): {len(isolated)}**")
        st.write(isolated if isolated else "None")
    with colP:
        st.markdown(f"**Pendent Airports (degree = 1): {len(pendent)}**")
        st.write(pendent if pendent else "None")

    st.markdown("---")
    st.markdown("### Full Degree Table")
    degree_dict = calculate_degrees(G)
    degree_df = pd.DataFrame(
        [(code, code_to_label.get(code, code), deg) for code, deg in degree_dict.items()],
        columns=["Airport Code", "Airport", "Degree"],
    ).sort_values("Degree", ascending=False).reset_index(drop=True)
    st.dataframe(degree_df, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown("### Graph Complement (Optional Feature)")
    st.caption(
        "The complement graph contains an edge between two airports ONLY "
        "WHERE the original graph does NOT have a direct route. Shown here "
        "for a small subset of airports to keep it readable."
    )
    show_complement = st.checkbox("Show Complement Graph")
    if show_complement:
        subset_default = labels[:8]  # top 8 busiest airports by default
        subset = st.multiselect(
            "Choose a small subset of airports for the complement graph "
            "(keep it small - 4 to 10 airports - so the picture stays readable):",
            options=all_codes_sorted,
            default=subset_default,
        )
        if len(subset) < 2:
            st.warning("Please select at least 2 airports.")
        elif len(subset) > 12:
            st.warning("Please select 12 or fewer airports so the complement graph stays readable.")
        else:
            sub_G = G.subgraph(subset).copy()
            complement_G = get_graph_complement(sub_G)
            fig3 = draw_complement_graph(sub_G, complement_G)
            st.pyplot(fig3)


# ===================================================================
# PAGE 6 - WORLD MAP  (added feature)
# ===================================================================
elif page == "World Map":
    page_header("World Map", "The route network on a real map (latitude / longitude)")
    st.markdown(
        "Every airport is placed at its **real latitude and longitude** and every route is drawn as a "
        "great-circle arc. Node size shows degree. Hover over an airport for details."
    )

    c1, c2, c3 = st.columns(3)
    map_route_type = c1.selectbox("Route type", ["All", "Domestic", "International"], key="map_rt")
    map_region = c2.selectbox("View", list(REGIONS.keys()), key="map_region")
    color_by = c3.selectbox("Colour airports by", ["Airport status", "Community (clusters)", "Airport type"], key="map_color")
    c4, c5 = st.columns(2)
    focus = c4.selectbox("Highlight one airport's routes", ["None"] + all_codes_sorted, key="map_focus")
    map_labels = c5.checkbox("Show airport labels", value=True, key="map_labels")

    groups = None
    communities = None
    if color_by == "Community (clusters)":
        communities = detect_communities(G)
        palette = ["#FBBF24", "#FB7185", "#34D399", "#C084FC", "#FB923C", "#A3E635", "#F472B6", "#2DD4BF"]
        groups = {}
        for i, comm in enumerate(communities):
            for n in comm:
                groups[n] = (f"Cluster {i + 1}", palette[i % len(palette)])
    elif color_by == "Airport type":
        groups = {n: ((G.nodes[n]["airport_type"] + " airport"),
                      "#FBBF24" if G.nodes[n]["airport_type"] == "International" else "#34D399")
                  for n in G.nodes}

    hi_edges, hi_nodes = None, None
    if focus != "None":
        hi_edges = [(focus, n) for n in G.neighbors(focus)]
        hi_nodes = [focus] + list(G.neighbors(focus))

    fig = draw_map(
        G, title=f"AirGraph - {map_route_type} routes",
        edge_graph=filter_graph(G, route_type=map_route_type, min_degree=0),
        groups=groups, highlight_edges=hi_edges, highlight_nodes=hi_nodes,
        show_labels=map_labels, region=map_region,
    )
    st.plotly_chart(fig, use_container_width=True)

    if communities:
        st.markdown("### Detected Clusters (Louvain community detection)")
        st.caption(
            "Airports that are connected much more to each other than to the rest of the network are grouped "
            "together - no country or region information is given to the algorithm, only the routes."
        )
        comm_df = pd.DataFrame({
            "Cluster": [f"Cluster {i + 1}" for i in range(len(communities))],
            "Airports": [len(c) for c in communities],
            "Members": [", ".join(sorted(c)) for c in communities],
        })
        st.dataframe(comm_df, use_container_width=True, hide_index=True)

    st.info(
        "This is a geographic layout: position carries real meaning (location), unlike the spring layout used "
        "on the other pages where position only reflects how connected airports are."
    )


# ===================================================================
# PAGE 7 - ADVANCED ANALYSIS  (added feature)
# ===================================================================
elif page == "Advanced Analysis":
    page_header("Advanced Analysis", "Weighted paths, centrality, failure simulation and spanning tree")
    tab1, tab2, tab3, tab4 = st.tabs([
        "Distance Path", "Centrality", "Airport Failure", "Minimum Spanning Tree",
    ])

    # ---------------- TAB 1: distance-weighted shortest path ----------------
    with tab1:
        st.markdown(
            "Each route now has a **distance in km** (calculated from the airports' latitude and longitude with "
            "the haversine formula). **Dijkstra's algorithm** finds the path with the smallest total distance, "
            "which is not always the path with the fewest stops."
        )
        col1, col2 = st.columns(2)
        with col1:
            w_src_label = st.selectbox("Source Airport:", [code_to_label[c] for c in all_codes_sorted], key="w_src")
        with col2:
            w_dst_label = st.selectbox("Destination Airport:", [code_to_label[c] for c in all_codes_sorted],
                                       index=1, key="w_dst")
        w_src, w_dst = w_src_label.split(" - ")[0], w_dst_label.split(" - ")[0]

        if st.button("FIND SHORTEST DISTANCE PATH"):
            d_path, d_km, d_err = find_shortest_distance_path(G, w_src, w_dst)
            if d_err:
                st.warning(d_err)
            else:
                h_path, _ = find_shortest_path(G, w_src, w_dst)
                h_km = path_distance_km(G, h_path)
                st.success("Path found!")
                m1, m2, m3 = st.columns(3)
                m1.metric("Shortest distance", f"{d_km:,} km")
                m2.metric("Routes on that path", len(d_path) - 1)
                m3.metric("Fewest-hops path distance", f"{h_km:,} km")

                st.markdown("**Shortest-distance path (Dijkstra):**")
                path_chips(d_path)
                st.markdown("**Fewest-routes path (BFS, from the Shortest Path page):**")
                path_chips(h_path)
                if d_path == h_path:
                    st.info("Both methods give the same path for this pair.")
                else:
                    st.info(
                        f"The two methods disagree: the fewest-routes path has {len(h_path) - 1} route(s) but "
                        f"covers {h_km:,} km, while the shortest-distance path has {len(d_path) - 1} route(s) "
                        f"and covers {d_km:,} km."
                    )
                # zoom into India automatically when the whole path lies inside that region
                in_india = all(58 <= G.nodes[n]["longitude"] <= 108 and 0 <= G.nodes[n]["latitude"] <= 40
                               for n in d_path)
                st.plotly_chart(
                    draw_map(G, title=f"Shortest distance: {w_src} → {w_dst} ({d_km:,} km)",
                             highlight_edges=list(zip(d_path[:-1], d_path[1:])), highlight_nodes=d_path,
                             region="India & nearby" if in_india else "Wide view", height=520),
                    use_container_width=True,
                )

    # ---------------- TAB 2: centrality ----------------
    with tab2:
        st.markdown(
            "**Which airport matters most?** It depends on how you measure it:\n"
            "- **Degree** - number of direct routes (the busiest airport).\n"
            "- **Betweenness** - how often the airport sits on shortest paths between *other* airports "
            "(the best connecting / transfer point).\n"
            "- **Closeness** - how few hops it takes, on average, to reach every other airport."
        )
        cent_df = calculate_centrality(G)
        metric = st.selectbox("Rank airports by:", ["Degree", "Betweenness", "Closeness"], key="cent_metric")
        top = cent_df.sort_values(metric, ascending=False).head(10)
        fig = draw_bar_chart(
            labels=list(top["Airport Code"]), values=[float(v) for v in top[metric]],
            title=f"Top 10 Airports by {metric} Centrality", xlabel="Airport Code", ylabel=metric,
        )
        st.pyplot(fig)

        by_deg = cent_df.sort_values("Degree", ascending=False).iloc[0]["Airport Code"]
        by_bet = cent_df.sort_values("Betweenness", ascending=False).iloc[0]["Airport Code"]
        by_clo = cent_df.sort_values("Closeness", ascending=False).iloc[0]["Airport Code"]
        st.info(f"Top by degree: **{by_deg}** | Top by betweenness: **{by_bet}** | Top by closeness: **{by_clo}**.")
        st.dataframe(cent_df.sort_values(metric, ascending=False).reset_index(drop=True),
                     use_container_width=True, hide_index=True)

    # ---------------- TAB 3: failure simulation ----------------
    with tab3:
        st.markdown(
            "**What if an airport shuts down?** Pick one or more airports to close. Their routes are removed and "
            "the network is re-analysed: does it split, who gets cut off, and how much longer do journeys become?"
        )
        closed = st.multiselect("Airports to close:", all_codes_sorted, default=["DEL", "BOM"], key="closed")
        if closed:
            res = simulate_airport_closure(G, closed)
            a1, a2, a3, a4 = st.columns(4)
            a1.metric("Routes lost", res["routes_lost"])
            a2.metric("Airports cut off", len(res["cut_off"]))
            a3.metric("Separate networks", res["components_after"], res["components_after"] - res["components_before"],
                      delta_color="inverse")
            a4.metric("Avg hops between airports", f"{res['avg_hops_after']:.2f}",
                      f"{res['avg_hops_after'] - res['avg_hops_before']:+.2f}", delta_color="inverse")
            if res["cut_off"]:
                st.error("Cut off from the main network: " + ", ".join(res["cut_off"]))
            else:
                st.success("No airport is cut off - the rest of the network stays connected.")
            st.plotly_chart(
                draw_map(G, title="Network with closed airports", edge_graph=G,
                         removed_nodes=closed, highlight_nodes=res["cut_off"], region="Wide view", height=520),
                use_container_width=True,
            )
        else:
            st.warning("Select at least one airport to close.")

        st.markdown("### Which airports is the network most dependent on?")
        st.caption(
            "Every airport is closed one at a time and the damage is recorded. 'Airports Cut Off' > 0 marks a "
            "single point of failure (an airport that is the ONLY link for another one). A small negative "
            "'Avg Hops Increase' happens when the cut-off airport was a far-away one, so the remaining "
            "network looks slightly 'closer'."
        )
        st.dataframe(criticality_table(G).head(10), use_container_width=True, hide_index=True)

    # ---------------- TAB 4: minimum spanning tree ----------------
    with tab4:
        st.markdown(
            "A **minimum spanning tree** is the cheapest set of routes that still connects every airport "
            "(cheapest = smallest total distance). It removes every redundant loop in the network."
        )
        mst_edges, mst_km, all_km = minimum_spanning_network(G)
        b1, b2, b3 = st.columns(3)
        b1.metric("Routes in the tree", len(mst_edges), f"of {G.number_of_edges()}", delta_color="off")
        b2.metric("Total tree distance", f"{mst_km:,} km")
        b3.metric("Total of all routes", f"{all_km:,} km")
        st.plotly_chart(
            draw_map(G, title="Minimum spanning tree (orange)", highlight_edges=mst_edges,
                     show_labels=True, region="Wide view", height=520),
            use_container_width=True,
        )
        st.info(
            "Because the isolated airport cannot be reached, the result is a minimum spanning *forest* "
            "(one tree per connected piece of the network)."
        )


# ===================================================================
# PAGE 8 - VISUALIZATION CONCEPTS
# ===================================================================
elif page == "Visualization Concepts":
    page_header("Visualization Concepts Used in AirGraph", "How each syllabus topic maps to a feature")
    st.markdown(
        "This page explicitly connects AirGraph's features to the "
        "**DSE3151 - Graph Visualization** syllabus."
    )

    st.markdown("#### A. Graph Representation")
    st.write("Airport = Node (Vertex). Direct flight route = Edge.")

    st.markdown("#### B. Degree")
    st.write(
        "The degree of an airport is its number of direct connections. "
        "In AirGraph, `G.degree(airport_code)` gives this value directly "
        "from NetworkX."
    )

    st.markdown("#### C. Isolated and Pendent Vertices")
    st.write(
        "An **isolated vertex** has degree 0 (no routes at all). "
        "A **pendent vertex** has degree exactly 1 (only one direct route). "
        "Both are calculated and highlighted throughout the dashboard."
    )

    st.markdown("#### D. Complement of a Graph")
    st.write(
        "The complement graph contains edges where the original graph does "
        "NOT contain an edge. AirGraph demonstrates this for a small, "
        "user-selected subset of airports (see the Graph Statistics page)."
    )

    st.markdown("#### E. Visual Mapping")
    st.write(
        "- Node **size** → Degree (busier airports are drawn bigger)\n"
        "- Edge → Route between two airports\n"
        "- Label → Airport code"
    )

    st.markdown("#### F. Interaction Techniques")
    st.write(
        "The Network Explorer page lets you filter by route type, minimum "
        "degree, and toggle labels / isolated / pendent / hub-only views — "
        "all without touching the code."
    )

    st.markdown("#### G. Information Overload")
    st.write(
        "Showing all 47 airports with every label at once can overwhelm the "
        "viewer. Filtering (fewer nodes, hidden labels, hub-only view) "
        "reduces visual clutter so the important structure stands out."
    )

    st.markdown("#### H. Gestalt Principles")
    st.write(
        "- **Proximity**: `spring_layout` pulls connected airports closer "
        "together, so clusters of related airports appear near each other.\n"
        "- **Similarity**: airports are colored consistently by role "
        "(hub / isolated / pendent), so the eye groups similarly-colored "
        "nodes together.\n"
        "- **Grouping**: highlighting a selected airport and its neighbors "
        "visually groups them as one connected unit."
    )

    st.markdown("#### I. Visual Analytics")
    st.write(
        "By exploring the network, a user can visually discover which "
        "airports are major hubs, which are isolated, and how two airports "
        "are connected — insights that would be hard to see from a raw "
        "spreadsheet of routes."
    )

    st.markdown("#### J. Evaluating Visualizations")
    st.write(
        "A full 47-airport graph with every label is accurate but can be "
        "hard to read. A filtered view (e.g., hubs only, or one airport's "
        "neighborhood) sacrifices completeness for clarity - trading off "
        "**detail vs. readability**, which is a key idea in evaluating "
        "whether a visualization is effective for its purpose."
    )

    st.markdown("---")
    st.markdown("### Syllabus Mapping Table")
    mapping_data = {
        "Syllabus Topic": [
            "Basic Graph Definitions", "Degree of Vertices", "Isolated Vertices",
            "Pendent Vertices", "Complement of a Graph", "Visual Mapping",
            "Interaction Techniques", "One-Dimensional Visualization",
            "Two-Dimensional Visualization", "Visualization of Groups: Graphs",
            "Visualization of Groups: Networks", "Information Overload",
            "Visual Analytics", "Evaluating Visualizations",
            "Weighted Graphs", "Centrality Measures", "Robustness / Connectivity",
            "Spanning Trees", "Communities (Groups)", "Geographic Layout",
        ],
        "How AirGraph Implements It": [
            "Airports as vertices, routes as edges",
            "Number of direct routes connected to an airport",
            "Airports with degree 0",
            "Airports with degree 1",
            "Complement graph feature on Graph Statistics page",
            "Node size mapped to degree",
            "Filters, dropdowns and buttons on Network Explorer / Shortest Path pages",
            "Degree distribution bar chart",
            "Airline network displayed using a 2D spring layout",
            "Full airline network graph (NetworkX + Matplotlib)",
            "Network Explorer and Airport Analysis pages",
            "Filtering / hiding labels and low-degree airports",
            "Users identify hubs, isolated and pendent airports interactively",
            "Comparing full vs. filtered network readability",
            "Distance-weighted shortest path (Dijkstra) on the Advanced Analysis page",
            "Degree, betweenness and closeness ranking on the Advanced Analysis page",
            "Airport failure simulation and criticality ranking on the Advanced Analysis page",
            "Minimum spanning tree of route distances on the Advanced Analysis page",
            "Louvain community detection on the World Map page",
            "Real latitude/longitude map on the World Map page",
        ],
    }
    st.dataframe(pd.DataFrame(mapping_data), use_container_width=True, hide_index=True)


# Footer (look only)
footer()
