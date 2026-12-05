"""
visualization.py
------------------
All Matplotlib drawing functions for AirGraph.

Every graph picture in this app is drawn using:
    NetworkX  -> to compute node positions (layout)
    Matplotlib -> to actually draw nodes, edges and labels

This is the "Visual Mapping" part of the project:
    Degree of an airport  -> Node SIZE   (bigger node = busier airport)
    Route                 -> Edge (a line between two nodes)
    Airport code           -> Label (text next to / inside the node)
"""

import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

# A fixed color palette used consistently across the whole app (dark dashboard theme)
COLOR_NORMAL_NODE = "#E5E7EB"      # light grey
COLOR_HIGHLIGHT_NODE = "#FB923C"   # orange
COLOR_ISOLATED_NODE = "#FF5C7A"    # red
COLOR_PENDENT_NODE = "#34D399"     # green
COLOR_NORMAL_EDGE = "#8A919C"      # mid grey
COLOR_PATH_EDGE = "#FB923C"        # orange
COLOR_COMPLEMENT_EDGE = "#A78BFA"  # purple

# Dark theme colors (match .streamlit/config.toml)
BG = "#16191C"
FG = "#F1F3F5"
MUTED = "#A3ABB5"
GRID = "#2E333A"


def _style_fig(fig, ax):
    """Applies the dark dashboard look to a figure/axes (look only)."""
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)


