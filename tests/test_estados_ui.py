"""Estados da interface: aguardando, permitido, bloqueado, erro, vazio."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
HTML = (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")
JS = (RAIZ / "docs" / "app.js").read_text(encoding="utf-8")
CSS = (RAIZ / "docs" / "styles.css").read_text(encoding="utf-8")


def test_estado_aguardando_e_vazio():
    assert "Aguardando simulação" in HTML
    assert "Nenhuma sessão aberta" in HTML
    assert "aguardando" in CSS


def test_estados_permitido_e_bloqueado():
    assert "permitido" in JS and "bloqueado" in JS
    assert ".veredito.permitido" in CSS and ".veredito.bloqueado" in CSS
    assert "Despejo auditado" in JS and "Teto segurou" in JS


def test_estado_carregando_e_erro_com_retry():
    assert "Carregando a base versionada" in JS
    assert "Não foi possível carregar" in JS
    assert "botao-recarregar" in HTML and "Tentar de novo" in HTML


def test_controles_da_catraca():
    for trecho in ["campo-teto", "campo-politica", "botao-abrir", "botao-avancar", "medidor-barra"]:
        assert trecho in HTML


def test_foco_hover_active_e_desabilitado():
    assert ":focus-visible" in CSS
    assert ":hover" in CSS
    assert ":active" in CSS
    assert ":disabled" in CSS


def test_responsivo_e_movimento_reduzido():
    assert "@media (max-width: 640px)" in CSS
    assert "prefers-reduced-motion" in CSS


def test_aria_live_nos_vereditos():
    assert HTML.count('aria-live="polite"') >= 2
    assert 'lang="pt-BR"' in HTML
