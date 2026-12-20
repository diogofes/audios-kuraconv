"""Recorta os objetos das folhas de fundo branco em PNG com transparencia.
python3 src/recorta.py  (roda na pasta do jogo)"""
import pathlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

R = pathlib.Path(__file__).resolve().parent.parent
G, O = R / "gen", R / "build" / "cut"
O.mkdir(parents=True, exist_ok=True)
SOLIDO = {"perola", "ostra_kit"}  # brilho branco por dentro nao e buraco


def recorta(arq, nomes, limiar=238, minimo=0.004, ordem="linhas"):
    im = Image.open(G / arq).convert("RGB")
    a = np.asarray(im).astype(np.int16)
    branco = (a.min(axis=2) >= limiar)
    fundo = ~branco
    fundo = ndimage.binary_closing(fundo, iterations=6)
    cheio = ndimage.binary_fill_holes(fundo)
    buraco = cheio & ~fundo
    fundo = cheio
    rot, n = ndimage.label(fundo)
    area = ndimage.sum(np.ones_like(rot), rot, range(1, n + 1))
    caixas = ndimage.find_objects(rot)
    pecas = [(i + 1, c) for i, c in enumerate(caixas) if area[i] > minimo * fundo.size]
    # ordena em linhas (de cima para baixo, depois da esquerda para a direita)
    h = a.shape[0]
    pecas.sort(key=lambda p: (round((p[1][0].start + p[1][0].stop) / 2 / (h / 2.2)), p[1][1].start))
    if len(pecas) != len(nomes):
        print("  AVISO", arq, "achou", len(pecas), "pecas, esperava", len(nomes))
    for (rid, (sy, sx)), nome in zip(pecas, nomes):
        if nome is None:
            continue
        m = (rot[sy, sx] == rid)
        sub = a[sy, sx]
        # alfa suave: quanto mais perto do branco, mais transparente (so na borda)
        dist = 255 - sub.min(axis=2)
        alfa = np.clip(dist * 6, 0, 255).astype(np.uint8)
        miolo = ndimage.binary_erosion(m, iterations=3)
        if nome not in SOLIDO:
            miolo &= ~ndimage.binary_dilation(buraco[sy, sx], iterations=2)
        alfa = np.where(miolo, 255, alfa)
        alfa = np.where(m, alfa, 0).astype(np.uint8)
        rgba = np.dstack([sub.astype(np.uint8), alfa])
        img = Image.fromarray(rgba, "RGBA")
        img = img.crop(img.getbbox())
        img.save(O / f"{nome}.png")
        print("  ", nome, img.size)


recorta("07_itens_loja.png", ["lupa", "apostila", "caderno", "caixinha", "perola", "chave"])
recorta("08_itens_kit.png", ["pedra", "cesto", "dedeira_a", "dedeira_b", "fitaam_novo", "ostra_kit", "corda"])
recorta("09_dom.png", ["dom_dorme", "dom_espia", "dom_senta", None])
recorta("16_ostras.png", [f"ostra{i}" for i in range(8)])
recorta("15_mergulhador.png", ["mergulhador_nada", "mergulhador_preso"])
