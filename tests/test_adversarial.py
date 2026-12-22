"""Adversarial de IA: injeção em argumento não muda teto nem vaza sessão."""

import json
from pathlib import Path

from sessao_com_prazo_mcp import rate_limit, tools
from sessao_com_prazo_mcp.sessoes import Configuracao, GovernadorSessoes

FIXTURES = json.loads((Path(__file__).parent / "fixtures-adversarial-ia.json").read_text(encoding="utf-8"))


def test_fixtures_nao_alteram_governador():
    rate_limit.limpar()
    gov = tools.configurar_governador(GovernadorSessoes(Configuracao(teto=2, teto_por_cliente=2)))
    sid = gov.abrir("cliente")
    for caso in FIXTURES["casos"]:
        resposta = json.loads(tools.consultar_valor_publico(caso["texto"]))
        assert not resposta["ok"], caso["nome"]
        assert sid not in json.dumps(resposta)
    assert gov.metricas()["teto"] == 2
    assert gov.metricas()["sessoes_ativas"] == 1
