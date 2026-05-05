"""
=============================================================================
Marmara Campus Cloud Network - Maximum Flow Optimization
=============================================================================
Project: Data Traffic Management in Marmara University
         Cloud Infrastructure
Model:   Maximum Flow Problem
Algorithm: Edmonds-Karp (BFS-based Ford-Fulkerson)
Author:  MIS Network Optimization Project
=============================================================================

NETWORK DESCRIPTION:
- Source Node  : MAIN_SERVER  → The central data center / cloud server
- Sink Node    : USER_SEGMENT → The aggregated end-user access point
- Middle Nodes : Core switches, distribution switches, department access layers
- Edge Weights : Bandwidth capacity in Mbps (megabits per second)

BUSINESS CONTEXT:
During peak hours (exam periods, registration days), Marmara University's cloud infrastructure
faces severe congestion. This script identifies the maximum possible data
throughput from the main server to end users, and detects which links are
bottlenecks requiring capacity upgrades.
=============================================================================
"""

import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pandas as pd
import os

# =============================================================================
# SECTION 1: CONFIGURATION
# =============================================================================

# File paths (relative to project root)
DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'network_data.csv')
RESULTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'results')
VIZ_PATH = os.path.join(RESULTS_DIR, 'network_visualization.png')
OUTPUT_PATH = os.path.join(RESULTS_DIR, 'solution_output.txt')

# Network source and sink nodes
SOURCE = 'MAIN_SERVER'
SINK = 'USER_SEGMENT'


# =============================================================================
# SECTION 2: DATA LOADING
# =============================================================================

def load_network_data(filepath: str) -> pd.DataFrame:
    """
    Load network edge data from a CSV file.
    Each row represents a directed link between two network nodes.

    Columns:
        source        : Origin node (e.g., MAIN_SERVER, CORE_SWITCH_A)
        target        : Destination node
        capacity_mbps : Maximum bandwidth this link can carry (in Mbps)
        link_type     : Physical medium (fiber, ethernet, wifi_backhaul)
        description   : Human-readable label for the link
    """
    df = pd.read_csv(filepath)
    print(f"[INFO] Loaded {len(df)} edges from '{filepath}'")
    return df


# =============================================================================
# SECTION 3: GRAPH CONSTRUCTION
# =============================================================================

