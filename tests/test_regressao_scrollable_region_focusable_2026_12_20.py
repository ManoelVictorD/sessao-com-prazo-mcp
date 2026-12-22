"""Regressão 2026-12-21 (AUD-04, classe F96): scrollable-region-focusable.

Na auditoria especializada de 21/12/2026, o axe na página viva apontou
violação serious ``scrollable-region-focusable`` (1 nó) no mobile-390:
o bloco ``pre`` de "Como usar" rola na horizontal (``overflow-x: auto``)
mas não era focável por teclado, então quem navega só com teclado não
alcançava o fim do comando. Correção na causa, sem exceção de regra do
axe: a região rolável é focável (``tabindex="0"``), nomeada
(``role="region"`` + ``aria-label``) e com foco visível.
"""

import re
from html.parser import HTMLParser
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
HTML = (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")
CSS = (RAIZ / "docs" / "styles.css").read_text(encoding="utf-8")
CSS_A11Y = (RAIZ / "docs" / "a11y-elevacao.css").read_text(encoding="utf-8")


class _Pres(HTMLParser):
    def __init__(self):
        super().__init__()
        self.pres = []

    def handle_starttag(self, tag, attrs):
        if tag == "pre":
            self.pres.append(dict(attrs))


def _pres():
    parser = _Pres()
    parser.feed(HTML)
    return parser.pres


def test_pre_rolavel_e_focavel_por_teclado_mobile_390():
    # O pre rola na horizontal; logo precisa ser alcançável por teclado.
    assert re.search(r"pre\s*\{[^}]*overflow-x:\s*auto", CSS, re.S)
    pres = _pres()
    assert pres, "nenhum <pre> encontrado na página"
    for attrs in pres:
        assert attrs.get("tabindex") == "0", attrs
        assert attrs.get("role") == "region", attrs
        assert (attrs.get("aria-label") or "").strip(), attrs


def test_foco_visivel_na_regiao_rolavel():
    assert ":focus-visible" in CSS_A11Y
    assert "outline:" in CSS_A11Y


def test_sem_excecao_de_regra_do_axe():
    # A correção é na causa; desligar a regra do axe é proibido.
    for caminho in (RAIZ / "scripts").glob("*"):
        if caminho.is_file():
            texto = caminho.read_text(encoding="utf-8", errors="ignore")
            assert "scrollable-region-focusable" not in texto or (
                "enabled: false" not in texto and '"enabled": false' not in texto
            ), caminho
