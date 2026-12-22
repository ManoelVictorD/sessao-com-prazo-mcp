"""Sincroniza a base do caso para o pacote e para a demonstração."""

import argparse
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ORIGEM = RAIZ / "data" / "caso.json"
DESTINOS = [RAIZ / "src" / "sessao_com_prazo_mcp" / "data" / "caso.json", RAIZ / "docs" / "data" / "caso.json"]


def main() -> int:
    analisador = argparse.ArgumentParser()
    analisador.add_argument("--check", action="store_true")
    argumentos = analisador.parse_args()
    conteudo = ORIGEM.read_bytes()
    divergentes = [d for d in DESTINOS if not d.exists() or d.read_bytes() != conteudo]
    if argumentos.check:
        if divergentes:
            print("sync_demo_data FALHOU: cópias divergentes")
            return 1
        print("sync_demo_data OK")
        return 0
    for destino in DESTINOS:
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(conteudo)
    print("sync_demo_data: cópias sincronizadas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
