"""Servidor local do ARA 547 — só 127.0.0.1:5470, só stdlib."""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import __version__
from .core import analisar_par, auditar_html, demo, simulacoes
from .web import PAGINA

PORTA = 5470


class Manipulador(BaseHTTPRequestHandler):
    def log_message(self, *args):  # silêncio no terminal
        pass

    def _json(self, obj, status=200):
        corpo = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        if self.path == "/":
            corpo = PAGINA.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)
        elif self.path == "/api/health":
            self._json({"ok": True, "agente": "ara547", "versao": __version__,
                        "porta": PORTA})
        elif self.path == "/api/demo":
            self._json(demo())
        else:
            self._json({"erro": "rota desconhecida"}, 404)

    def do_POST(self):
        try:
            tamanho = int(self.headers.get("Content-Length", 0))
            dados = json.loads(self.rfile.read(tamanho) or b"{}")
        except (ValueError, json.JSONDecodeError):
            return self._json({"erro": "JSON inválido"}, 400)
        try:
            if self.path == "/api/contraste":
                frente, fundo = dados["frente"], dados["fundo"]
                resultado = analisar_par(frente, fundo)
                resultado["simulacoes"] = simulacoes(frente, fundo)
                self._json(resultado)
            elif self.path == "/api/auditar":
                self._json(auditar_html(str(dados.get("html", ""))))
            else:
                self._json({"erro": "rota desconhecida"}, 404)
        except (KeyError, ValueError) as exc:
            self._json({"erro": str(exc)}, 400)


def servir(porta: int = PORTA) -> None:
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)
    print(f"ARA 547 — Acessibilidade em http://127.0.0.1:{porta} (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
