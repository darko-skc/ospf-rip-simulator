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
    "size": 6,
    "source": "R0",
    "target": "R5",
    "G": mr.create_graph(mr.topology_6),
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

        if router in down:
            color = "#ef4444"
        else: 
            color = "#3b82f6"

        nodes.append({
            "id": router,
            "label": router,
            "color": color,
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
        state["source"] = request.json["source"].strip().upper()
        state["target"] = request.json["target"].strip().upper()
        state["G"] = mr.create_graph(mr.topology_12)
        state["down_routers"] = set()
    else:
        state["size"] = 6
        state["source"] = request.json["source"].strip().upper()
        state["target"] = request.json["target"].strip().upper()
        state["G"] = mr.create_graph(mr.topology_6)
        state["down_routers"] = set()
    return jsonify(build_network())

@app.route("/api/saturate", methods=["POST"])
def saturate():
    G = state["G"]
    node_a = request.json["node_a"].strip().upper()
    node_b = request.json["node_b"].strip().upper()
    new_cost = 50
    
    if G.has_edge(node_a,node_b):
        G[node_a][node_b]['weight'] = new_cost
    
    return jsonify(build_network())

@app.route("/api/down", methods=["POST"])
def down():
    G = state["G"]
    router = request.json["router"].strip().upper() 
    
    if router in G:
        if router in state["down_routers"]:
            state["down_routers"].remove(router)
        else:
            state["down_routers"].add(router)

    return jsonify(build_network())

@app.route("/api/lsa", methods=["POST"])
def lsa():    
    G = state["G"]
    router_1 = request.json["router_1"].strip().upper()
    router_2 = request.json["router_2"].strip().upper()
    new_cost = int(request.json["new_cost"])
    fake_lsa_option = request.json["fake_lsa_option"]

    if fake_lsa_option == "True":
        sent_signature = mr.router_security("sign", router_1, router_2, new_cost)

    elif fake_lsa_option == "False":
        sent_signature = "Firma_falsa"
    
    is_ok, msg, real_signature = mr.router_security("validate", router_1, router_2, new_cost, sent_signature)
    
    if is_ok:
        G.add_edge(router_1, router_2, weight=new_cost)

    res = build_network()
    res["real_signature"] = real_signature
    res["sent_signature"] = sent_signature
    res["msg"] = msg

    return jsonify(res)

@app.route("/api/data", methods=["POST"])
def data():
    message = request.json["message"]
    encrypted_option = request.json["encrypted_option"]

    content = mr.data_security("encrypt",message)

    if encrypted_option == "True":
        content['encrypted_data'] += b'a'

    sent_sign, decrypted_data = mr.data_security("validate",content)
    
    res = {}
    res["encrypted_data"] = content['encrypted_data'].decode("utf-8")
    res["real_sign"] = content['hash_signature']
    res["sent_sign"] = sent_sign 
    res["decrypted_data"] = decrypted_data

    return jsonify(res)

if __name__ == "__main__":
    app.run(debug=True)
