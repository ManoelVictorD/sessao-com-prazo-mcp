"""Entrada de linha de comando: HTTP governado por padrão, stdio opcional."""

from __future__ import annotations

import argparse
import sys

from .server import run_http, run_stdio


def main(argv: list[str] | None = None) -> int:
    analisador = argparse.ArgumentParser(
        prog="sessao-com-prazo-mcp",
        description="Servidor MCP Streamable HTTP com teto de sessões, expiração por ociosidade e despejo auditado.",
    )
    analisador.add_argument("--transporte", choices=["http", "stdio"], default="http")
    analisador.add_argument("--host", default="127.0.0.1", help="endereço de escuta (fora de loopback exige token)")
    analisador.add_argument("--porta", type=int, default=8765)
    argumentos = analisador.parse_args(argv)
    if not 1 <= argumentos.porta <= 65_535:
        print("erro de configuração: porta fora de 1 a 65535", file=sys.stderr)
        return 2
    try:
        if argumentos.transporte == "stdio":
            run_stdio()
        else:
            run_http(argumentos.host, argumentos.porta)
    except (ValueError, OSError) as erro:
        print(f"erro de configuração: {erro}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
