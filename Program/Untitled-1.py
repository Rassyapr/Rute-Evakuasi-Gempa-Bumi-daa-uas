# ==============================================================================
# RUTE EVAKUASI GEMPA BUMI PADA APARTEMEN 10 LANTAI DENGAN 4 JALUR EVAKUASI
# Mata Kuliah : Desain dan Analisis Algoritma (D01 - D13)
# Anggota Tim : Rassya Pratama Ramadhan (2025071021)
#               Fatih Arsa Bayanaka (2025071024)
# ==============================================================================

from collections import deque
import heapq
import json
import time


DEFAULT_CONFIG = {
    "jumlah_lantai": 10,
    "penghuni_per_lantai": 24,
    "jalur": ["A", "B", "C", "D"],
    "kecepatan_horizontal_mps": 1.2,
    "kecepatan_tangga_mps": 0.7,
    "panjang_tangga_antar_lantai_m": 6.0,
    "jarak_keluar_ke_titik_kumpul_m": 30.0,
    "kapasitas_jalur_per_menit": {"A": 60, "B": 60, "C": 60, "D": 60},
    "jarak_koridor_dasar_m": {"A": 15.0, "B": 25.0, "C": 35.0, "D": 45.0},
}

DEFAULT_SCENARIOS = [
    {
        "id": "TC-01",
        "nama": "S1 - Normal (4 Jalur Aktif)",
        "kapasitas_override": {},
        "tangga_terblokir": [],
        "batas_waktu_detik": 600,
    },
    {
        "id": "TC-02",
        "nama": "S2 - Jalur B Terblokir di Bawah Lantai 5",
        "kapasitas_override": {},
        "tangga_terblokir": [("B", 5, 4)],
        "batas_waktu_detik": 900,
    },
    {
        "id": "TC-03",
        "nama": "S3 - Seluruh Jalur Terblokir (Kapasitas 0)",
        "kapasitas_override": {"A": 0, "B": 0, "C": 0, "D": 0},
        "tangga_terblokir": [],
        "batas_waktu_detik": None,
    },
    {
        "id": "TC-04",
        "nama": "Demo - Jalur C Ditutup Mendadak (Kapasitas C = 0)",
        "kapasitas_override": {"C": 0},
        "tangga_terblokir": [],
        "batas_waktu_detik": 900,
    },
]


def build_building(config, kapasitas_override=None, tangga_terblokir=None):
    """Membangun graf berarah berbobot waktu (Dijkstra) dan graf balik (BFS)."""
    n_floors = config["jumlah_lantai"]
    routes = config["jalur"]
    v_h = config["kecepatan_horizontal_mps"]
    v_s = config["kecepatan_tangga_mps"]
    stair_len = config["panjang_tangga_antar_lantai_m"]
    exit_dist = config["jarak_keluar_ke_titik_kumpul_m"]
    corridor_d = config["jarak_koridor_dasar_m"]

    caps = dict(config["kapasitas_jalur_per_menit"])
    if kapasitas_override:
        caps.update(kapasitas_override)

    blocked_stairs = {tuple(item) for item in (tangga_terblokir or [])}

    fwd_weighted = {}
    rev_unweighted = {}
    nodes = {"T"}
    edges = 0

    def ensure(node):
        fwd_weighted.setdefault(node, [])
        rev_unweighted.setdefault(node, [])
        nodes.add(node)

    def add_directed_edge(u, v, weight):
        nonlocal edges
        ensure(u)
        ensure(v)
        fwd_weighted[u].append((v, weight))
        rev_unweighted[v].append(u)
        edges += 1

    ensure("T")
    for j in routes:
        if caps.get(j, 0) <= 0:
            continue
        x_node = f"X_{j}"
        add_directed_edge(x_node, "T", exit_dist / v_h)
        add_directed_edge(f"S_{j}_1", x_node, 0.0)
        for k in range(1, n_floors + 1):
            l_node = f"L{k}"
            s_node = f"S_{j}_{k}"
            # Bug fix #1: sisi koridor berarah dari area hunian L_k ke pintu tangga S_j_k
            add_directed_edge(l_node, s_node, corridor_d[j] / v_h)
            if k > 1 and (j, k, k - 1) not in blocked_stairs:
                add_directed_edge(s_node, f"S_{j}_{k - 1}", stair_len / v_s)

    return fwd_weighted, rev_unweighted, caps, len(nodes), edges


