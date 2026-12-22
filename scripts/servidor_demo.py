"""Servidor estático local para medição da demonstração.

Abre o arquivo uma unica vez pelo descritor e confere o tipo no
descritor aberto, sem checar existencia antes de ler.
"""

import mimetypes
import os
import stat
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

RAIZ = Path(__file__).resolve().parents[1] / "docs"


class Manipulador(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        caminho = unquote(urlparse(self.path).path)
        if caminho == "/":
            caminho = "/index.html"
        alvo = (RAIZ / caminho.lstrip("/")).resolve()
        if RAIZ.resolve() not in alvo.parents and alvo != RAIZ.resolve():
            self.send_error(403)
            return
        try:
            descritor = os.open(alvo, os.O_RDONLY)
        except OSError:
            self.send_error(404)
            return
        try:
            if not stat.S_ISREG(os.fstat(descritor).st_mode):
                self.send_error(404)
                return
            conteudo = os.read(descritor, 5_000_000)
        finally:
            os.close(descritor)
        tipo = mimetypes.guess_type(str(alvo))[0] or "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(conteudo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(conteudo)

    def log_message(self, formato: str, *args: object) -> None:
        pass


def servir(porta: int = 0) -> ThreadingHTTPServer:
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)
    return servidor
