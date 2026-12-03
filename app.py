from flask import Flask, render_template, request, jsonify
import router_generator as mr

app = Flask(__name__)

# Coordenadas fijas
TOP_6 = {
    "R0": (-300, 0),
    "R1": (0, -140),
    "R2": (-150, 110),
    "R3": (0, 110),
    "R4": (150, 110),
    "R5": (300, 0),
}

TOP_12 = {
    "R0": (-420, 0),
    "R1": (-220, -160), "R2": (-220, 0),   "R3": (-220, 160),
    "R4": (-60, -80),   "R5": (100, -160), "R6": (-60, 80),
    "R7": (-60, 180),   "R8": (100, 30),   "R9": (240, -60),
    "R10": (240, 140),  "R11": (420, 0),
}

# Topologia por defecto
state = {
    "size": 12,
    "source": "R0",
    "target": "R11",
    "G": mr.create_graph(mr.topology_12),
    "down_routers": set(),
}

def build_network():
    G = state["G"]
    down = state["down_routers"]

    # Topologia a mostrar
    if state["size"] == 6:
        top_map = TOP_6
    elif state["size"] == 12:
        top_map = TOP_12
    
    
    # Creando un submapa con los routers activos 
    active_nodes = []
    
    for router in G.nodes():
        if router not in down:
            active_nodes.append(router)

    G_active = G.subgraph(active_nodes)
    
    # Calculando rutas con los routers activos
    ospf = mr.routing_dijkstra(G_active, state["source"], state["target"])
    rip = mr.routing_bellman_ford(G_active, state["source"], state["target"])
    
    # Nodos y enlaces
    nodes = []
    for router in G.nodes():
        pos_x, pos_y = top_map[router]
        nodes.append({
            "id": router,
            "label": router,
            "x": pos_x,
            "y": pos_y,
            })
    edges = []
    for router_a, router_b, data in G.edges(data=True):
        edges.append({
            "from": router_a,
            "to": router_b,
            "label": str(data["weight"]),
            })

    return {
        "nodes": nodes,
        "edges": edges,
        "ospf" : ospf,
        "rip" : rip
    }

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/state")
def get_state():
    return jsonify(build_network())

@app.route("/api/set_topology", methods=["POST"])
def set_topology():
    size = int(request.json["size"])

    if size == 12:
        state["size"] = 12
        state["source"] = request.json["source"]
        state["target"] = request.json["target"]
        state["G"] = mr.create_graph(mr.topology_12)
    else:
        state["size"] = 6
        state["source"] = request.json["source"]
        state["target"] = request.json["target"]
        state["G"] = mr.create_graph(mr.topology_6)
    return jsonify(build_network())

if __name__ == "__main__":
    app.run(debug=True)
