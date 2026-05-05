# Marmara University Campus Cloud Network — Maximum Flow Optimization

> **Course:** Management Information Systems (MIS)
> **Model:** Maximum Flow Problem
> **Algorithm:** Edmonds-Karp (BFS-based Ford-Fulkerson)
> **University Context:** Marmara University, Turkiye

---

## 1. Real-World Problem Context

Marmara University operates a large-scale campus cloud infrastructure serving thousands of students, academics, and administrative staff across multiple faculties, dormitories, and administrative buildings. During critical periods — such as exam weeks, course registration days, or online final exams — the demand for network bandwidth increases dramatically.

The university's IT department needs to understand the **maximum possible data throughput** from the central data center to end users, and identify which network links are acting as **bottlenecks** that limit overall performance. Without this analysis, IT planners cannot make informed decisions about where to invest in infrastructure upgrades.

---

## 2. Problem Definition

**Decision Problem:**
> *What is the maximum amount of data (in Mbps) that can flow from Marmara University's main cloud server to the aggregated end-user segment, given the bandwidth constraints of each network link?*

**Secondary Questions:**
- Which network links are fully saturated (bottlenecks)?
- What is the utilization rate of each link?
- Which links should be prioritized for capacity upgrades?

**Objective:** Maximize total data throughput from `MAIN_SERVER` to `USER_SEGMENT`.

---

## 3. Network Model

This project models Marmara University's campus network as a **directed weighted graph**:

```
MAIN_SERVER ──→ Core Switches ──→ Distribution Switches ──→ Dept. Access Nodes ──→ USER_SEGMENT
   (Source)        (Transit)            (Transit)                 (Transit)              (Sink)
```

| Model Component | Network Interpretation |
|---|---|
| **Source Node** | Central cloud/data center (MAIN_SERVER) |
| **Sink Node** | Aggregated end-user access point (USER_SEGMENT) |
| **Intermediate Nodes** | Core switches, distribution switches, department nodes |
| **Directed Edges** | One-way data paths between network equipment |
| **Edge Capacity** | Maximum bandwidth in Mbps each link can carry |
| **Flow** | Actual data traffic assigned to each link |

---

## 4. Nodes and Edges

### Nodes (12 total)

| Node ID | Role | Description |
|---|---|---|
| `MAIN_SERVER` | **Source** | Central cloud server / data center |
| `CORE_SWITCH_A` | Transit | Backbone core switch A |
| `CORE_SWITCH_B` | Transit | Backbone core switch B |
| `DIST_SWITCH_1` | Transit | Distribution switch serving Engineering Faculty |
| `DIST_SWITCH_2` | Transit | Distribution switch serving Management Faculty |
| `DIST_SWITCH_3` | Transit | Distribution switch serving Library & Admin |
| `DIST_SWITCH_4` | Transit | Distribution switch serving Dormitories |
| `DEPT_ENGINEERING` | Transit | Engineering Faculty access layer |
| `DEPT_MANAGEMENT` | Transit | Management Faculty access layer |
| `DEPT_LIBRARY` | Transit | Library & Administrative buildings access layer |
| `DEPT_DORMITORY` | Transit | Student Dormitory access layer |
| `USER_SEGMENT` | **Sink** | Aggregated end-user segment |

### Edges (17 total)