def _style_axes(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.xaxis.label.set_color(MUTED)
    ax.yaxis.label.set_color(MUTED)


def _outline(texts):
    """Light outline around the dark labels so they stay readable on top of nodes and edges."""
    import matplotlib.patheffects as pe
    for t in texts.values():
        t.set_path_effects([pe.withStroke(linewidth=1.8, foreground="#F3F4F6")])


def _get_layout(G, seed=42):
    """
    Computes 2D positions for every node using NetworkX's spring_layout.

    spring_layout treats edges like springs pulling connected nodes
    together, and pushes unconnected nodes apart. This naturally groups
    well-connected clusters together (related to Gestalt "proximity").

    A fixed seed is used so the layout looks the same every time the
    app re-runs (Streamlit re-runs the script on every interaction).
    """
    if G.number_of_nodes() == 0:
        return {}
    return _separate_overlaps(nx.spring_layout(G, seed=seed, k=0.6))


def _separate_overlaps(pos, min_dist=0.12, iterations=300):
    """
    Look-only tidy-up: spring_layout pulls the busiest airports almost on top of
    each other, so their labels overlap. This nudges any two nodes that are closer
    than `min_dist` apart until they no longer touch. The overall shape of the
    layout stays the same, and the result is deterministic.
    """
    import numpy as np
    nodes = list(pos)
    pts = np.array([pos[n] for n in nodes], dtype=float)
    for _ in range(iterations):
        moved = False
        for i in range(len(nodes)):
            for j in range(i + 1, len(nodes)):
                d = pts[j] - pts[i]
                dist = float(np.hypot(*d))
                if dist < min_dist:
                    if dist < 1e-9:                     # exactly on top of each other
                        d, dist = np.array([1.0, 0.0]), 1.0
                    push = (min_dist - min(dist, min_dist)) / 2 * d / dist
                    pts[i] -= push
                    pts[j] += push
                    moved = True
        if not moved:
            break
    return {n: tuple(pts[k]) for k, n in enumerate(nodes)}


def draw_network(
    G,
    title="Airline Route Network",
    highlight_nodes=None,
    highlight_edges=None,
    show_labels=True,
    isolated_nodes=None,
    pendent_nodes=None,
    figsize=(10, 7),
):
    """
    Draws the full (or filtered) airline network graph.

    Node size is mapped to degree (Visual Mapping):
        higher degree -> bigger node

    Parameters:
        highlight_nodes: set/list of node codes to draw in a highlight color
        highlight_edges: list of (u, v) edge tuples to draw in a highlight color
        isolated_nodes / pendent_nodes: optional, colored differently so
            they are easy to spot on the diagram
    """
    highlight_nodes = set(highlight_nodes or [])
    highlight_edges = set(highlight_edges or [])
    isolated_nodes = set(isolated_nodes or [])
    pendent_nodes = set(pendent_nodes or [])

    fig, ax = plt.subplots(figsize=figsize)
    _style_fig(fig, ax)

    if G.number_of_nodes() == 0:
        ax.text(0.5, 0.5, "No airports to display for the current filter.",
                 ha="center", va="center", fontsize=12, color=FG)
        ax.axis("off")
        return fig

    pos = _get_layout(G)
    degrees = dict(G.degree())

    # --- Node size mapped to degree (bigger degree -> bigger circle) ---
    node_sizes = [260 + degrees.get(n, 0) * 42 for n in G.nodes()]

    # --- Node colors: highlight > isolated > pendent > normal ---
    node_colors = []
    for n in G.nodes():
        if n in highlight_nodes:
            node_colors.append(COLOR_HIGHLIGHT_NODE)
        elif n in isolated_nodes:
            node_colors.append(COLOR_ISOLATED_NODE)
        elif n in pendent_nodes:
            node_colors.append(COLOR_PENDENT_NODE)
        else:
            node_colors.append(COLOR_NORMAL_NODE)

    # --- Draw normal edges first, then draw highlighted edges on top ---
    normal_edges = [e for e in G.edges() if e not in highlight_edges
                     and (e[1], e[0]) not in highlight_edges]

    nx.draw_networkx_edges(G, pos, edgelist=normal_edges, ax=ax,
                            edge_color=COLOR_NORMAL_EDGE, width=1.0, alpha=0.38)

    if highlight_edges:
        # soft glow underneath, then the bright path on top
        nx.draw_networkx_edges(G, pos, edgelist=list(highlight_edges), ax=ax,
                                edge_color=COLOR_PATH_EDGE, width=9.0, alpha=0.18)
        nx.draw_networkx_edges(G, pos, edgelist=list(highlight_edges), ax=ax,
                                edge_color=COLOR_PATH_EDGE, width=3.2)

    # soft "glow" halo behind each node (look only), then the real nodes
    nx.draw_networkx_nodes(G, pos, node_size=[s_ * 2.4 for s_ in node_sizes],
                            node_color=node_colors, alpha=0.10, ax=ax, linewidths=0)
    nx.draw_networkx_nodes(G, pos, node_size=node_sizes, node_color=node_colors,
                            ax=ax, edgecolors=FG, linewidths=0.7)

    if show_labels:
        texts = nx.draw_networkx_labels(G, pos, ax=ax, font_size=8, font_weight="bold",
                                         font_color="#111418")
        _outline(texts)

    # --- Legend (only shows the roles that actually appear in this picture) ---
    handles = [Line2D([0], [0], marker="o", color="none", markerfacecolor=COLOR_NORMAL_NODE,
                      markeredgecolor=FG, markersize=9, label="Airport")]
    if any(n in highlight_nodes for n in G.nodes()):
        handles.append(Line2D([0], [0], marker="o", color="none", markerfacecolor=COLOR_HIGHLIGHT_NODE,
                              markeredgecolor=FG, markersize=9, label="Selected / path"))
    if any(n in isolated_nodes for n in G.nodes()):
        handles.append(Line2D([0], [0], marker="o", color="none", markerfacecolor=COLOR_ISOLATED_NODE,
                              markeredgecolor=FG, markersize=9, label="Isolated (degree 0)"))
    if any(n in pendent_nodes for n in G.nodes()):
        handles.append(Line2D([0], [0], marker="o", color="none", markerfacecolor=COLOR_PENDENT_NODE,
                              markeredgecolor=FG, markersize=9, label="Pendent (degree 1)"))
    # legend sits BELOW the picture so it never hides an airport
    leg = ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 0.0),
                    ncol=len(handles), frameon=False, fontsize=9, labelcolor=FG,
                    title="Node size = degree", title_fontsize=8)
    leg.get_title().set_color(MUTED)

    ax.set_title(title, fontsize=14, fontweight="bold", color=FG, loc="left", pad=12)
    ax.axis("off")
    fig.tight_layout()
    return fig


