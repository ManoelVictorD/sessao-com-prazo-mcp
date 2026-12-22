#!/usr/bin/env python3
"""Teclado em uso (ESP-16): ancora skip link com alvo real, foco visivel
e movimento reduzido no HTML da demonstracao. Falha se regredir."""

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
html = (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")
css = (RAIZ / "docs" / "a11y-elevacao.css").read_text(encoding="utf-8")
erros = []
ancora = re.search(r'<a[^>]+class="[^"]*skip-link[^"]*"[^>]+href="#([^"]+)"', html)
if not ancora:
    erros.append("sem ancora skip link")
elif f'id="{ancora.group(1)}"' not in html:
    erros.append("skip link sem alvo real")
if ":focus-visible" not in css:
    erros.append("sem foco visivel")
if "prefers-reduced-motion" not in css:
    erros.append("sem movimento reduzido")
if re.search(r'tabindex="[1-9]', html):
    erros.append("tabindex positivo quebra a ordem natural")
if erros:
    print("teclado:", "; ".join(erros), file=sys.stderr)
    sys.exit(1)
print("teclado ok: skip link com alvo, foco visivel e ordem natural")
