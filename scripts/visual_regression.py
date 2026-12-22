"""Regressão visual da demonstração: desktop, tablet e mobile.

Compara com as baselines versionadas em tests/visual-baselines.
Atualizar baseline exige revisao visual registrada, nunca automatica
no CI: rode com --atualizar localmente e olhe cada imagem.

A decodificação PNG usa só a biblioteca padrão (zlib/struct): o
Pillow saiu das dependências em 2026-12-21 porque a versão 13.0.0
tem a CVE-2026-137940 sem versão corrigida, e o pip-audit reprova
o CI. Sem ignore-vuln e sem enfraquecer o gate: a semântica da
comparação é a mesma de antes (fração de pixels cuja luminância
da diferença absoluta por canal é >= 16; tamanhos diferentes = 1.0).
"""

import argparse
import binascii
import struct
import sys
import threading
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from servidor_demo import servir  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
BASELINES = RAIZ / "tests" / "visual-baselines"
VIEWPORTS = [("desktop", 1440, 900), ("tablet", 768, 1024), ("mobile", 390, 844)]
TOLERANCIA = 0.02  # 2% dos pixels: fonte e render entre ambientes variam pouco

_ASSINATURA_PNG = b"\x89PNG\r\n\x1a\n"
_CANAIS_POR_TIPO = {2: 3, 6: 4}  # RGB e RGBA, os tipos que o Playwright emite


def _decodificar_png(dados: bytes) -> tuple[int, int, int, bytes]:
    """Decodifica PNG RGB/RGBA de 8 bits sem entrelaçamento.

    Retorna (largura, altura, canais, pixels) com os pixels crus
    linha a linha, já sem os filtros PNG 0-4. Qualquer outro formato
    (paleta, cinza, 16 bits, entrelaçado) é rejeitado com erro claro:
    screenshot do Playwright e baseline versionada são sempre RGB
    ou RGBA de 8 bits, e formato inesperado não pode passar em
    silêncio por uma comparação errada.
    """
    if dados[:8] != _ASSINATURA_PNG:
        raise ValueError("não é um PNG (assinatura inválida)")
    largura = altura = canais = None
    comprimido = bytearray()
    posicao = 8
    while posicao + 8 <= len(dados):
        tamanho, tipo = struct.unpack(">I4s", dados[posicao : posicao + 8])
        corpo = dados[posicao + 8 : posicao + 8 + tamanho]
        if len(corpo) != tamanho:
            raise ValueError(f"PNG truncado no bloco {tipo!r}")
        crc = dados[posicao + 8 + tamanho : posicao + 12 + tamanho]
        if len(crc) != 4 or struct.unpack(">I", crc)[0] != binascii.crc32(tipo + corpo):
            raise ValueError(f"PNG com CRC inválido no bloco {tipo!r}")
        if tipo == b"IHDR":
            largura, altura, bits, tipo_cor, compressao, filtro, entrelace = struct.unpack(">IIBBBBB", corpo)
            if bits != 8 or tipo_cor not in _CANAIS_POR_TIPO:
                raise ValueError(
                    f"PNG fora do suportado: {bits} bits, tipo de cor {tipo_cor} (esperado RGB/RGBA de 8 bits)"
                )
            if compressao != 0 or filtro != 0 or entrelace != 0:
                raise ValueError("PNG fora do suportado: compressão, filtro ou entrelaçamento não padrão")
            canais = _CANAIS_POR_TIPO[tipo_cor]
        elif tipo == b"IDAT":
            comprimido += corpo
        elif tipo == b"IEND":
            break
        posicao += 12 + tamanho
    if largura is None or altura is None or canais is None or not comprimido:
        raise ValueError("PNG sem IHDR ou sem IDAT")
    passo = largura * canais
    esperado = altura * (passo + 1)
    # Teto no tamanho descomprimido: o esperado é conhecido pelo IHDR,
    # então nada além dele é aceito (sem bomba de descompressão).
    descompressor = zlib.decompressobj()
    bruto = descompressor.decompress(bytes(comprimido), esperado + 1)
    if len(bruto) != esperado or not descompressor.eof or descompressor.unused_data:
        raise ValueError(f"PNG com {len(bruto)} bytes de pixels, esperado {esperado}")
    pixels = bytearray(altura * passo)
    anterior = bytearray(passo)
    for linha_indice in range(altura):
        inicio = linha_indice * (passo + 1)
        filtro = bruto[inicio]
        linha = bytearray(bruto[inicio + 1 : inicio + 1 + passo])
        if filtro == 0:
            pass
        elif filtro == 1:  # Sub: soma o pixel reconstruído à esquerda
            for i in range(canais, passo):
                linha[i] = (linha[i] + linha[i - canais]) & 0xFF
        elif filtro == 2:  # Up: soma o pixel da linha anterior
            for i in range(passo):
                linha[i] = (linha[i] + anterior[i]) & 0xFF
        elif filtro == 3:  # Average: média de esquerda e acima
            for i in range(passo):
                esquerda = linha[i - canais] if i >= canais else 0
                linha[i] = (linha[i] + ((esquerda + anterior[i]) >> 1)) & 0xFF
        elif filtro == 4:  # Paeth
            for i in range(passo):
                esquerda = linha[i - canais] if i >= canais else 0
                acima = anterior[i]
                diagonal = anterior[i - canais] if i >= canais else 0
                estimativa = esquerda + acima - diagonal
                dist_esquerda = abs(estimativa - esquerda)
                dist_acima = abs(estimativa - acima)
                dist_diagonal = abs(estimativa - diagonal)
                if dist_esquerda <= dist_acima and dist_esquerda <= dist_diagonal:
                    preditor = esquerda
                elif dist_acima <= dist_diagonal:
                    preditor = acima
                else:
                    preditor = diagonal
                linha[i] = (linha[i] + preditor) & 0xFF
        else:
            raise ValueError(f"filtro PNG desconhecido: {filtro}")
        pixels[linha_indice * passo : (linha_indice + 1) * passo] = linha
        anterior = linha
    return largura, altura, canais, bytes(pixels)


