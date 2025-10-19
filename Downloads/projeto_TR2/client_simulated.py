#!/usr/bin/env python3
"""
Simulador de nós sensores LoRa
- Gera dados de temperatura, umidade e poeira
- Envia via UDP para o gateway
"""

import socket
import json
import time
import random
from datetime import datetime, timezone
import logging

# ================= Configurações =================
GATEWAY_IP = "127.0.0.1"  # IP do gateway
GATEWAY_PORT = 17000      # porta UDP do gateway
NUM_NODES = 3             # número de nós simulados
SEND_INTERVAL = 5          # segundos entre leituras de cada nó

# Configuração de logs
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

# ================= Socket UDP =================
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# ================= Loop de simulação =================
try:
    while True:
        for node_id in range(1, NUM_NODES + 1):
            # Gerar dados aleatórios
            payload = {
                "node_id": f"node-{node_id:02d}",
                "temperature_c": round(random.uniform(20.0, 30.0), 1),
                "humidity_pct": round(random.uniform(40.0, 70.0), 1),
                "dust_ug_m3": round(random.uniform(5.0, 20.0), 1),
                "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

            }

            # Enviar via UDP para o gateway
            message = json.dumps(payload).encode("utf-8")
            sock.sendto(message, (GATEWAY_IP, GATEWAY_PORT))
            logging.info(f"Enviado: {payload}")

        time.sleep(SEND_INTERVAL)

except KeyboardInterrupt:
    logging.info("Simulador encerrado pelo usuário")
