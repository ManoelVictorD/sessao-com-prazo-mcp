"""Validação de texto livre das ferramentas de exemplo.

Texto de quem chama e dado, nunca instrução nem comando. Controle e
invisível de formatação são recusados em vez de removidos em silencio,
para ninguem esconder ordem dentro de caractere que não aparece.
"""

from __future__ import annotations

import unicodedata

TEXTO_MAXIMO = 500
_CATEGORIAS_RECUSADAS = {"Cc", "Cf", "Cs"}


def validar_texto(texto: str, maximo: int = TEXTO_MAXIMO) -> str:
    if not isinstance(texto, str):
        raise ValueError("texto deve ser uma cadeia de caracteres")
    if len(texto) > maximo:
        raise ValueError(f"texto acima do teto de {maximo} caracteres")
    for caractere in texto:
        if unicodedata.category(caractere) in _CATEGORIAS_RECUSADAS:
            raise ValueError("texto com caractere de controle ou invisível recusado")
    return texto