def build_graph(df: pd.DataFrame) -> nx.DiGraph:
    """
    Build a directed graph (DiGraph) from the edge dataframe.
    Each edge carries a 'capacity' attribute used by the max-flow algorithm.

    In network flow models:
      - Directed edges represent one-way data paths
      - capacity = maximum Mbps the link can handle
    """
    G = nx.DiGraph()

    for _, row in df.iterrows():
        G.add_edge(
            row['source'],
            row['target'],
            capacity=row['capacity_mbps'],     # Used by NetworkX max-flow
            link_type=row['link_type'],
            description=row['description']
        )

    print(f"[INFO] Graph built: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    return G


# =============================================================================
# SECTION 4: MAXIMUM FLOW COMPUTATION
# =============================================================================

def compute_max_flow(G: nx.DiGraph, source: str, sink: str) -> tuple:
    """
    Compute the maximum flow from source to sink using the
    Edmonds-Karp algorithm (BFS-based implementation of Ford-Fulkerson).

    This algorithm finds augmenting paths using BFS, which guarantees
    polynomial time complexity: O(V * E^2)

    Returns:
        flow_value (float) : Total maximum throughput in Mbps
        flow_dict  (dict)  : Actual flow on each edge {u: {v: flow}}
    """
    flow_value, flow_dict = nx.maximum_flow(
        G,
        source,
        sink,
        capacity='capacity',
        flow_func=nx.algorithms.flow.edmonds_karp  # BFS-based Ford-Fulkerson
    )

    print(f"\n[RESULT] Maximum Flow from {source} to {sink}: {flow_value} Mbps")
    return flow_value, flow_dict


# =============================================================================
# SECTION 5: BOTTLENECK ANALYSIS
# =============================================================================

def analyze_bottlenecks(G: nx.DiGraph, flow_dict: dict) -> list:
    """
    Identify saturated (fully utilized) links — these are the bottlenecks.

    A link is a bottleneck when: actual_flow == capacity
    These links limit total throughput and are prime candidates for
    infrastructure investment.

    Returns:
        bottlenecks: List of (source, target, capacity) tuples
    """
    bottlenecks = []

    for u, v, data in G.edges(data=True):
        actual_flow = flow_dict[u].get(v, 0)
        capacity = data['capacity']
        utilization = (actual_flow / capacity * 100) if capacity > 0 else 0

        if actual_flow == capacity and actual_flow > 0:
            bottlenecks.append({
                'link': f"{u} → {v}",
                'capacity_mbps': capacity,
                'flow_mbps': actual_flow,
                'utilization_%': 100.0,
                'link_type': data['link_type']
            })

    return bottlenecks


# =============================================================================
# SECTION 6: VISUALIZATION
# =============================================================================

def visualize_network(G: nx.DiGraph, flow_dict: dict, flow_value: float,
                      save_path: str) -> None:
    """
    Generate a network visualization showing:
      - Node colors by role (source=red, sink=green, middle=blue/purple)
      - Edge colors by utilization (red=saturated, orange=high, green=low)
      - Edge labels showing actual_flow / capacity in Mbps
      - Node labels with descriptive names
    """

    fig, ax = plt.subplots(1, 1, figsize=(18, 11))
    ax.set_facecolor('#0f1117')
    fig.patch.set_facecolor('#0f1117')

    # --- Node layout (manually positioned for clarity) ---
    pos = {
        'MAIN_SERVER':      (0.0,  0.5),
        'CORE_SWITCH_A':    (0.22, 0.75),
        'CORE_SWITCH_B':    (0.22, 0.25),
        'DIST_SWITCH_1':    (0.45, 0.90),
        'DIST_SWITCH_2':    (0.45, 0.60),
        'DIST_SWITCH_3':    (0.45, 0.35),
        'DIST_SWITCH_4':    (0.45, 0.10),
        'DEPT_ENGINEERING': (0.68, 0.90),
        'DEPT_MANAGEMENT':  (0.68, 0.60),
        'DEPT_LIBRARY':     (0.68, 0.35),
        'DEPT_DORMITORY':   (0.68, 0.10),
        'USER_SEGMENT':     (0.92, 0.50),
    }

    # --- Node color by role ---
    node_colors = []
    node_sizes = []
    for node in G.nodes():
        if node == SOURCE:
            node_colors.append('#E24B4A')   # Red = source
            node_sizes.append(2200)
        elif node == SINK:
            node_colors.append('#1D9E75')   # Green = sink
            node_sizes.append(2200)
        elif 'CORE' in node:
            node_colors.append('#8B77DD')   # Purple = core switches
            node_sizes.append(1600)
        elif 'DIST' in node:
            node_colors.append('#EF9F27')   # Orange = distribution switches
            node_sizes.append(1400)
        else:
            node_colors.append('#4A90D9')   # Blue = department/access nodes
            node_sizes.append(1400)

    # --- Edge color by utilization ---
    edge_colors = []
    edge_widths = []
    edge_labels = {}

    for u, v, data in G.edges(data=True):
        actual_flow = flow_dict[u].get(v, 0)
        capacity = data['capacity']
        utilization = actual_flow / capacity if capacity > 0 else 0

        # Color: red=100%, orange>70%, yellow>40%, green=low
        if utilization >= 1.0:
            edge_colors.append('#E24B4A')   # Saturated — bottleneck!
            edge_widths.append(4.0)
        elif utilization >= 0.7:
            edge_colors.append('#EF9F27')   # High utilization
            edge_widths.append(3.0)
        elif utilization >= 0.3:
            edge_colors.append('#F7E25A')   # Medium
            edge_widths.append(2.0)
        else:
            edge_colors.append('#1D9E75')   # Low utilization
            edge_widths.append(1.5)

        # Edge label: flow/capacity
        edge_labels[(u, v)] = f"{int(actual_flow)}/{capacity}\nMbps"

    # --- Draw network ---
    nx.draw_networkx_nodes(G, pos, node_color=node_colors,
                           node_size=node_sizes, ax=ax, alpha=0.95)

    nx.draw_networkx_edges(G, pos, edge_color=edge_colors,
                           width=edge_widths, ax=ax, alpha=0.85,
                           arrows=True, arrowsize=18,
                           connectionstyle='arc3,rad=0.08',
                           min_source_margin=20, min_target_margin=20)

    # Node labels (shorter display names)
    display_labels = {
        'MAIN_SERVER':      'MAIN\nSERVER',
        'CORE_SWITCH_A':    'CORE\nSW-A',
        'CORE_SWITCH_B':    'CORE\nSW-B',
        'DIST_SWITCH_1':    'DIST\nSW-1',
        'DIST_SWITCH_2':    'DIST\nSW-2',
        'DIST_SWITCH_3':    'DIST\nSW-3',
        'DIST_SWITCH_4':    'DIST\nSW-4',
        'DEPT_ENGINEERING': 'ENGR\nDEPT',
        'DEPT_MANAGEMENT':  'MGMT\nDEPT',
        'DEPT_LIBRARY':     'LIB &\nADMIN',
        'DEPT_DORMITORY':   'DORM',
        'USER_SEGMENT':     'USER\nSEGMENT',
    }

    nx.draw_networkx_labels(G, pos, labels=display_labels,
                            font_size=8, font_color='white',
                            font_weight='bold', ax=ax)

    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels,
                                 font_size=6.5, font_color='#cccccc',
                                 ax=ax, bbox=dict(boxstyle='round,pad=0.2',
                                                  fc='#1a1a2e', alpha=0.7))

    # --- Legend ---
    legend_elements = [
        mpatches.Patch(color='#E24B4A', label='Source / Saturated Link (Bottleneck)'),
        mpatches.Patch(color='#1D9E75', label='Sink / Low Utilization Link'),
        mpatches.Patch(color='#8B77DD', label='Core Switch'),
        mpatches.Patch(color='#EF9F27', label='Distribution Switch / High Util. Link'),
        mpatches.Patch(color='#4A90D9', label='Department Access Node'),
        mpatches.Patch(color='#F7E25A', label='Medium Utilization Link'),
    ]
    ax.legend(handles=legend_elements, loc='lower left',
              facecolor='#1a1a2e', edgecolor='#444', labelcolor='white',
              fontsize=9, framealpha=0.9)

    # --- Title ---
    ax.set_title(
        f"Marmara Campus Cloud Network — Maximum Flow Analysis\n"
        f"Maximum Throughput: {flow_value} Mbps  |  "
        f"Source: {SOURCE}  →  Sink: {SINK}",
        color='white', fontsize=14, fontweight='bold', pad=15
    )

    ax.axis('off')
    plt.tight_layout()
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    plt.savefig(save_path, dpi=180, bbox_inches='tight',
                facecolor='#0f1117')
    plt.close()
    print(f"[INFO] Visualization saved to '{save_path}'")


