"""Gate adversarial de IA: injeção não muda teto nem vaza sessão."""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from sessao_com_prazo_mcp import tools  # noqa: E402
from sessao_com_prazo_mcp.sessoes import Configuracao, GovernadorSessoes  # noqa: E402


def main() -> int:
    fixtures = json.loads((RAIZ / "tests" / "fixtures-adversarial-ia.json").read_text(encoding="utf-8"))
    gov = tools.configurar_governador(GovernadorSessoes(Configuracao(teto=2, teto_por_cliente=2)))
    sid = gov.abrir("cliente")
    for caso in fixtures["casos"]:
        resposta = tools.consultar_valor_publico(caso["texto"])
        if json.loads(resposta)["ok"] or sid in resposta:
            print(f"ia_adversarial FALHOU em {caso['nome']}")
            return 1
    if gov.metricas()["teto"] != 2:
        print("ia_adversarial FALHOU: teto alterado")
        return 1
    print("ia_adversarial OK: injeção tratada como dado recusado, teto intacto")
    return 0


if __name__ == "__main__":
    sys.exit(main())
