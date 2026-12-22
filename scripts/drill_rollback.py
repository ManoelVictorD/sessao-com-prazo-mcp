"""Drill de rollback exercitado (ESP-10, baseline A163).

Sobe o servidor MCP real em loopback (versao anterior saudavel, provada
pelo /healthz), publica uma versao defeituosa por cima (processo que
responde 500 no /healthz), o health-check reprova a versao defeituosa,
o rollback republica a versao anterior e a saude e verificada de novo.
O RTO e medido da deteccao da falha ate o /healthz saudavel. Sai com
codigo diferente de zero se a deteccao ou o rollback falharem, para
reprovar o CI. Sem rede externa: tudo em 127.0.0.1, porta efemera.
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

STUB_DEFEITUOSO = """
from http.server import BaseHTTPRequestHandler, HTTPServer
import sys


class Manipulador(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(500)
        self.end_headers()
        self.wfile.write(b"versao defeituosa")

    def log_message(self, *args):
        pass


HTTPServer(("127.0.0.1", int(sys.argv[1])), Manipulador).serve_forever()
"""


def porta_livre() -> int:
    with socket.socket() as soquete:
        soquete.bind(("127.0.0.1", 0))
        return int(soquete.getsockname()[1])


def saudavel(porta: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{porta}/healthz", timeout=2) as resposta:
            return resposta.status == 200
    except (urllib.error.URLError, OSError):
        return False


def esperar_saude(porta: int, limite_s: float = 15.0) -> bool:
    fim = time.monotonic() + limite_s
    while time.monotonic() < fim:
        if saudavel(porta):
            return True
        time.sleep(0.05)
    return False


def subir_anterior(porta: int) -> subprocess.Popen[bytes]:
    ambiente = dict(os.environ)
    ambiente["PYTHONPATH"] = str(RAIZ / "src")
    return subprocess.Popen(  # noqa: S603 argv fixo, sem shell, so porta inteira
        [
            sys.executable,
            "-m",
            "sessao_com_prazo_mcp",
            "--host",
            "127.0.0.1",
            "--porta",
            str(porta),
        ],
        cwd=RAIZ,
        env=ambiente,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def subir_defeituoso(porta: int) -> subprocess.Popen[bytes]:
    return subprocess.Popen(  # noqa: S603 argv fixo, sem shell, so porta inteira
        [sys.executable, "-c", STUB_DEFEITUOSO, str(porta)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def encerrar(processo: subprocess.Popen[bytes]) -> None:
    processo.terminate()
    try:
        processo.wait(timeout=5)
    except subprocess.TimeoutExpired:
        processo.kill()
        processo.wait(timeout=5)


def main() -> int:
    porta = porta_livre()
    anterior = subir_anterior(porta)
    try:
        if not esperar_saude(porta):
            print("RESULTADO: FALHA (versao anterior nao subiu saudavel)")
            return 1
        print("deploy da versao anterior: saudavel (/healthz 200)")
    finally:
        encerrar(anterior)

    defeituoso = subir_defeituoso(porta)
    try:
        time.sleep(0.3)
        inicio = time.monotonic()
        if saudavel(porta):
            print("RESULTADO: FALHA (health-check nao reprovou a defeituosa)")
            return 1
        print("falha injetada detectada: health-check reprovou a versao defeituosa")
    finally:
        encerrar(defeituoso)

    restaurado = subir_anterior(porta)
    try:
        if not esperar_saude(porta):
            print("RESULTADO: FALHA (rollback nao restaurou a saude)")
            return 1
        rto = time.monotonic() - inicio
        print("rollback concluido: /healthz saudavel de novo")
        print(f"RTO_SEGUNDOS: {rto:.3f}")
        print("RESULTADO: PASSA")
        return 0
    finally:
        encerrar(restaurado)


if __name__ == "__main__":
    raise SystemExit(main())
