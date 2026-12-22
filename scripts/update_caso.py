"""Renova a validade da base apos revisao manual da fonte.

Não inventa fato novo: só estende a validade e sincroniza as cópias.
A revisao da fonte e humana e fica registrada no commit.
"""

import json
import sys
from datetime import date, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def main() -> int:
    caminho = RAIZ / "data" / "caso.json"
    caso = json.loads(caminho.read_text(encoding="utf-8"))
    hoje = date.today()
    caso["gerado_em"] = hoje.isoformat()
    caso["validade_ate"] = (hoje + timedelta(days=30)).isoformat()
    caso["versao"] = hoje.strftime("%Y.%m.%d")
    caminho.write_text(json.dumps(caso, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(f"update_caso: validade renovada ate {caso['validade_ate']}, rode sync_demo_data.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
