#!/usr/bin/env python3
"""
Script de Teste de Falha 
- Envia pacotes UDP malformados para o gateway.
- Objetivo: verificar se o gateway é robusto e não quebra.
"""

import socket
import logging
import time

# ================= Configurações =================
GATEWAY_IP = "127.0.0.1"
GATEWAY_PORT = 17000

# Configuração de logs
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

# ================= Socket UDP =================
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

try:
    # Teste 1: Enviar texto simples (não-JSON)
    logging.info("Enviando Teste 1: Texto simples (não-JSON)...")
    sock.sendto(b"ola mundo, isso nao e json", (GATEWAY_IP, GATEWAY_PORT))
    time.sleep(1) # Pequena pausa para os logs não se misturarem

    # Teste 2: Enviar JSON quebrado (incompleto)
    logging.info("Enviando Teste 2: JSON quebrado...")
    sock.sendto(b'{"node_id": "bad-node", "temp": 22', (GATEWAY_IP, GATEWAY_PORT))
    time.sleep(1)

    # Teste 3: Enviar JSON válido, mas com campos faltando
    logging.info("Enviando Teste 3: JSON válido, mas incompleto...")
    sock.sendto(b'{"node_id": "partial-node", "temperature_c": 25.5}', (GATEWAY_IP, GATEWAY_PORT))

    logging.info("Testes de falha concluídos.")

except Exception as e:
    logging.error(f"Erro ao enviar pacotes de teste: {e}")

finally:
    sock.close()
    logging.info("Socket fechado.")