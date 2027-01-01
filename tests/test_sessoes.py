"""Governador: teto, ociosidade, vida máxima, despejo e métrica."""

import threading

import pytest

from sessao_com_prazo_mcp.sessoes import (
    Configuracao,
    GovernadorSessoes,
    SessaoInvalida,
    TetoAtingido,
    simular_carga,
)


def gov(**kwargs):
    base = {"teto": 3, "teto_por_cliente": 3, "ocioso_segundos": 100.0, "vida_maxima_segundos": 1000.0}
    base.update(kwargs)
    return GovernadorSessoes(Configuracao(**base))


def test_teto_global_recusa_e_conta():
    g = gov()
    ids = [g.abrir(f"c{i}", agora=0.0) for i in range(3)]
    assert len(set(ids)) == 3
    with pytest.raises(TetoAtingido):
        g.abrir("c9", agora=1.0)
    m = g.metricas(agora=1.0)
    assert m["sessoes_ativas"] == 3 and m["recusadas"] == 1 and m["pico_ativas"] == 3
    assert m["ocupacao_percentual"] == 100.0


def test_teto_por_cliente():
    g = gov(teto=10, teto_por_cliente=2)
    g.abrir("mesmo", agora=0.0)
    g.abrir("mesmo", agora=0.0)
    with pytest.raises(TetoAtingido):
        g.abrir("mesmo", agora=0.0)
    g.abrir("outro", agora=0.0)
    assert g.metricas(agora=0.0)["sessoes_ativas"] == 3


def test_expira_por_ociosidade_e_libera_vaga():
    g = gov()
    sid = g.abrir("c", agora=0.0)
    g.tocar(sid, agora=50.0)
    with pytest.raises(SessaoInvalida):
        g.tocar(sid, agora=151.0)
    m = g.metricas(agora=151.0)
    assert m["sessoes_ativas"] == 0 and m["expiradas"] == 1
    assert g.eventos()[-1]["tipo"] == "expirada"


def test_vida_maxima_mesmo_com_atividade():
    g = gov(ocioso_segundos=100.0, vida_maxima_segundos=250.0)
    sid = g.abrir("c", agora=0.0)
    for instante in (90.0, 180.0, 240.0):
        g.tocar(sid, agora=instante)
    with pytest.raises(SessaoInvalida):
        g.tocar(sid, agora=251.0)
    assert g.eventos()[-1]["motivo"] == "vida máxima atingida"


def test_despejo_da_mais_ociosa_auditado_sem_id_em_claro():
    g = gov(teto=2, teto_por_cliente=2, politica="despejar_ociosa", despejo_apos_ocioso_segundos=60.0)
    velha = g.abrir("a", agora=0.0)
    nova = g.abrir("b", agora=30.0)
    terceira = g.abrir("c", agora=70.0)
    with pytest.raises(SessaoInvalida):
        g.tocar(velha, agora=71.0)
    g.tocar(nova, agora=71.0)
    g.tocar(terceira, agora=71.0)
    m = g.metricas(agora=71.0)
    assert m["despejadas"] == 1 and m["sessoes_ativas"] == 2
    bruto = str(g.eventos())
    assert velha not in bruto and nova not in bruto


def test_despejo_nao_toca_sessao_ativa():
    g = gov(teto=1, teto_por_cliente=1, politica="despejar_ociosa", despejo_apos_ocioso_segundos=60.0)
    g.abrir("a", agora=0.0)
    with pytest.raises(TetoAtingido):
        g.abrir("b", agora=30.0)


def test_fechar_e_varrer():
    g = gov()
    sid = g.abrir("c", agora=0.0)
    assert g.fechar(sid, agora=1.0) is True
    assert g.fechar(sid, agora=1.0) is False
    g.abrir("d", agora=0.0)
    assert g.varrer(agora=200.0) == 1
    assert g.metricas(agora=200.0)["encerradas"] == 1


def test_sessao_invalida_generica():
    g = gov()
    for ruim in ["", "curta", "x" * 200, None]:
        with pytest.raises(SessaoInvalida):
            g.tocar(ruim, agora=0.0)  # type: ignore[arg-type]


def test_configuracao_invalida():
    for kwargs in [
        {"teto": 0},
        {"teto": True},
        {"teto": 2, "teto_por_cliente": 3},
        {"ocioso_segundos": 0.5},
        {"ocioso_segundos": 100.0, "vida_maxima_segundos": 50.0},
        {"politica": "expulsar"},
        {"despejo_apos_ocioso_segundos": 9999.0},
    ]:
        with pytest.raises(ValueError):
            Configuracao(**kwargs)  # type: ignore[arg-type]


def test_simular_carga_prova_limite():
    resultado = simular_carga(500, 64)
    assert resultado["aceitas"] == 64 and resultado["limite_segurou"] is True
    assert resultado["recusadas"] == 436 and resultado["sessoes_ativas"] == 64
    with pytest.raises(ValueError):
        simular_carga(0, 64)


def test_carga_concorrente_nunca_passa_do_teto():
    g = gov(teto=20, teto_por_cliente=20)
    aceitas = []
    trava = threading.Lock()

    def tentar(i):
        try:
            sid = g.abrir(f"cliente-{i}")
            with trava:
                aceitas.append(sid)
        except TetoAtingido:
            # ESP-17: excedente recusado e o comportamento sob teste; a contagem final confere.
            pass

    fios = [threading.Thread(target=tentar, args=(i,)) for i in range(200)]
    for fio in fios:
        fio.start()
    for fio in fios:
        fio.join()
    assert len(aceitas) == 20
    assert g.metricas()["sessoes_ativas"] == 20


def test_eventos_limite():
    g = gov()
    with pytest.raises(ValueError):
        g.eventos(0)
