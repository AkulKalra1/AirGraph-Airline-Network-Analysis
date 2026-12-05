"""
map_view.py
------------
Interactive world-map drawing for AirGraph (Plotly).

Airports are plotted at their REAL latitude/longitude and routes are drawn
as great-circle arcs. Used by the 'World Map' and 'Advanced Analysis' pages.
This file only draws - all graph logic stays in graph_utils.py.
"""

import json
import os

import plotly.graph_objects as go

BG = "#16191C"
LAND = "#262B31"
COAST = "#3A414A"
COLOR_NORMAL = "#E5E7EB"
COLOR_HIGHLIGHT = "#FB923C"
COLOR_ISOLATED = "#FF5C7A"
COLOR_PENDENT = "#34D399"
COLOR_EDGE = "#8A919C"
COLOR_CLOSED = "#FF5C7A"
GROUP_COLORS = ["#FBBF24", "#FB7185", "#34D399", "#C084FC", "#FB923C",
                "#A3E635", "#F472B6", "#2DD4BF"]

# Country outlines (Natural Earth, public domain) are bundled with the project in
# data/world_outline.json, so the map works fully OFFLINE (no map tiles / CDN needed).
_OUTLINE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                             "data", "world_outline.json")
_land_cache = {}


def _land_trace():
    """One filled Scattergeo trace holding every country outline."""
    if "t" not in _land_cache:
        lats, lons = [], []
        with open(_OUTLINE_PATH, encoding="utf-8") as f:
            for ring in json.load(f):
                if max(y for _, y in ring) < -60:      # skip Antarctica
                    continue
                lons += [x for x, _ in ring] + [None]
                lats += [y for _, y in ring] + [None]
        _land_cache["t"] = (lats, lons)
    lats, lons = _land_cache["t"]
    return go.Scattergeo(
        lat=lats, lon=lons, mode="lines", fill="toself", fillcolor=LAND,
        line=dict(width=0.6, color="#3A414A"), hoverinfo="skip", showlegend=False,
    )


REGIONS = {
    "Wide view": {"lon": [-85, 135], "lat": [-12, 64]},      # US East coast to South-East Asia
    "India & nearby": {"lon": [58, 108], "lat": [0, 40]},
}


def _edge_trace(G, edges, color, width, opacity, dash=None, name=None, show_legend=False):
    """One Scattergeo line trace for a list of (u, v) edges (None separates segments)."""
    lats, lons = [], []
    for u, v in edges:
        lats += [G.nodes[u]["latitude"], G.nodes[v]["latitude"], None]
        lons += [G.nodes[u]["longitude"], G.nodes[v]["longitude"], None]
    return go.Scattergeo(
        lat=lats, lon=lons, mode="lines", hoverinfo="skip",
        line=dict(width=width, color=color, dash=dash),
        opacity=opacity, name=name, showlegend=show_legend,
    )


