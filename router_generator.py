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
    
def main():
    
    topology_select = int(input("Ingrese la topologia a analizar:(6 o 12):"))
    message = input("Ingrese el mensaje a ser enviado: ")
    encrypted_option = input("Desea alterar la data(S/N): ").strip().upper()
    saturate_option = input("Desea saturar un enlace (S/N): ").strip().upper()
    down_router_option = input("Desea dar de baja un router (S/N): ").strip().upper()
    fake_lsa_option = input("Desea enviar una LSA falsa (S/N): ").strip().upper()

    if topology_select == 6:
        source = "R0"
        target = "R5"
        base_topology = topology_6
    elif topology_select == 12:
        source = "R0"
        target = "R11"
        base_topology = topology_12
    else:
        print("Ingresa una topologia correcta")

    G = create_graph(base_topology)
    routing_dijkstra(G, source, target)
    routing_bellman_ford(G, source, target)

    content = data_security("encrypt",message)
    print("Data cifrada: ", content['encrypted_data'])
    print("Firma HMAC: ", content['hash_signature'])

    if encrypted_option == "S":
        
        content['encrypted_data'] += b'a'  
        ok, decrypted_data = data_security("validate",content)
        print(decrypted_data)

    elif encrypted_option == "N":

        ok, decrypted_data = data_security("validate",content)
        print('Firma valida, mensaje íntegro')
        print(f'Data desencriptada: {decrypted_data}')

    else:
        print("Ingresa la opcion correcta")

    if saturate_option == "S":
        node_a = input("NODO A a saturar: (ej. R2): ")
        node_b = input("NODO B a suturar: (ej. R3): ")
        print(G.has_edge(node_a,node_b))
        if G.has_edge(node_a,node_b):
            new_cost = int(input(f'Costo actual {G[node_a][node_b]['weight']}. Nuevo costo: '))
            G[node_a][node_b]['weight'] = new_cost
            print(f'Enlace saturado ahora con costo: 50')
            print('Nueva ruta:')
            routing_dijkstra(G, source, target)
            routing_bellman_ford(G, source, target)
        else:
            print('No existe el enlace')

    if down_router_option == "S":
        router = input("Router a dar de baja: ")
        if router in G:
            G.remove_node(router)
            print(f'Router {router} dado de baja')
            routing_dijkstra(G, source, target)
            routing_bellman_ford(G, source, target)
        else:
            print('No existe el router')
    
    if fake_lsa_option == "S":
        print("Inyectar ruta falsa: ")
        router_a = input("Router A: ").strip().upper()
        router_b = input("Router B: ").strip().upper()
        fake_cost = int(input("Costo: "))
        
        is_ok, msg, real_signature = router_security("validate", router_a, router_b, fake_cost, "firma_falsa")
        print(msg)

    elif fake_lsa_option == "N":
        print("Inyectar ruta legitima")
        router_a = input("Router A: ").strip().upper()
        router_b = input("Router B: ").strip().upper()
        new_cost = int(input("Nuevo costo: "))

        signature = router_security("sign", router_a, router_b, new_cost)
        is_ok, msg, real_singature = router_security("validate", router_a, router_b, new_cost, signature)
        print(msg)

        if is_ok:
            G.add_edge(router_a, router_b, weight=new_cost)

    routing_dijkstra(G, source, target)
    routing_bellman_ford(G, source, target)

if __name__ == "__main__":
    main()