def _diferenca(atual: bytes, esperado: bytes) -> float:
    largura_a, altura_a, canais_a, pixels_a = _decodificar_png(atual)
    largura_e, altura_e, canais_e, pixels_e = _decodificar_png(esperado)
    if (largura_a, altura_a) != (largura_e, altura_e):
        return 1.0
    diferentes = 0
    total = largura_a * altura_a
    for indice in range(total):
        base_a = indice * canais_a
        base_e = indice * canais_e
        # Alfa ignorado, como no convert("RGB") anterior. Luminância
        # ITU-R 601-2 na mesma aritmética de ponto fixo do Pillow
        # ((R*19595 + G*38470 + B*7471 + 0x8000) >> 16), para o limiar
        # classificar exatamente os mesmos pixels que antes.
        luminancia = (
            abs(pixels_a[base_a] - pixels_e[base_e]) * 19595
            + abs(pixels_a[base_a + 1] - pixels_e[base_e + 1]) * 38470
            + abs(pixels_a[base_a + 2] - pixels_e[base_e + 2]) * 7471
            + 0x8000
        ) >> 16
        if luminancia >= 16:
            diferentes += 1
    return diferentes / total


def main() -> int:
    analisador = argparse.ArgumentParser()
    analisador.add_argument("--atualizar", action="store_true")
    argumentos = analisador.parse_args()
    from playwright.sync_api import sync_playwright

    servidor = servir()
    porta = servidor.server_address[1]
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    falhas = []
    try:
        with sync_playwright() as playwright:
            navegador = playwright.chromium.launch()
            for nome, largura, altura in VIEWPORTS:
                pagina = navegador.new_page(viewport={"width": largura, "height": altura})
                pagina.goto(f"http://127.0.0.1:{porta}/", wait_until="networkidle")
                pagina.evaluate("document.fonts.ready.then(() => true)")
                pagina.wait_for_timeout(150)
                captura = pagina.screenshot(full_page=True)
                relatorio = RAIZ / "reports" / "visual" / f"{nome}.png"
                relatorio.parent.mkdir(parents=True, exist_ok=True)
                relatorio.write_bytes(captura)
                destino = BASELINES / f"{nome}.png"
                if argumentos.atualizar:
                    destino.parent.mkdir(parents=True, exist_ok=True)
                    destino.write_bytes(captura)
                    print(f"{nome}: baseline atualizada ({len(captura)} bytes)")
                elif not destino.exists():
                    falhas.append(f"{nome}: baseline ausente")
                else:
                    fracao = _diferenca(captura, destino.read_bytes())
                    print(f"{nome}: diferenca {fracao:.4%}")
                    if fracao > TOLERANCIA:
                        falhas.append(f"{nome}: diferenca {fracao:.4%} acima da tolerancia")
                pagina.close()
            navegador.close()
    finally:
        servidor.shutdown()
    if falhas:
        print("visual_regression FALHOU: " + "; ".join(falhas))
        for falha in falhas:
            print(f"::error::{falha}")
        return 1
    print("visual_regression OK: 3 viewports dentro da tolerancia")
    return 0


if __name__ == "__main__":
    sys.exit(main())