| Source | Target | Capacity (Mbps) | Link Type |
|---|---|---|---|
| MAIN_SERVER | CORE_SWITCH_A | 1000 | Fiber |
| MAIN_SERVER | CORE_SWITCH_B | 800 | Fiber |
| CORE_SWITCH_A | DIST_SWITCH_1 | 500 | Fiber |
| CORE_SWITCH_A | DIST_SWITCH_2 | 400 | Fiber |
| CORE_SWITCH_A | CORE_SWITCH_B | 300 | Ethernet (redundancy) |
| CORE_SWITCH_B | DIST_SWITCH_2 | 450 | Fiber |
| CORE_SWITCH_B | DIST_SWITCH_3 | 350 | Fiber |
| CORE_SWITCH_B | DIST_SWITCH_4 | 600 | Fiber |
| DIST_SWITCH_1 | DEPT_ENGINEERING | 250 | Ethernet |
| DIST_SWITCH_1 | DEPT_LIBRARY | 100 | Ethernet |
| DIST_SWITCH_2 | DEPT_MANAGEMENT | 200 | Ethernet |
| DIST_SWITCH_3 | DEPT_LIBRARY | 150 | Wi-Fi Backhaul |
| DIST_SWITCH_4 | DEPT_DORMITORY | 400 | Ethernet |
| DEPT_ENGINEERING | USER_SEGMENT | 250 | Ethernet |
| DEPT_MANAGEMENT | USER_SEGMENT | 200 | Ethernet |
| DEPT_LIBRARY | USER_SEGMENT | 150 | Wi-Fi Backhaul |
| DEPT_DORMITORY | USER_SEGMENT | 400 | Ethernet |

> **Data Assumptions:** All capacity values are hypothetical but realistically proportioned based on typical university network architectures. Fiber backbone links carry higher capacities (500–1000 Mbps), while access-layer ethernet links are more constrained (100–400 Mbps), and Wi-Fi backhaul is the most limited (150 Mbps).

---

## 5. Selected Algorithm

**Algorithm:** Edmonds-Karp (BFS-based Ford-Fulkerson)

| Property | Value |
|---|---|
| Type | Maximum Flow |
| Strategy | Augmenting Path via Breadth-First Search (BFS) |
| Time Complexity | O(V × E²) |
| NetworkX Function | `nx.maximum_flow(..., flow_func=edmonds_karp)` |

**Why Edmonds-Karp over basic Ford-Fulkerson?**
- BFS guarantees finding the **shortest augmenting path** at each iteration
- This prevents worst-case exponential behaviour of the basic DFS-based version
- Polynomial time complexity makes it suitable for real network analysis

**Key Concepts:**
- **Augmenting Path:** A path from source to sink with remaining capacity
- **Bottleneck:** The minimum capacity edge on an augmenting path
- **Max-Flow Min-Cut Theorem:** Maximum flow equals the minimum capacity cut separating source and sink

---

## 6. Python Implementation

### Project Structure

```
mis-network-optimization-project/
│
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
│
├── data/
│   └── network_data.csv               # Edge list with capacities
│
├── src/
│   └── solution.py                    # Main Python script
│
├── notebooks/
│   └── analysis.ipynb                 # Jupyter Notebook with step-by-step analysis
│
├── results/
│   ├── network_visualization.png      # Generated network graph
│   └── solution_output.txt            # Text report with results
│
└── references/
    └── references.md                  # Academic references
```

### Key Libraries

| Library | Purpose |
|---|---|
| `networkx` | Graph construction and max-flow algorithm |
| `matplotlib` | Network visualization |
| `pandas` | CSV data loading and processing |

### Core Code Flow

```python
# 1. Load edge data from CSV
df = load_network_data('data/network_data.csv')

# 2. Build directed graph with capacity attributes
G = build_graph(df)

# 3. Run Edmonds-Karp maximum flow
flow_value, flow_dict = nx.maximum_flow(G, 'MAIN_SERVER', 'USER_SEGMENT',
                                         capacity='capacity',
                                         flow_func=edmonds_karp)

# 4. Identify saturated (bottleneck) links
bottlenecks = analyze_bottlenecks(G, flow_dict)

# 5. Visualize and report
visualize_network(G, flow_dict, flow_value, ...)
generate_report(G, flow_value, flow_dict, bottlenecks, ...)
```

---

## 7. Results

**Maximum Flow: 1000 Mbps**

This means Marmara University's cloud infrastructure can deliver at most **1000 Mbps** of aggregate data throughput from the main server to end users under the current network configuration.

