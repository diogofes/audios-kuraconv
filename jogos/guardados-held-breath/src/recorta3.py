"""v3: recorta as folhas de poses (fundo branco) e os desenhos de hipotese.
python3 src/recorta3.py"""
import pathlib
import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage

R = pathlib.Path(__file__).resolve().parent.parent
G, O = R / "gen" / "v3", R / "build" / "cut3"
O.mkdir(parents=True, exist_ok=True)


def recorta(arq, nomes, limiar=236, minimo=0.006):
    a = np.asarray(Image.open(G / arq).convert("RGB")).astype(np.int16)
    fundo = ~(a.min(axis=2) >= limiar)
    fundo = ndimage.binary_closing(fundo, iterations=4)
    cheio = ndimage.binary_fill_holes(fundo)
    rot, n = ndimage.label(cheio)
    area = ndimage.sum(np.ones_like(rot), rot, range(1, n + 1))
    pecas = [(i + 1, c) for i, c in enumerate(ndimage.find_objects(rot)) if area[i] > minimo * cheio.size]
    pecas.sort(key=lambda p: p[1][1].start)  # da esquerda para a direita
    if len(pecas) != len(nomes):
        print("  AVISO", arq, "achou", len(pecas), "esperava", len(nomes), [ (p[1][1].start, p[1][1].stop) for p in pecas])
    for (rid, (sy, sx)), nome in zip(pecas, nomes):
        m = rot[sy, sx] == rid
        sub = a[sy, sx]
        alfa = np.clip((255 - sub.min(axis=2)) * 6, 0, 255).astype(np.uint8)
        miolo = ndimage.binary_erosion(m, iterations=3)
        # buracos internos brancos (entre bracos e corpo) viram transparentes
        branco_int = (sub.min(axis=2) >= limiar + 6) & ~ndimage.binary_erosion(m, iterations=1) | ((sub.min(axis=2) >= 250) & m)
        branco_int = ndimage.binary_opening(branco_int, iterations=2)
        grande = ndimage.label(branco_int)[0]
        alfa = np.where(miolo, 255, alfa)
        if grande.max():
            tam = ndimage.sum(np.ones_like(grande), grande, range(1, grande.max() + 1))
            for k, t in enumerate(tam, 1):
                if t > 400:
                    alfa[grande == k] = 0
        alfa = np.where(m, alfa, 0).astype(np.uint8)
        img = Image.fromarray(np.dstack([sub.astype(np.uint8), alfa]), "RGBA")
        img = img.crop(img.getbbox())
        img.thumbnail((900, 900))
        img.save(O / f"{nome}.png")
        print("  ", nome, img.size)


recorta("khamis.png", ["k_espera", "k_puxa", "k_viva"])
recorta("merg.png", ["m_desce", "m_coleta", "m_puxa", "m_sobe"])
recorta("bento.png", ["b_pensa", "b_certo", "b_ops"])
recorta("dom.png", ["d_senta", "d_fareja", "d_pula", "d_deita"])
if (G / "zeca2.png").exists():
    recorta("zeca2.png", ["z_aponta", "z_viva", "z_aflito", "z_desenha"])

# desenhos de hipotese: recorte manual na foto do papel, depois papel vira branco
h = Image.open(G / "hipo.png").convert("RGB")
k = h.width / 640
for nome, (x0, y0, x1, y1) in {"h_roupa": (60, 70, 228, 240), "h_cabelo": (248, 88, 368, 240), "h_nariz": (392, 88, 528, 232)}.items():
    c = h.crop(tuple(int(v * k) for v in (x0, y0, x1, y1)))
    c = ImageOps.autocontrast(c, cutoff=(0, 8))
    c.thumbnail((600, 600))
    c.save(O / f"{nome}.png")
    print("  ", nome, c.size)
