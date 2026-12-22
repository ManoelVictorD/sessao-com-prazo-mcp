"""Frescor da base do caso: falha quando a validade vence."""

import json
import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def main() -> int:
    caso = json.loads((RAIZ / "data" / "caso.json").read_text(encoding="utf-8"))
    validade = date.fromisoformat(caso["validade_ate"])
    hoje = date.today()
    if hoje > validade:
        print(f"check_frescor FALHOU: base venceu em {validade}, revisar a fonte e renovar")
        return 1
    print(f"check_frescor OK: base {caso['versao']} válida até {validade} (hoje {hoje})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
