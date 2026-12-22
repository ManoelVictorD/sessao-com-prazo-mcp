"""Mutação dirigida do governador: cada mutante precisa morrer nos testes.

Troca uma decisão crítica do ciclo de vida da sessão por vez, roda a
suíte do governador e exige falha. Mutante vivo reprova o gate. O
arquivo original é sempre restaurado, mesmo com erro.
"""

import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ALVO = RAIZ / "src" / "sessao_com_prazo_mcp" / "sessoes.py"
MUTANTES = [
    ("teto global ignorado", "            if len(self._sessoes) >= self.configuracao.teto:", "            if False:"),
    (
        "teto por cliente ignorado",
        "            if do_cliente >= self.configuracao.teto_por_cliente:",
        "            if False:",
    ),
    (
        "ociosidade ignorada",
        "agora - s.tocada_em >= self.configuracao.ocioso_segundos",
        "agora - s.tocada_em >= 999999999.0",
    ),
    (
        "vida máxima ignorada",
        "agora - s.criada_em >= self.configuracao.vida_maxima_segundos",
        "agora - s.criada_em >= 999999999.0",
    ),
    (
        "despejo desligado",
        "                despejada = self._despejar(instante) if "
        'self.configuracao.politica == "despejar_ociosa" else False',
        "                despejada = False",
    ),
]


def main() -> int:
    original = ALVO.read_text(encoding="utf-8")
    mortos = 0
    try:
        for nome, trecho, troca in MUTANTES:
            if trecho not in original:
                print(f"mutação FALHOU: trecho do mutante '{nome}' não encontrado")
                return 1
            ALVO.write_text(original.replace(trecho, troca, 1), encoding="utf-8")
            resultado = subprocess.run(
                [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_sessoes.py"],
                cwd=RAIZ,
                capture_output=True,
                text=True,
                timeout=600,
                check=False,
            )
            if resultado.returncode == 0:
                print(f"mutante VIVO: {nome}")
            else:
                mortos += 1
                print(f"mutante morto: {nome}")
            ALVO.write_text(original, encoding="utf-8")
    finally:
        ALVO.write_text(original, encoding="utf-8")
    print(f"mutação dirigida: {mortos}/{len(MUTANTES)} mutantes mortos")
    return 0 if mortos == len(MUTANTES) else 1


if __name__ == "__main__":
    sys.exit(main())