def bfs_reachable(rev_graph, target="T"):
    """BFS mundur dari titik kumpul T -> O(V + E) waktu, O(V) ruang."""
    visited = {target}
    queue = deque([target])
    while queue:
        u = queue.popleft()
        for v in rev_graph.get(u, []):
            if v not in visited:
                visited.add(v)
                queue.append(v)
    return visited


def dijkstra(graph_w, source):
    """Dijkstra dengan min-heap -> O((V + E) log V) waktu, O(V + E) ruang."""
    dist = {node: float("inf") for node in graph_w}
    dist[source] = 0.0
    pq = [(0.0, source)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in graph_w.get(u, []):
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist


def bfs_residual(residual, s, t, parent):
    """BFS pada graf residual Edmonds-Karp dengan validasi cap > 0 (Bug fix #2)."""
    visited = {s}
    queue = deque([s])
    while queue:
        u = queue.popleft()
        for v, cap in residual.get(u, {}).items():
            if v not in visited and cap > 0:
                visited.add(v)
                parent[v] = u
                if v == t:
                    return True
                queue.append(v)
    return False


def edmonds_karp(capacity, s, t):
    """Edmonds-Karp (Max-Flow) -> O(V * E^2) waktu, O(V^2) ruang."""
    residual = {}
    for u, v_map in capacity.items():
        residual.setdefault(u, {})
        for v, cap in v_map.items():
            residual[u][v] = cap
            residual.setdefault(v, {}).setdefault(u, 0)

    flow = 0
    while True:
        parent = {}
        if not bfs_residual(residual, s, t, parent):
            break
        path_flow = float("inf")
        curr = t
        while curr != s:
            prev = parent[curr]
            path_flow = min(path_flow, residual[prev][curr])
            curr = prev
        curr = t
        while curr != s:
            prev = parent[curr]
            residual[prev][curr] -= path_flow
            residual[curr][prev] += path_flow
            curr = prev
        flow += path_flow

    edge_flow = {}
    for u, v_map in capacity.items():
        edge_flow[u] = {}
        for v, cap in v_map.items():
            used = max(0, cap - residual[u][v])
            if used > 0:
                edge_flow[u][v] = used
    return flow, edge_flow


def baseline_nearest_route(config, floor_route_time, reachable_floors):
    """Baseline pembanding: setiap lantai memakai jalur terdekat tanpa memperhatikan kapasitas."""
    people_per_floor = config["penghuni_per_lantai"]
    routes = config["jalur"]
    caps = config["kapasitas_jalur_per_menit"]
    exit_walk = config["jarak_keluar_ke_titik_kumpul_m"] / config["kecepatan_horizontal_mps"]

    alloc = {j: 0 for j in routes}
    max_travel_by_route = {j: 0.0 for j in routes}
    for k in reachable_floors:
        if not floor_route_time.get(k):
            continue
        best_j = min(floor_route_time[k], key=lambda j: floor_route_time[k][j])
        alloc[best_j] += people_per_floor
        travel_t = floor_route_time[k][best_j] + exit_walk
        if travel_t > max_travel_by_route[best_j]:
            max_travel_by_route[best_j] = travel_t

    est_by_route = {}
    for j in routes:
        if caps.get(j, 0) > 0:
            est_by_route[j] = round(max_travel_by_route[j] + (alloc[j] / caps[j]) * 60.0, 1)
    return {
        "alokasi_per_jalur": alloc,
        "estimasi_waktu_detik": max(est_by_route.values()) if est_by_route else None,
    }


def solve_scenario(config, kapasitas_override=None, tangga_terblokir=None):
    t0 = time.perf_counter()
    n_floors = config["jumlah_lantai"]
    people_per_floor = config["penghuni_per_lantai"]
    routes = config["jalur"]

    fwd_w, rev_u, caps, v_count, e_count = build_building(config, kapasitas_override, tangga_terblokir)
    reachable = bfs_reachable(rev_u, "T")

    reachable_floors = [k for k in range(1, n_floors + 1) if f"L{k}" in reachable]
    trapped_floors = [k for k in range(1, n_floors + 1) if f"L{k}" not in reachable]

    floor_route_time = {}
    for k in reachable_floors:
        dist = dijkstra(fwd_w, f"L{k}")
        floor_route_time[k] = {
            j: dist[f"X_{j}"]
            for j in routes
            if f"X_{j}" in dist and dist[f"X_{j}"] < float("inf")
        }

    if not reachable_floors:
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return {
            "V": v_count,
            "E": e_count,
            "lantai_terjangkau": [],
            "lantai_terjebak": trapped_floors,
            "total_penghuni": n_floors * people_per_floor,
            "total_teralokasi": 0,
            "alokasi_per_jalur": {j: 0 for j in routes},
            "bottleneck": None,
            "estimasi_waktu_detik": None,
            "baseline_estimasi_waktu_detik": None,
            "waktu_eksekusi_ms": round(elapsed_ms, 3),
        }

    total_reachable_people = len(reachable_floors) * people_per_floor
    active_routes = [
        j for j in routes
        if caps.get(j, 0) > 0 and any(j in floor_route_time[k] for k in reachable_floors)
    ]
    cap_sum = sum(caps[j] for j in active_routes)
    batches = (total_reachable_people + cap_sum - 1) // cap_sum
    route_quota = {j: caps[j] * batches for j in active_routes}

    capacity = {"SRC": {}, "SNK": {}}
    for k in reachable_floors:
        l_node = f"L{k}"
        capacity["SRC"][l_node] = people_per_floor
        capacity[l_node] = {}
        for j, _ in sorted(floor_route_time[k].items(), key=lambda item: item[1]):
            if j in active_routes:
                capacity[l_node][f"R_{j}"] = people_per_floor
    for j in active_routes:
        capacity[f"R_{j}"] = {"SNK": route_quota[j]}

    flow, edge_flow = edmonds_karp(capacity, "SRC", "SNK")
    alloc = {j: edge_flow.get(f"R_{j}", {}).get("SNK", 0) for j in routes}

    exit_walk = config["jarak_keluar_ke_titik_kumpul_m"] / config["kecepatan_horizontal_mps"]
    route_estimates = {}
    for j in active_routes:
        used_floors = [k for k in reachable_floors if edge_flow.get(f"L{k}", {}).get(f"R_{j}", 0) > 0]
        candidate_floors = used_floors if used_floors else [k for k in reachable_floors if j in floor_route_time[k]]
        max_travel = max(floor_route_time[k][j] + exit_walk for k in candidate_floors)
        queue_time = (alloc[j] / caps[j]) * 60.0
        route_estimates[j] = round(max_travel + queue_time, 1)

    bottleneck = max(route_estimates, key=lambda j: (alloc[j], route_estimates[j])) if route_estimates else None
    est_time = max(route_estimates.values()) if route_estimates else None
    base_res = baseline_nearest_route(config, floor_route_time, reachable_floors)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    return {
        "V": v_count,
        "E": e_count,
        "lantai_terjangkau": reachable_floors,
        "lantai_terjebak": trapped_floors,
        "total_penghuni": n_floors * people_per_floor,
        "total_teralokasi": flow,
        "alokasi_per_jalur": alloc,
        "estimasi_per_jalur_detik": route_estimates,
        "bottleneck": bottleneck,
        "estimasi_waktu_detik": est_time,
        "baseline_estimasi_waktu_detik": base_res["estimasi_waktu_detik"],
        "waktu_eksekusi_ms": round(elapsed_ms, 3),
    }


def run_all():
    print("=== 1. EVALUASI SKENARIO UTAMA (D01-D08) ===")
    for sk in DEFAULT_SCENARIOS:
        res = solve_scenario(
            DEFAULT_CONFIG,
            kapasitas_override=sk.get("kapasitas_override"),
            tangga_terblokir=sk.get("tangga_terblokir"),
        )
        print(f"\n[{sk['id']}] {sk['nama']}")
        print(json.dumps(res, indent=2, ensure_ascii=False))

    print("\n=== 2. UJI SKALA GEDUNG (5, 10, 20, 40, 80 LANTAI) ===")
    scaling = []
    for n_fl in [5, 10, 20, 40, 80]:
        cfg = dict(DEFAULT_CONFIG)
        cfg["jumlah_lantai"] = n_fl
        r = solve_scenario(cfg)
        scaling.append({
            "lantai": n_fl,
            "penghuni": r["total_penghuni"],
            "teralokasi": r["total_teralokasi"],
            "est_waktu_s": r["estimasi_waktu_detik"],
            "eksekusi_ms": r["waktu_eksekusi_ms"],
        })
    print(json.dumps(scaling, indent=2, ensure_ascii=False))

    print("\n=== 3. SIMULASI LIVE DEMO (TUTUP JALUR C MENDADAK) ===")
    demo_res = solve_scenario(DEFAULT_CONFIG, kapasitas_override={"C": 0})
    print(json.dumps(demo_res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    run_all()