def draw_map(
    G,
    title="",
    edge_graph=None,
    groups=None,
    highlight_edges=None,
    highlight_nodes=None,
    removed_nodes=None,
    show_labels=True,
    region="Wide view",
    height=560,
):
    """
    Draws the network on a world map.

    G               : full graph (decides which airports exist + their degree)
    edge_graph      : graph whose edges are drawn (e.g. a route-type filtered graph)
    groups          : optional {airport_code: (label, color)} to colour the nodes
                      (used for communities / airport type); default = node status
    highlight_edges : edges drawn thick orange (a path, a spanning tree ...)
    highlight_nodes : nodes ringed in orange
    removed_nodes   : closed airports - drawn as red X, their routes as red dashes
    """
    edge_graph = edge_graph if edge_graph is not None else G
    highlight_edges = {tuple(sorted(e)) for e in (highlight_edges or [])}
    highlight_nodes = set(highlight_nodes or [])
    removed = set(removed_nodes or [])

    # fewer text labels on the wide view (hover still shows every airport)
    label_min_degree = 15 if region == "Wide view" else 8

    fig = go.Figure()
    fig.add_trace(_land_trace())

    # ---- edges: normal, closed, highlighted -------------------------------
    normal, closed_e, hi = [], [], []
    for u, v in edge_graph.edges():
        if u in removed or v in removed:
            closed_e.append((u, v))
        elif tuple(sorted((u, v))) in highlight_edges:
            hi.append((u, v))
        else:
            normal.append((u, v))
    dim = bool(hi)
    fig.add_trace(_edge_trace(G, normal, COLOR_EDGE, 1, 0.22 if dim else 0.45))
    if closed_e:
        fig.add_trace(_edge_trace(G, closed_e, COLOR_CLOSED, 1, 0.55, dash="dash",
                                  name="Closed routes", show_legend=True))
    if hi:
        fig.add_trace(_edge_trace(G, hi, COLOR_HIGHLIGHT, 3.2, 0.95,
                                  name="Highlighted route", show_legend=True))

    # ---- nodes ----------------------------------------------------------------
    def status(n):
        d = G.degree(n)
        if d == 0:
            return ("Isolated airport", COLOR_ISOLATED)
        if d == 1:
            return ("Pendent airport", COLOR_PENDENT)
        return ("Airport", COLOR_NORMAL)

    buckets = {}   # label -> (color, [nodes])
    for n in G.nodes:
        if n in removed:
            continue
        label, color = groups[n] if groups else status(n)
        buckets.setdefault(label, (color, []))[1].append(n)

    for label, (color, nodes) in buckets.items():
        fig.add_trace(go.Scattergeo(
            lat=[G.nodes[n]["latitude"] for n in nodes],
            lon=[G.nodes[n]["longitude"] for n in nodes],
            mode="markers+text" if show_labels else "markers",
            text=[n if (show_labels and (G.degree(n) >= label_min_degree or n in highlight_nodes)) else "" for n in nodes],
            textposition="top center",
            textfont=dict(color="#F1F3F5", size=11),
            marker=dict(
                size=[min(20, 5 + 0.38 * G.degree(n)) for n in nodes],
                color=color,
                line=dict(width=[3 if n in highlight_nodes else 1 for n in nodes],
                          color=[COLOR_HIGHLIGHT if n in highlight_nodes else "#16191C" for n in nodes]),
            ),
            hovertext=[f"<b>{n}</b> - {G.nodes[n]['name']}<br>{G.nodes[n]['city']}, "
                       f"{G.nodes[n]['country']}<br>Direct routes: {G.degree(n)}" for n in nodes],
            hoverinfo="text", name=label,
        ))

    if removed:
        rn = [n for n in G.nodes if n in removed]
        fig.add_trace(go.Scattergeo(
            lat=[G.nodes[n]["latitude"] for n in rn], lon=[G.nodes[n]["longitude"] for n in rn],
            mode="markers+text", text=rn, textposition="top center",
            textfont=dict(color=COLOR_CLOSED, size=11),
            marker=dict(size=14, color=COLOR_CLOSED, symbol="x", line=dict(width=2, color=COLOR_CLOSED)),
            hovertext=[f"<b>{n}</b> CLOSED" for n in rn], hoverinfo="text", name="Closed airport",
        ))

    geo = dict(
        projection_type="natural earth", bgcolor=BG, showframe=False,
        showland=False, showocean=False, showcountries=False, showcoastlines=False, showlakes=False,
    )
    box = REGIONS.get(region)
    if box:
        geo["lonaxis"] = dict(range=box["lon"])
        geo["lataxis"] = dict(range=box["lat"])
        geo["projection_type"] = "mercator"

    fig.update_layout(
        title=dict(text=title, font=dict(color="#F1F3F5", size=16), x=0.01),
        geo=geo, paper_bgcolor=BG, plot_bgcolor=BG, height=height,
        margin=dict(l=0, r=0, t=46, b=0),
        legend=dict(font=dict(color="#F1F3F5"), bgcolor="rgba(22,25,28,0.8)",
                    bordercolor="#2E333A", borderwidth=1, x=0.01, y=0.02, yanchor="bottom"),
    )
    return fig
