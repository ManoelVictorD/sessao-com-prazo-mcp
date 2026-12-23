"""HTTP real: initialize sob teto, autenticação, origem, host e carga."""

import http.client
import json
import threading

import pytest

from sessao_com_prazo_mcp import rate_limit, tools
from sessao_com_prazo_mcp.http_server import criar_servidor
from sessao_com_prazo_mcp.sessoes import Configuracao, GovernadorSessoes


@pytest.fixture()
def servidor():
    rate_limit.limpar()
    gov = GovernadorSessoes(
        Configuracao(teto=2, teto_por_cliente=2, ocioso_segundos=300.0, vida_maxima_segundos=3600.0)
    )
    tools.configurar_governador(gov)
    token_teste = "segredo-de-teste"  # noqa: S105 - token fictício do teste local
    srv = criar_servidor("127.0.0.1", 0, gov, token=token_teste, origens=frozenset({"https://app.exemplo"}))
    fio = threading.Thread(target=srv.serve_forever, daemon=True)
    fio.start()
    yield srv.server_address[1], gov
    srv.shutdown()
    srv.server_close()


def chamar(porta, metodo, caminho, corpo=None, cabecalhos=None):
    conexao = http.client.HTTPConnection("127.0.0.1", porta, timeout=5)
    dados = json.dumps(corpo) if corpo is not None else None
    headers = {"Content-Type": "application/json", "Authorization": "Bearer segredo-de-teste"}
    headers.update(cabecalhos or {})
    conexao.request(metodo, caminho, body=dados, headers=headers)
    resposta = conexao.getresponse()
    bruto = resposta.read()
    conexao.close()
    return resposta.status, dict(resposta.getheaders()), json.loads(bruto) if bruto else None


def initialize(porta, **cabecalhos):
    return chamar(
        porta,
        "POST",
        "/mcp",
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        cabecalhos,
    )


def test_fluxo_completo_e_teto_429(servidor):
    porta, gov = servidor
    status, cab, corpo = initialize(porta)
    assert status == 200 and corpo["result"]["serverInfo"]["name"] == "sessao-com-prazo-mcp"
    sid = cab["Mcp-Session-Id"]
    status, _, corpo = chamar(
        porta, "POST", "/mcp", {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, {"Mcp-Session-Id": sid}
    )
    assert status == 200 and len(corpo["result"]["tools"]) == 6
    status, _, corpo = chamar(
        porta,
        "POST",
        "/mcp",
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "metricas_sessoes", "arguments": {}}},
        {"Mcp-Session-Id": sid},
    )
    texto = json.loads(corpo["result"]["content"][0]["text"])
    assert texto["metricas"]["sessoes_ativas"] == 1
    initialize(porta)
    status, cab, corpo = initialize(porta)
    assert status == 429 and cab["Retry-After"] == "30"
    assert gov.metricas()["recusadas"] == 1
    status, _, _ = chamar(porta, "DELETE", "/mcp", None, {"Mcp-Session-Id": sid})
    assert status == 204
    status, _, _ = initialize(porta)
    assert status == 200


def test_sem_sessao_ou_sessao_falsa_erro_generico(servidor):
    porta, _ = servidor
    for cab in [{}, {"Mcp-Session-Id": "x" * 40}]:
        status, _, corpo = chamar(porta, "POST", "/mcp", {"jsonrpc": "2.0", "id": 1, "method": "ping"}, cab)
        assert status == 404 and corpo["error"]["message"] == "sessão inválida ou expirada"
        assert "x" * 40 not in json.dumps(corpo)


def test_autenticacao_origem_e_host(servidor):
    porta, _ = servidor
    status, _, _ = chamar(porta, "GET", "/metricas", None, {"Authorization": "Bearer errado"})
    assert status == 401
    status, _, _ = initialize(porta, Origin="https://malicioso.exemplo")
    assert status == 403
    status, _, _ = initialize(porta, Origin="https://app.exemplo")
    assert status == 200
    status, _, _ = initialize(porta, Host="rebinding.exemplo")
    assert status == 403


def test_corpo_tipo_e_metodo(servidor):
    porta, _ = servidor
    conexao = http.client.HTTPConnection("127.0.0.1", porta, timeout=5)
    conexao.request(
        "POST",
        "/mcp",
        body="x" * 70_000,
        headers={"Content-Type": "application/json", "Authorization": "Bearer segredo-de-teste"},
    )
    assert conexao.getresponse().status == 413
    conexao.close()
    status, _, _ = chamar(
        porta, "POST", "/mcp", {"jsonrpc": "2.0", "method": "initialize"}, {"Content-Type": "text/plain"}
    )
    assert status == 415
    status, _, corpo = chamar(porta, "GET", "/healthz", None, {"Authorization": ""})
    assert status == 200 and corpo["ok"] is True
    status, _, _ = chamar(porta, "GET", "/mcp")
    assert status == 405
    status, _, _ = chamar(porta, "GET", "/nada")
    assert status == 404


