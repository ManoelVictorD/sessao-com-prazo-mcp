"""Passada ESP-08 a ESP-14 de 31/12/2026 (baseline A200).

ESP-14 (MC/DC, NPR 7150.2D): decisão crítica de expiração em
``GovernadorSessoes._expirar``: vencida = ociosidade atingida OU vida
máxima atingida. Tabela com ociosidade de 10 s e vida máxima de
100 s: nenhum dos dois mantém a sessão; só ociosidade expira; só
vida máxima expira (com toque recente); os dois juntos expiram.
Cada condição muda o resultado sozinha: 2 de 2 provadas.

ESP-10 (SRE caixa-preta e caixa-branca): o sintoma visto de fora
(sessão recusada ou expirada) tem causa interna nomeada nas métricas
e nos eventos do governador, conferidos aqui sem rede.

ESP-12 (SSDF PW.5.1): padrão versionado e família S do Ruff presentes.
"""

from pathlib import Path

from sessao_com_prazo_mcp.sessoes import Configuracao, GovernadorSessoes

RAIZ = Path(__file__).resolve().parents[1]


def _gov() -> GovernadorSessoes:
    return GovernadorSessoes(
        Configuracao(
            teto=4,
            teto_por_cliente=4,
            ocioso_segundos=10.0,
            vida_maxima_segundos=100.0,
            despejo_apos_ocioso_segundos=5.0,
        )
    )


def test_mcdc_nenhuma_condicao_mantem_sessao() -> None:
    gov = _gov()
    gov.abrir("cliente-a", agora=0.0)
    assert gov.varrer(agora=5.0) == 0
    assert gov.metricas(agora=5.0)["sessoes_ativas"] == 1


def test_mcdc_so_ociosidade_expira() -> None:
    gov = _gov()
    gov.abrir("cliente-a", agora=0.0)
    assert gov.varrer(agora=10.0) == 1
    eventos = gov.eventos()
    assert eventos[-1]["motivo"] == "ociosidade atingida"


def test_mcdc_so_vida_maxima_expira_com_toque_recente() -> None:
    gov = _gov()
    sessao = gov.abrir("cliente-a", agora=0.0)
    for instante in range(9, 100, 9):
        gov.tocar(sessao, agora=float(instante))
    assert gov.varrer(agora=100.0) == 1
    eventos = gov.eventos()
    assert eventos[-1]["motivo"] == "vida máxima atingida"


def test_mcdc_as_duas_condicoes_expiram() -> None:
    gov = _gov()
    gov.abrir("cliente-a", agora=0.0)
    assert gov.varrer(agora=200.0) == 1
    assert gov.metricas(agora=200.0)["expiradas"] == 1


def test_caixa_preta_e_caixa_branca_do_mesmo_sintoma() -> None:
    gov = _gov()
    gov.abrir("cliente-a", agora=0.0)
    gov.varrer(agora=10.0)
    metricas = gov.metricas(agora=10.0)
    assert metricas["sessoes_ativas"] == 0
    assert metricas["expiradas"] == 1
    assert gov.eventos()[-1]["tipo"] == "expirada"


def test_padrao_codificacao_segura_cobrado() -> None:
    padrao = (RAIZ / "docs" / "CODIFICACAO-SEGURA.md").read_text(encoding="utf-8")
    assert "PW.5.1" in padrao
    assert "token_urlsafe" in padrao
    pyproject = (RAIZ / "pyproject.toml").read_text(encoding="utf-8")
    assert '"S"' in pyproject
