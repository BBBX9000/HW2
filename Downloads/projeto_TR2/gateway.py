    #!/usr/bin/env python3
"""
Gateway LoRa → IP (simulação via UDP)
- Recebe dados simulados via UDP
- Envia JSON para servidor HTTP
"""

import socket
import json
import requests
from datetime import datetime,timezone
import logging

# ================= Configurações =================
UDP_IP = "0.0.0.0"       # escuta em qualquer IP
UDP_PORT = 17000         # porta para simular LoRa
SERVER_URL = "http://localhost:8000/ingest"  # endpoint do servidor
BUFFER_SIZE = 1024       # tamanho máximo do pacote UDP

# Configuração de logs
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

# ================= Socket UDP =================
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((UDP_IP, UDP_PORT))
logging.info(f"Gateway rodando na porta UDP {UDP_PORT}, enviando para {SERVER_URL}")

# ================= Loop principal =================
while True:
    try:
        # Recebe pacote do "sensor" (simulado via UDP)
        data_bytes, addr = sock.recvfrom(BUFFER_SIZE)
        data_str = data_bytes.decode("utf-8")
        logging.info(f"Recebido do {addr}: {data_str}")

        # Tenta converter para JSON
        try:
            payload = json.loads(data_str)
        except json.JSONDecodeError:
            logging.warning("Pacote inválido, ignorando")
            continue

        # Adiciona timestamp do gateway
        if "timestamp" not in payload:
            payload["timestamp"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

        # Envia para o servidor via HTTP POST
        try:
            response = requests.post(SERVER_URL, json=payload, timeout=10)
            if response.status_code == 200:
                logging.info(f"Enviado para servidor: {payload}")
            else:
                logging.warning(f"Falha ao enviar para servidor: {response.status_code}")
        except requests.RequestException as e:
            logging.error(f"Erro ao enviar para servidor: {e}")

    except KeyboardInterrupt:
        logging.info("Gateway encerrado pelo usuário")
        break