def test_token_obrigatorio_fora_de_loopback():
    with pytest.raises(ValueError, match="token"):
        criar_servidor("0.0.0.0", 0, GovernadorSessoes())  # noqa: S104 - só constrói, não escuta


def test_carga_http_initialize_respeita_teto(servidor):
    porta, gov = servidor
    resultados = []
    trava = threading.Lock()

    def tentar():
        status, _, _ = initialize(porta)
        with trava:
            resultados.append(status)

    fios = [threading.Thread(target=tentar) for _ in range(30)]
    for fio in fios:
        fio.start()
    for fio in fios:
        fio.join()
    assert resultados.count(200) == 2
    assert resultados.count(429) == 28
    assert gov.metricas()["sessoes_ativas"] == 2


def test_ping_notificacao_e_metricas(servidor):
    porta, _ = servidor
    _, cab, _ = initialize(porta)
    sid = cab["Mcp-Session-Id"]
    status, _, corpo = chamar(
        porta, "POST", "/mcp", {"jsonrpc": "2.0", "id": 9, "method": "ping"}, {"Mcp-Session-Id": sid}
    )
    assert status == 200 and corpo["result"]["sessao"]["chamadas"] >= 1
    status, _, corpo = chamar(
        porta, "POST", "/mcp", {"jsonrpc": "2.0", "method": "notifications/initialized"}, {"Mcp-Session-Id": sid}
    )
    assert status == 202 and corpo is None
    status, _, corpo = chamar(porta, "GET", "/metricas")
    assert status == 200 and corpo["metricas"]["sessoes_ativas"] == 1
    status, _, _ = chamar(porta, "DELETE", "/outra", None, {"Mcp-Session-Id": sid})
    assert status == 404
    status, _, _ = chamar(porta, "DELETE", "/mcp", None, {"Mcp-Session-Id": "x" * 40})
    assert status == 404


def test_json_rpc_invalido_e_metodo_desconhecido(servidor):
    porta, _ = servidor
    conexao = http.client.HTTPConnection("127.0.0.1", porta, timeout=5)
    conexao.request(
        "POST",
        "/mcp",
        body="{quebrado",
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + "segredo-de-teste"},
    )
    assert conexao.getresponse().status == 400
    conexao.close()
    status, _, _ = chamar(porta, "POST", "/mcp", {"id": 1, "method": "initialize"})
    assert status == 400
    _, cab, _ = initialize(porta)
    sid = cab["Mcp-Session-Id"]
    status, _, corpo = chamar(
        porta, "POST", "/mcp", {"jsonrpc": "2.0", "id": 1, "method": "metodo/inventado"}, {"Mcp-Session-Id": sid}
    )
    assert status == 400 and corpo["error"]["code"] == -32601
    status, _, _ = chamar(porta, "POST", "/fora", {"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert status == 404


def test_tools_call_variantes_e_erros(servidor):
    porta, _ = servidor
    _, cab, _ = initialize(porta)
    sid = cab["Mcp-Session-Id"]

    def call(nome, args):
        return chamar(
            porta,
            "POST",
            "/mcp",
            {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": nome, "arguments": args}},
            {"Mcp-Session-Id": sid},
        )

    for nome, args in [
        ("saude_sessoes", {}),
        ("simular_carga_sessoes", {"tentativas": 100, "teto": 10}),
        ("consultar_valor_publico", {"chave": "recusas"}),
        ("explicar_caso", {}),
        ("consultar_auditoria", {"limite": 5}),
    ]:
        status, _, corpo = call(nome, args)
        assert status == 200, nome
        assert json.loads(corpo["result"]["content"][0]["text"])["ok"] is True
    status, _, _ = call("ferramenta_inventada", {})
    assert status == 400
    status, _, _ = call("simular_carga_sessoes", {"tentativas": "muitas"})
    assert status == 400


def test_engano_de_cache_e_confusao_de_caminho(servidor):
    """ESP-11: sufixo estatico em rota autenticada nao vaza nem cacheia."""
    porta, _ = servidor
    status, cab, _ = initialize(porta)
    assert status == 200 and cab["Cache-Control"] == "no-store"
    for caminho in ("/mcp.css", "/metricas.css", "/mcp/extra.css"):
        status, cab, corpo = chamar(porta, "GET", caminho)
        assert status == 404, caminho
        assert cab["Cache-Control"] == "no-store", caminho
        assert "Mcp-Session-Id" not in cab, caminho