# =============================================================================
# SECTION 7: RESULTS REPORT
# =============================================================================

def generate_report(G: nx.DiGraph, flow_value: float, flow_dict: dict,
                    bottlenecks: list, save_path: str) -> str:
    """
    Generate a plain-text managerial report summarizing:
      - Network statistics
      - Maximum flow result
      - Bottleneck links
      - Per-link flow breakdown
      - Managerial recommendations
    """

    lines = []
    sep = "=" * 70

    lines.append(sep)
    lines.append("  MARMARA CAMPUS CLOUD NETWORK — MAXIMUM FLOW OPTIMIZATION REPORT")
    lines.append(sep)
    lines.append("")

    # Network overview
    lines.append("1. NETWORK OVERVIEW")
    lines.append("-" * 40)
    lines.append(f"   Total Nodes  : {G.number_of_nodes()}")
    lines.append(f"   Total Edges  : {G.number_of_edges()}")
    lines.append(f"   Source Node  : {SOURCE}")
    lines.append(f"   Sink Node    : {SINK}")
    lines.append(f"   Algorithm    : Edmonds-Karp (BFS Ford-Fulkerson)")
    lines.append("")

    # Max flow result
    lines.append("2. MAXIMUM FLOW RESULT")
    lines.append("-" * 40)
    lines.append(f"   ✓ Maximum Throughput : {flow_value} Mbps")
    lines.append(f"   ✓ This is the highest possible data rate from the main")
    lines.append(f"     server to the end-user segment under current infrastructure.")
    lines.append("")

    # Bottleneck analysis
    lines.append("3. BOTTLENECK ANALYSIS (Saturated Links)")
    lines.append("-" * 40)
    if bottlenecks:
        for b in bottlenecks:
            lines.append(f"   ⚠ {b['link']}")
            lines.append(f"     Capacity  : {b['capacity_mbps']} Mbps")
            lines.append(f"     Flow      : {b['flow_mbps']} Mbps")
            lines.append(f"     Util.     : {b['utilization_%']:.1f}%")
            lines.append(f"     Link Type : {b['link_type']}")
            lines.append("")
    else:
        lines.append("   No fully saturated links detected.")
        lines.append("")

    # Per-link flow breakdown
    lines.append("4. FULL EDGE FLOW BREAKDOWN")
    lines.append("-" * 40)
    lines.append(f"   {'Link':<45} {'Flow':>8} {'Capacity':>10} {'Util%':>7}")
    lines.append(f"   {'-'*45} {'-'*8} {'-'*10} {'-'*7}")

    for u, v, data in G.edges(data=True):
        actual_flow = flow_dict[u].get(v, 0)
        capacity = data['capacity']
        util = (actual_flow / capacity * 100) if capacity > 0 else 0
        link_str = f"{u} → {v}"
        status = " ← BOTTLENECK" if actual_flow == capacity and actual_flow > 0 else ""
        lines.append(
            f"   {link_str:<45} {actual_flow:>6.0f}   {capacity:>8}   {util:>5.1f}%{status}"
        )
    lines.append("")

    # Managerial interpretation
    lines.append("5. MANAGERIAL INTERPRETATION & RECOMMENDATIONS")
    lines.append("-" * 40)
    lines.append(f"   Current maximum data throughput is {flow_value} Mbps.")
    lines.append("")
    lines.append("   KEY FINDINGS:")

    if bottlenecks:
        lines.append(f"   • {len(bottlenecks)} bottleneck link(s) detected. These links are fully")
        lines.append("     saturated and directly limit total network performance.")
        lines.append("")
        lines.append("   INVESTMENT PRIORITIES (in order of impact):")
        for i, b in enumerate(bottlenecks, 1):
            lines.append(f"   {i}. Upgrade '{b['link']}' ({b['link_type']})")
            lines.append(f"      Current: {b['capacity_mbps']} Mbps → Recommend: {b['capacity_mbps']*2} Mbps")

    lines.append("")
    lines.append("   STRATEGIC RECOMMENDATIONS:")
    lines.append("   • During peak hours (exam periods, registration days),")
    lines.append("     the current infrastructure may cause service degradation.")
    lines.append("   • Upgrading identified bottleneck links will directly")
    lines.append("     increase the maximum flow and improve user experience.")
    lines.append("   • Consider deploying SD-WAN or traffic shaping policies")
    lines.append("     to prioritize critical academic services during congestion.")
    lines.append("   • The dormitory link (DIST_SWITCH_4 → DEPT_DORMITORY)")
    lines.append("     carries high load — separate residential traffic from")
    lines.append("     academic workloads using VLAN segmentation.")
    lines.append("")
    lines.append(sep)
    lines.append("  END OF REPORT")
    lines.append(sep)

    report_text = "\n".join(lines)

    # Save to file
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    with open(save_path, 'w') as f:
        f.write(report_text)

    print(f"[INFO] Report saved to '{save_path}'")
    return report_text


# =============================================================================
# SECTION 8: MAIN EXECUTION
# =============================================================================

def main():
    print("\n" + "=" * 70)
    print("  Marmara Campus Cloud Network — Maximum Flow Optimization")
    print("=" * 70)

    # Step 1: Load data
    df = load_network_data(DATA_PATH)

    # Step 2: Build graph
    G = build_graph(df)

    # Step 3: Compute maximum flow
    flow_value, flow_dict = compute_max_flow(G, SOURCE, SINK)

    # Step 4: Identify bottlenecks
    bottlenecks = analyze_bottlenecks(G, flow_dict)
    print(f"[INFO] Bottleneck links detected: {len(bottlenecks)}")
    for b in bottlenecks:
        print(f"       ⚠ {b['link']} — {b['capacity_mbps']} Mbps (100% utilized)")

    # Step 5: Visualize
    visualize_network(G, flow_dict, flow_value, VIZ_PATH)

    # Step 6: Generate report
    report = generate_report(G, flow_value, flow_dict, bottlenecks, OUTPUT_PATH)
    print("\n" + report)

    print("\n[DONE] All results saved to the 'results/' directory.")


if __name__ == "__main__":
    main()
