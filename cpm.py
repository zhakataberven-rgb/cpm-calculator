"""
Critical Path Method (CPM) Calculator
-------------------------------------
Give it a list of activities (name, duration, predecessors). It prints the
earliest/latest times, the float of every activity, the critical path(s) and the
project duration, and it draws the network diagram.

Run:    python cpm.py
Needs:  pip install networkx matplotlib
"""
import networkx as nx
import matplotlib
matplotlib.use("Agg")           # remove this line if you want a pop-up window
import matplotlib.pyplot as plt


def cpm(activities):
    """activities: {name: (duration, [predecessor names])}"""
    G = nx.DiGraph()
    for a, (dur, preds) in activities.items():
        G.add_node(a, dur=dur)
        for p in preds:
            G.add_edge(p, a)
    if not nx.is_directed_acyclic_graph(G):
        raise ValueError("The precedence relations contain a cycle.")
    order = list(nx.topological_sort(G))

    # forward pass
    ES, EF = {}, {}
    for a in order:
        ES[a] = max((EF[p] for p in G.predecessors(a)), default=0)
        EF[a] = ES[a] + G.nodes[a]["dur"]
    T = max(EF.values())

    # backward pass
    LF, LS = {}, {}
    for a in reversed(order):
        LF[a] = min((LS[s] for s in G.successors(a)), default=T)
        LS[a] = LF[a] - G.nodes[a]["dur"]

    slack = {a: LS[a] - ES[a] for a in order}
    critical = [a for a in order if slack[a] == 0]

    # every longest path (there can be several critical paths)
    CG = G.subgraph(critical)
    starts = [a for a in critical if CG.in_degree(a) == 0]
    ends = [a for a in critical if CG.out_degree(a) == 0]
    paths = [p for s in starts for e in ends for p in nx.all_simple_paths(CG, s, e)]
    paths = [p for p in paths if sum(G.nodes[a]["dur"] for a in p) == T]
    return G, ES, EF, LS, LF, slack, critical, paths, T


def report(activities):
    G, ES, EF, LS, LF, slack, critical, paths, T = cpm(activities)
    print(f"{'Act':<5}{'Dur':>4}{'ES':>5}{'EF':>5}{'LS':>5}{'LF':>5}{'Float':>7}  Critical")
    for a in nx.topological_sort(G):
        print(f"{a:<5}{G.nodes[a]['dur']:>4}{ES[a]:>5}{EF[a]:>5}{LS[a]:>5}{LF[a]:>5}"
              f"{slack[a]:>7}  {'YES' if slack[a] == 0 else ''}")
    print("\nProject duration:", T)
    for p in paths:
        print("Critical path:", " -> ".join(p))
    return G, ES, EF, LS, LF, slack, critical, paths, T


def draw(activities, filename="network.png"):
    G, ES, EF, LS, LF, slack, critical, paths, T = cpm(activities)
    # layer = earliest start, so the picture reads left to right in time
    layers = {}
    for a in G.nodes:
        layers.setdefault(ES[a], []).append(a)
    pos = {}
    for k, x in enumerate(sorted(layers)):
        col = layers[x]
        for r, a in enumerate(col):
            pos[a] = (k * 2.2, -(r - (len(col) - 1) / 2) * 1.6)
    fig, ax = plt.subplots(figsize=(10, 5))
    colours = ["#d62728" if a in critical else "#4c78a8" for a in G.nodes]
    nx.draw_networkx_edges(G, pos, ax=ax, arrows=True, arrowsize=18, width=1.6,
                           edge_color="#888", node_size=2300)
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=colours, node_size=2300)
    nx.draw_networkx_labels(G, pos, ax=ax, font_color="white", font_weight="bold",
                            labels={a: f"{a}\n({G.nodes[a]['dur']})" for a in G.nodes})
    for a, (x, y) in pos.items():
        ax.text(x, y - 0.42, f"ES {ES[a]} | EF {EF[a]}", ha="center", fontsize=7)
    ax.set_title(f"Network diagram: critical path in red, duration {T}")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(filename, dpi=150)
    print("Saved", filename)


if __name__ == "__main__":
    # activity: (duration in weeks, [predecessors])
    activities = {
        "A": (3, []),
        "B": (4, ["A"]),
        "C": (2, ["A"]),
        "D": (5, ["B"]),
        "E": (1, ["C"]),
        "F": (2, ["D", "E"]),
    }
    report(activities)
    draw(activities)