def draw_bar_chart(labels, values, title, xlabel, ylabel, horizontal=True,
                    color="#FBBF24", figsize=(8, 5)):
    """
    Draws a simple Matplotlib bar chart.
    Used for: Top 10 Most Connected Airports, and per-airport connection counts.
    """
    fig, ax = plt.subplots(figsize=figsize)
    _style_fig(fig, ax)

    if horizontal:
        bars = ax.barh(labels, values, color=color, height=0.62)
        ax.invert_yaxis()  # highest value at the top
        ax.set_xlabel(ylabel)
        ax.set_ylabel(xlabel)
        ax.xaxis.grid(True, color=GRID, linewidth=0.8)
        for b_, v in zip(bars, values):          # value label at the end of each bar
            ax.text(b_.get_width() + max(values) * 0.015, b_.get_y() + b_.get_height() / 2,
                    str(v), va="center", color=FG, fontsize=9, fontweight="bold")
    else:
        bars = ax.bar(labels, values, color=color, width=0.62)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        plt.xticks(rotation=45, ha="right")
        ax.yaxis.grid(True, color=GRID, linewidth=0.8)
        for b_, v in zip(bars, values):
            ax.text(b_.get_x() + b_.get_width() / 2, b_.get_height() + max(values) * 0.015,
                    str(v), ha="center", color=FG, fontsize=9, fontweight="bold")

    ax.set_axisbelow(True)
    _style_axes(ax)
    ax.set_title(title, fontsize=13, fontweight="bold", color=FG, loc="left", pad=12)
    fig.tight_layout()
    return fig


def draw_degree_distribution(degree_values, figsize=(8, 5)):
    """
    Draws a bar chart of the DEGREE DISTRIBUTION:
    how many airports have each possible degree value.

    This is a classic "1-Dimensional visualization" from the syllabus -
    we are visualizing the distribution of a single variable (degree).
    """
    from collections import Counter

    counts = Counter(degree_values)
    degrees_sorted = sorted(counts.keys())
    freq = [counts[d] for d in degrees_sorted]

    fig, ax = plt.subplots(figsize=figsize)
    _style_fig(fig, ax)
    bars = ax.bar([str(d) for d in degrees_sorted], freq, color="#34D399", width=0.62)
    for b_, v in zip(bars, freq):
        ax.text(b_.get_x() + b_.get_width() / 2, b_.get_height() + max(freq) * 0.015,
                str(v), ha="center", color=FG, fontsize=9, fontweight="bold")
    ax.set_xlabel("Degree (number of direct routes)")
    ax.set_ylabel("Number of Airports")
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    _style_axes(ax)
    ax.set_title("Degree Distribution", fontsize=13, fontweight="bold", color=FG, loc="left", pad=12)
    fig.tight_layout()
    return fig


def draw_complement_graph(G, complement_G, figsize=(9, 7)):
    """
    Draws the complement graph for a (small, filtered) subset of airports.
    """
    fig, ax = plt.subplots(figsize=figsize)
    _style_fig(fig, ax)

    if complement_G.number_of_nodes() == 0:
        ax.text(0.5, 0.5, "No airports selected for complement graph.",
                 ha="center", va="center", color=FG)
        ax.axis("off")
        return fig

    pos = _get_layout(complement_G)

    nx.draw_networkx_edges(complement_G, pos, ax=ax,
                            edge_color=COLOR_COMPLEMENT_EDGE, width=1.4, alpha=0.75)
    nx.draw_networkx_nodes(complement_G, pos, node_size=1100,
                            node_color=COLOR_NORMAL_NODE, alpha=0.10, ax=ax, linewidths=0)
    nx.draw_networkx_nodes(complement_G, pos, node_size=500,
                            node_color=COLOR_NORMAL_NODE, ax=ax,
                            edgecolors=FG, linewidths=0.7)
    texts = nx.draw_networkx_labels(complement_G, pos, ax=ax, font_size=9, font_weight="bold",
                                     font_color="#111418")
    _outline(texts)

    ax.set_title("Complement Graph (edges NOT present in the original)",
                  fontsize=13, fontweight="bold", color=FG, loc="left", pad=12)
    ax.axis("off")
    fig.tight_layout()
    return fig
