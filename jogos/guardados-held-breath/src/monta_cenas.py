"""Esconde os objetos recortados nas cenas e grava as posicoes (alvos) de cada um.
python3 src/monta_cenas.py  (depois de recorta.py)
Coordenadas em pixels da previa de 1400 px de largura; o script converte."""
import json, math, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

R = pathlib.Path(__file__).resolve().parent.parent
G, C, O = R / "gen", R / "build" / "cut", R / "build" / "img"
O.mkdir(parents=True, exist_ok=True)
DBG = R / "build" / "debug"; DBG.mkdir(exist_ok=True)
LARG = 2560  # largura final das cenas de procurar


def ajusta_luz(item, cena, caixa, forca=0.85, tinta=0.18):
    """aproxima o brilho e a cor do objeto aos da regiao onde ele foi posto"""
    reg = np.asarray(cena.crop(caixa).convert("RGB")).reshape(-1, 3).astype(float)
    a = np.asarray(item).astype(float)
    m = a[..., 3] > 128
    if m.sum() == 0:
        return item
    cor_reg, cor_it = reg.mean(0), a[m][:, :3].mean(0)
    lum = lambda c: 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]
    k = np.clip(lum(cor_reg) / max(lum(cor_it), 1), 0.55, 1.15)
    k = 1 + (k - 1) * forca
    rgb = a[..., :3] * k
    rgb = rgb * (1 - tinta) + (rgb * (cor_reg / max(lum(cor_reg), 1))) * tinta
    a[..., :3] = np.clip(rgb, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def poe(cena, nome, cx, cy, alt, gira=0, espelha=False, sombra=0.35, luz=True, escala=1.0):
    it = Image.open(C / f"{nome}.png").convert("RGBA")
    if espelha:
        it = ImageOps.mirror(it)
    h = int(alt * escala)
    w = max(1, int(it.width * h / it.height))
    it = it.resize((w, h), Image.LANCZOS)
    if gira:
        it = it.rotate(gira, expand=True, resample=Image.BICUBIC)
    x, y = int(cx * escala - it.width / 2), int(cy * escala - it.height / 2)
    caixa = (max(0, x - w), max(0, y - h), min(cena.width, x + it.width + w), min(cena.height, y + it.height + h))
    if luz:
        it = ajusta_luz(it, cena, caixa)
    if sombra:
        al = it.split()[3]
        sb = Image.new("RGBA", it.size, (20, 12, 5, 0))
        sb.putalpha(al.point(lambda v: int(v * sombra)))
        sb = sb.filter(ImageFilter.GaussianBlur(max(2, h // 12)))
        cena.alpha_composite(sb, (x + max(2, h // 18), y + max(2, h // 14)))
    cena.alpha_composite(it, (x, y))
    return [x / cena.width, y / cena.height, it.width / cena.width, it.height / cena.height]


def cena_base(arq):
    im = Image.open(G / arq).convert("RGBA")
    return im.resize((LARG, round(LARG * im.height / im.width)), Image.LANCZOS)


def alvo_manual(x0, y0, x1, y1):
    return [x0 / 1400, y0 / 781, (x1 - x0) / 1400, (y1 - y0) / 781]


def salva(cena, nome, alvos):
    cena.convert("RGB").save(O / f"{nome}.webp", quality=80, method=6)
    d = cena.convert("RGB").copy(); dr = ImageDraw.Draw(d)
    for k, (x, y, w, h) in alvos.items():
        W, H = d.size
        dr.rectangle([x * W, y * H, (x + w) * W, (y + h) * H], outline=(255, 0, 255), width=4)
        dr.text((x * W, y * H - 14), k, fill=(255, 0, 255))
    d.thumbnail((1600, 1600)); d.save(DBG / f"{nome}.jpg", quality=80)


dados = {}
E = LARG / 1400  # da previa para a cena final

# Sala 1 · loja
c = cena_base("00_loja.png")
a = {}
a["lupa"] = alvo_manual(932, 464, 1048, 497)            # a lupa que ja esta no balcao
a["chave"] = poe(c, "chave", 168, 331, 24, gira=-62, escala=E)
a["caderno"] = poe(c, "caderno", 655, 548, 40, gira=8, escala=E)
a["apostila"] = poe(c, "apostila", 1013, 452, 40, gira=-78, escala=E)
a["perola"] = poe(c, "perola", 619, 503, 14, sombra=0.15, luz=False, escala=E)
a["dom"] = poe(c, "dom_dorme", 884, 466, 24, escala=E)
a["gaveta"] = alvo_manual(940, 555, 1060, 625)
salva(c, "sala1_loja", a); dados["sala1"] = a

# Sala 2 · convés
c = cena_base("01_conves.png")
a = {}
a["khamis"] = alvo_manual(432, 300, 505, 530)
a["pedra"] = poe(c, "pedra", 128, 610, 52, gira=12, escala=E)
a["cesto"] = poe(c, "cesto", 1188, 372, 52, escala=E)
a["dedeiras"] = poe(c, "dedeira_a", 1012, 566, 26, gira=-35, escala=E)
a["fitaam"] = poe(c, "fitaam_novo", 612, 446, 26, gira=20, escala=E)
a["perola"] = poe(c, "perola", 517, 362, 12, sombra=0.15, luz=False, escala=E)
a["dom"] = poe(c, "dom_dorme", 1268, 300, 44, escala=E)
salva(c, "sala2_conves", a); dados["sala2"] = a

# Sala 3 · fundo do mar
c = cena_base("02_fundo.png")
a = {}
lugares = [("ostra0", 86, 330, 40, 10), ("ostra2", 470, 555, 38, -20), ("ostra6", 1025, 610, 30, 0),
           ("ostra1", 905, 440, 32, 15), ("ostra5", 222, 600, 42, -8), ("ostra7", 1180, 520, 40, 70),
           ("ostra3", 640, 680, 34, 80)]
for i, (n, x, y, h, g) in enumerate(lugares):
    a[f"ostra{i}"] = poe(c, n, x, y, h, gira=g, escala=E, sombra=0.4)
a["perola"] = poe(c, "perola", 868, 748, 12, sombra=0.2, escala=E)
salva(c, "sala3_fundo", a); dados["sala3"] = a

# Sala 4 · o nó (a corda e desenhada pelo jogo)
c = cena_base("03_no.png")
salva(c, "sala4_no", {}); dados["sala4"] = {}

json.dump(dados, open(R / "build" / "alvos.json", "w"), indent=1)
print(json.dumps(dados)[:400])
