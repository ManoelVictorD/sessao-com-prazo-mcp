"""Confere a base do caso: forma fechada e nenhum fato inventado."""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def main() -> int:
    caso = json.loads((RAIZ / "data" / "caso.json").read_text(encoding="utf-8"))
    erros = []
    if caso.get("cve", {}).get("id") != "CVE-2026-59490":
        erros.append("identificador do caso divergente")
    for campo in ("versoes_afetadas", "versao_corrigida", "severidade"):
        if caso["cve"].get(campo) is not None:
            erros.append(f"campo {campo} deveria ficar null sem fonte")
    for chave in ("versao", "gerado_em", "validade_ate", "fonte", "valores_publicos"):
        if chave not in caso:
            erros.append(f"chave ausente: {chave}")
    copias = [
        RAIZ / "src" / "sessao_com_prazo_mcp" / "data" / "caso.json",
        RAIZ / "docs" / "data" / "caso.json",
    ]
    original = (RAIZ / "data" / "caso.json").read_bytes()
    for copia in copias:
        if copia.read_bytes() != original:
            erros.append(f"copia divergente: {copia.relative_to(RAIZ)}")
    if erros:
        print("check_data FALHOU: " + "; ".join(erros))
        return 1
    print("check_data OK: base do caso integra e cópias sincronizadas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
