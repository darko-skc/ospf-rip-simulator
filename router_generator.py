import time, hmac, hashlib
import networkx as nx
from cryptography.fernet import Fernet

# Variables
CIPHER_KEY = Fernet.generate_key()
FERNET_DATA = Fernet(CIPHER_KEY)
DATA_HMAC = b'Clave_para_mensajes_2026'
ROUTER_HMAC = b'Clave_para_router_2026'

# Costos de los enlaces
topology_6 = [
    ("R0", "R1", 15), ("R0", "R2", 2),
    ("R1", "R2", 8),  ("R1", "R3", 10), ("R1", "R4", 9), ("R1", "R5", 15),
    ("R2", "R3", 2),  ("R2", "R4", 7),
    ("R3", "R4", 2),  ("R3", "R5", 6),
    ("R4", "R5", 2),
]

topology_12 = [
    ("R0", "R1", 12), ("R0", "R2", 2),  ("R0", "R3", 5),
    ("R1", "R4", 10), ("R1", "R5", 14),
    ("R2", "R4", 3),  ("R2", "R6", 2),
    ("R3", "R6", 4),  ("R3", "R7", 3),
    ("R4", "R5", 4),  ("R4", "R8", 3),
    ("R5", "R9", 12), ("R5", "R11", 15),
    ("R6", "R7", 5),  ("R6", "R8", 2),
    ("R7", "R10", 3),
    ("R8", "R9", 2),  ("R8", "R10", 4),
    ("R9", "R11", 2),
    ("R10", "R11", 3),
]



# Crear grafo no dirigido (Registra el enlace en ambos sentidos)
def create_graph(topology): 
    G = nx.Graph()
    G.add_weighted_edges_from(topology)
    return G


# Algoritmo Dijkstra
def routing_dijkstra(G, source, target):

    best_route = nx.dijkstra_path(G, source=source, target=target)
    print(best_route)
    total_cost = nx.dijkstra_path_length(G, source=source, target=target)
    print(total_cost)

    return {"route": best_route, "cost": total_cost}

# Algoritmo Bellman-Ford
def routing_bellman_ford(G, source, target):

    best_route = nx.bellman_ford_path(G, source=source, target=target, weight=None)
    print(best_route)
    total_jumps = nx.bellman_ford_path_length(G, source=source, target=target, weight=None)
    print(total_jumps)
    total_cost = nx.path_weight(G, best_route, weight="weight")
    print(total_cost)

    return {"route": best_route, "cost": total_cost, "jumps": total_jumps}


# Encriptacion de datos y validacion de Hash
def data_security(action, data):
    
    if action == "encrypt":
        # Cifrar la data
        encrypted_data = FERNET_DATA.encrypt(data.encode("utf-8"))
        # Firmar el payload
        hash_signature = hmac.new(DATA_HMAC, encrypted_data, hashlib.sha256).hexdigest()
        
        return{
            "encrypted_data": encrypted_data,
            "hash_signature": hash_signature
        }

    elif action == "validate":
        encrypted_data = data["encrypted_data"]
        signature_received = data["hash_signature"]
        
        hash_signature = hmac.new(DATA_HMAC, encrypted_data, hashlib.sha256).hexdigest()

        if signature_received == hash_signature:
            decrypted_data = FERNET_DATA.decrypt(encrypted_data).decode("utf-8")
            return hash_signature , decrypted_data
        else:
            return hash_signature , 'Firma inválida, mensaje alterado'

def router_security(action, router_a, router_b, cost, signature=""):
    route_payload = f"{router_a}-{router_b}-{cost}".encode()
    real_signature = hmac.new(ROUTER_HMAC, route_payload, hashlib.sha256).hexdigest()

    if action == "sign":
        return real_signature
    elif action == "validate":
        if real_signature == signature:
            return True, "Firma válida. Ruta actualizada.", real_signature
        else:
            return False, "Firma inválida. Ruta rechazada.", real_signature
    
