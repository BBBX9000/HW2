#!/usr/bin/env python3
"""
Servidor HTTP para sistema de monitoramento ambiental.
Responsabilidades:
- Receber dados JSON via HTTP POST (/ingest)
- Salvar em SQLite
- Servir Dashboard simples (/dashboard)
"""
import json
import sqlite3
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import threading
from datetime import datetime,timezone
import logging

# ================= Configurações =================
DB_FILE = "readings.db"
HTTP_HOST = "0.0.0.0"
HTTP_PORT = 8000
MAX_SHOW = 50  # quantidade de leituras recentes a exibir

# Configuração de logs
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

# ================= Banco de Dados =================
def init_db():
    """Cria tabela de leituras se não existir"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS readings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        node_id TEXT,
        ts TEXT,
        payload TEXT,
        created_at TEXT
    )
    """)
    conn.commit()
    conn.close()
    logging.info("Banco de dados inicializado.")

def save_reading(node_id, ts, payload_dict):
    """Salva uma leitura no banco"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO readings (node_id, ts, payload, created_at) VALUES (?, ?, ?, ?)",
              (node_id, ts, json.dumps(payload_dict), datetime.utcnow().isoformat() + "Z"))
    conn.commit()
    conn.close()

def fetch_recent(limit=MAX_SHOW):
    """Retorna leituras mais recentes do banco"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT id, node_id, ts, payload, created_at FROM readings ORDER BY id DESC LIMIT ?", (limit,))
    rows = c.fetchall()
    conn.close()
    results = []
    for r in rows:
        payload = json.loads(r[3])
        results.append({
            "id": r[0],
            "node_id": r[1],
            "ts": r[2],
            "payload": payload,
            "created_at": r[4]
        })
    return results

# ================= Handler HTTP =================
class SimpleHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _set_headers(self, status=200, content_type="text/html; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.end_headers()

    # ================= POST /ingest =================
    def do_POST(self):
        if self.path == "/ingest":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length).decode("utf-8")
            try:
                data = json.loads(body)
                node_id = data.get("node_id", "unknown")
                ts = data.get("timestamp", datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
)
                save_reading(node_id, ts, data)
                logging.info(f"Recebido: {node_id} @ {ts}")
                self._set_headers(200, "application/json; charset=utf-8")
                self.wfile.write(json.dumps({"status": "ok"}).encode("utf-8"))
            except Exception as e:
                logging.exception("Erro ao processar POST /ingest")
                self._set_headers(400, "application/json; charset=utf-8")
                self.wfile.write(json.dumps({"status": "error", "msg": str(e)}).encode("utf-8"))
        else:
            self._set_headers(404)
            self.wfile.write(b"Not Found")

    # ================= GET /dashboard =================
    def do_GET(self):
        if self.path == "/" or self.path.startswith("/dashboard"):
            readings = fetch_recent()
            html = ["<html><head><meta charset='utf-8'><title>Dashboard</title></head><body>"]
            html.append("<h2>Dashboard de Monitoramento Ambiental</h2>")
            html.append(f"<p>Hora do servidor: {datetime.now(timezone.utc).isoformat().replace('+00:00','Z')}</p>")
            html.append("<table border='1' cellpadding='5' cellspacing='0'>")
            html.append("<tr><th>ID</th><th>Node</th><th>Timestamp</th><th>Temp (°C)</th><th>Hum (%)</th><th>Poeira (µg/m³)</th></tr>")
            for r in readings:
                payload = r["payload"]
                html.append("<tr>")
                html.append(f"<td>{r['id']}</td>")
                html.append(f"<td>{r['node_id']}</td>")
                html.append(f"<td>{r['ts']}</td>")
                html.append(f"<td>{payload.get('temperature_c', '')}</td>")
                html.append(f"<td>{payload.get('humidity_pct', '')}</td>")
                html.append(f"<td>{payload.get('dust_ug_m3', '')}</td>")
                html.append("</tr>")
            html.append("</table>")
            html.append("<p>Dados simulados. Atualize a página para ver novas leituras.</p>")
            html.append("</body></html>")
            body = "\n".join(html).encode("utf-8")
            self._set_headers(200, "text/html; charset=utf-8")
            self.wfile.write(body)
        else:
            self._set_headers(404)
            self.wfile.write(b"Not Found")

# ================= Execução do servidor =================
def run_server():
    init_db()
    server = ThreadingHTTPServer((HTTP_HOST, HTTP_PORT), SimpleHandler)
    logging.info(f"Servidor HTTP rodando em http://{HTTP_HOST}:{HTTP_PORT}/dashboard")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logging.info("Servidor encerrado pelo usuário")
        server.server_close()

if __name__ == "__main__":
    run_server()
