"""CLI: porta inválida e host sem token retornam erro sem subir."""

from sessao_com_prazo_mcp.__main__ import main


def test_porta_invalida(capsys):
    assert main(["--porta", "0"]) == 2
    assert "porta" in capsys.readouterr().err


def test_fora_de_loopback_sem_token(capsys, monkeypatch):
    monkeypatch.delenv("SESSAO_COM_PRAZO_TOKEN", raising=False)
    assert main(["--host", "0.0.0.0", "--porta", "8765"]) == 2  # noqa: S104 - recusado antes de escutar
    assert "token" in capsys.readouterr().err
