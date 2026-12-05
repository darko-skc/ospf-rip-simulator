# OSPF & RIP Routing Simulator

Simulador web interactivo para visualizar topologías de red y comparar el comportamiento de los protocolos de enrutamiento **OSPF** y **RIP**, incluyendo mecanismos de seguridad como cifrado **Fernet** y verificación de integridad mediante firmas **HMAC-SHA256**.

## Características principales

* **Topologías interactivas:** Soporte para redes de 6 y 12 nodos.
* **Comparación de protocolos:** Cálculo de rutas óptimas con OSPF y RIP.
* **Simulación de eventos:** Saturación de enlaces, activación/desactivación de routers y detección de manipulación de mensajes (LSA).
* **Seguridad en paquetes:** Cifrado simétrico con `Fernet` y validación de integridad con `HMAC-SHA256`.

## Requisitos previos

* Python 3.8 o superior
* `pip` y `git`

## Instalación

1. **Clonar el repositorio:**
   ```bash
   git clone [https://github.com/darko-skc/ospf-rip-simulator.git](https://github.com/darko-skc/ospf-rip-simulator.git)
   cd ospf-rip-simulator
   ```

2. **Crear y activar un entorno virtual (recomendado):**

   * **Linux / macOS (Bash/Zsh):**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```
   * **Linux (Fish):**
     ```fish
     python3 -m venv venv
     source venv/bin/activate.fish
     ```
   * **Windows (PowerShell):**
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```

3. **Instalar las dependencias:**
   ```bash
   pip install -r requirements.txt
   ```
   
## Ejecución

1. Inicia el servidor de Flask desde la raíz del proyecto:
   ```bash
   python app.py
   ```

2. Abre tu navegador e ingresa a:
   ```text
   [http://127.0.0.1:5000](http://127.0.0.1:5000)
   ```
