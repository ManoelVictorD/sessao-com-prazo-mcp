"""Ferramentas: métrica, simulação, caso e auditoria sem sessão em claro."""

import json
import os
import stat

import pytest

from sessao_com_prazo_mcp import auditoria, rate_limit, server, tools
from sessao_com_prazo_mcp.sanitize import validar_texto
from sessao_com_prazo_mcp.sessoes import Configuracao, GovernadorSessoes


@pytest.fixture(autouse=True)
def limpar():
    rate_limit.limpar()
    auditoria.limpar()
    tools.configurar_governador(GovernadorSessoes(Configuracao(teto=4, teto_por_cliente=4)))
    yield


def test_metricas_e_saude():
    tools.governador().abrir("cliente")
    metricas = json.loads(tools.metricas_sessoes())
    assert metricas["metricas"]["sessoes_ativas"] == 1
    saude = json.loads(tools.saude_sessoes())
    assert saude["ok"] and len(saude["garantias"]) == 5
    assert saude["limites"]["teto_padrao"] == 64


def test_simulacao_e_bordas():
    resultado = json.loads(tools.simular(500, 64))
    assert resultado["simulacao"]["limite_segurou"] is True
    assert not json.loads(tools.simular(0, 64))["ok"]
    assert not json.loads(tools.simular(10, 0))["ok"]


def test_valores_publicos_e_caso():
    caso = json.loads(tools.explicar_caso())
    assert caso["cve"]["id"] == "CVE-2026-59490"
    assert caso["cve"]["severidade"] is None
    assert caso["cve"]["versoes_afetadas"] is None
    assert caso["base_versao"] == "2026.12.22"
    assert json.loads(tools.consultar_valor_publico("checklist_sessao"))["ok"]
    assert not json.loads(tools.consultar_valor_publico("../../etc/passwd"))["ok"]


def test_auditoria_sem_sessao_em_claro():
    sid = tools.governador().abrir("cliente")
    tools.metricas_sessoes()
    resposta = json.loads(tools.consultar_auditoria())
    assert sid not in json.dumps(resposta)
    assert resposta["eventos_sessao"][-1]["tipo"] == "criada"
    assert not json.loads(tools.consultar_auditoria(0))["ok"]


def test_ferramentas_do_servidor():
    assert json.loads(server.metricas_sessoes())["ok"]
    assert json.loads(server.saude_sessoes())["ok"]
    assert json.loads(server.simular_carga_sessoes(100, 10))["ok"]
    assert json.loads(server.consultar_valor_publico("recusas"))["ok"]
    assert json.loads(server.explicar_caso())["ok"]
    assert json.loads(server.consultar_auditoria(5))["ok"]


def test_configurar_de_ambiente():
    gov = tools.configurar_de_ambiente(
        {
            "SESSAO_COM_PRAZO_TETO": "9",
            "SESSAO_COM_PRAZO_TETO_CLIENTE": "3",
            "SESSAO_COM_PRAZO_POLITICA": "despejar_ociosa",
        }
    )
    assert gov.configuracao.teto == 9 and gov.configuracao.politica == "despejar_ociosa"
    with pytest.raises(ValueError):
        tools.configurar_de_ambiente({"SESSAO_COM_PRAZO_POLITICA": "outra"})


def test_auditoria_em_arquivo_0600(tmp_path, monkeypatch):
    destino = tmp_path / "auditoria.log"
    monkeypatch.setenv("SESSAO_COM_PRAZO_AUDITORIA", str(destino))
    auditoria.registrar(permitido=True, ferramenta="metricas_sessoes", motivo="ok", caminho="segredo", bytes_lidos=1)
    assert stat.S_IMODE(os.stat(destino).st_mode) == 0o600
    assert "segredo" not in destino.read_text(encoding="utf-8")
    with pytest.raises(ValueError):
        auditoria.ultimos(0)


def test_limite_de_chamadas_e_texto():
    for _ in range(120):
        assert rate_limit.permitir("x", agora=1000.0)
    assert not rate_limit.permitir("x", agora=1000.0)
    assert rate_limit.permitir("x", agora=1061.0)
    with pytest.raises(ValueError):
        validar_texto("a" * 501)
    with pytest.raises(ValueError):
        validar_texto("invisível\u200b")
    with pytest.raises(ValueError):
        validar_texto(123)  # type: ignore[arg-type]