### Bottleneck Links Identified

| Link | Capacity | Flow | Utilization |
|---|---|---|---|
| DIST_SWITCH_1 → DEPT_ENGINEERING | 250 Mbps | 250 Mbps | **100%** |
| DIST_SWITCH_2 → DEPT_MANAGEMENT | 200 Mbps | 200 Mbps | **100%** |
| DIST_SWITCH_4 → DEPT_DORMITORY | 400 Mbps | 400 Mbps | **100%** |
| DEPT_ENGINEERING → USER_SEGMENT | 250 Mbps | 250 Mbps | **100%** |
| DEPT_MANAGEMENT → USER_SEGMENT | 200 Mbps | 200 Mbps | **100%** |
| DEPT_LIBRARY → USER_SEGMENT | 150 Mbps | 150 Mbps | **100%** |
| DEPT_DORMITORY → USER_SEGMENT | 400 Mbps | 400 Mbps | **100%** |

### Underutilized Links

| Link | Capacity | Utilization |
|---|---|---|
| CORE_SWITCH_A → CORE_SWITCH_B | 300 Mbps | **0%** |
| CORE_SWITCH_B → DIST_SWITCH_2 | 450 Mbps | **0%** |
| CORE_SWITCH_B → DIST_SWITCH_3 | 350 Mbps | **14.3%** |

---

## 8. Managerial Interpretation

### Key Findings

1. **The access layer is the primary constraint.** While the backbone fiber links (MAIN_SERVER → CORE switches) have ample spare capacity (55–56% utilization), the final-mile connections to departments and dormitories are completely saturated. This is a classic "last mile problem" in network design.

2. **The dormitory segment is the single largest consumer.** The DEPT_DORMITORY path carries 400 Mbps — 40% of total flow — driven by high residential usage (streaming, online gaming, personal cloud services).

3. **The Library/Admin Wi-Fi backhaul is fragile.** At only 150 Mbps with 100% utilization, the wireless backhaul serving the library is a weak point. Any additional demand (e.g., a large lecture hall going online) would create severe congestion.

4. **Redundancy links are unused.** The CORE_SWITCH_A → CORE_SWITCH_B inter-core link carries 0 Mbps, and CORE_SWITCH_B → DIST_SWITCH_2 is also unused. This means load balancing between core switches is not being fully leveraged.

### Strategic Recommendations

| Priority | Action | Expected Impact |
|---|---|---|
| 🔴 High | Replace ethernet access links to departments with fiber (10G) | Removes all access-layer bottlenecks |
| 🔴 High | Replace Library Wi-Fi backhaul with dedicated fiber link | Eliminates weakest link in the network |
| 🟡 Medium | Implement SD-WAN for dynamic load balancing across core links | Better utilization of underused redundancy links |
| 🟡 Medium | Separate dormitory traffic onto a dedicated VLAN/ISP connection | Reduces academic network congestion |
| 🟢 Low | Deploy QoS (Quality of Service) policies | Prioritize exam/academic traffic during peak hours |

---

## 9. How to Run the Code

### Prerequisites

```bash
pip install -r requirements.txt
```

### Run the Main Script

```bash
# From the project root directory:
python src/solution.py
```

### Expected Output

- Console: Network stats, max flow result, bottleneck summary
- `results/network_visualization.png` — Color-coded network graph
- `results/solution_output.txt` — Full text report

### Run the Jupyter Notebook

```bash
jupyter notebook notebooks/analysis.ipynb
```

---

## 10. References

See [`references/references.md`](references/references.md) for full academic references.

Key sources:
- Ford, L.R. & Fulkerson, D.R. (1956). Maximal flow through a network.
- Edmonds, J. & Karp, R.M. (1972). Theoretical improvements in algorithmic efficiency for network flow problems.
- NetworkX Documentation: https://networkx.org/documentation/stable/
