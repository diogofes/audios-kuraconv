"""Prepara as imagens de historia, retratos, lembrancas, icones e sprites.
python3 src/prepara.py"""
import pathlib
from PIL import Image, ImageOps

R = pathlib.Path(__file__).resolve().parent.parent
G, C, F, O = R / "gen", R / "build" / "cut", R / "refs", R / "build" / "img"
O.mkdir(parents=True, exist_ok=True)


def web(im, nome, larg=1600, q=78):
    im = im.convert("RGB") if im.mode != "RGBA" else im
    if im.width > larg:
        im = im.resize((larg, round(larg * im.height / im.width)), Image.LANCZOS)
    im.save(O / f"{nome}.webp", quality=q, method=6)


# historia
for arq, nome in [("05_capa", "capa"), ("13_chegada", "chegada"), ("14_close", "close"),
                  ("12_amanhecer2", "amanhecer"), ("06_entrega", "entrega"), ("17_puxa", "puxa")]:
    web(Image.open(G / f"{arq}.png"), nome)

# lembrancas: o triptico em tres
t = Image.open(G / "11_lembrancas.png").convert("RGB")
W, H = t.size
cortes = [(0.012, 0.33), (0.342, 0.658), (0.67, 0.988)]
for i, (a, b) in enumerate(cortes):
    web(t.crop((int(a * W), int(0.03 * H), int(b * W), int(0.97 * H))), f"lembra{i}", larg=700)

# retratos (quadrados, rosto)
def retrato(im, nome, caixa=None):
    if caixa:
        im = im.crop(caixa)
    s = min(im.size)
    im = ImageOps.fit(im.convert("RGB"), (s, s), centering=(0.5, 0.25))
    web(im.resize((360, 360), Image.LANCZOS), f"r_{nome}", larg=360, q=82)

b = Image.open(G / "10_bustos.png")
h = b.width // 2
for i, n in enumerate(["vo", "khamis", "mergulhador", "cliente"]):
    x, y = (i % 2) * h, (i // 2) * h
    retrato(b, n, (x + 20, y + 20, x + h - 20, y + h - 20))
for n in ["zeca", "bento", "cora"]:
    im = Image.open(F / f"busto_{n}.png")
    retrato(im, n, (0, 0, im.width, int(im.width * 1.05)))
d = Image.open(F / "dom.png")
retrato(d, "dom", (int(d.width * 0.66), 0, d.width, int(d.height * 0.62)))

# icones e sprites com transparencia
def png(nome, alt, saida=None):
    im = Image.open(C / f"{nome}.png")
    im = im.resize((max(1, round(im.width * alt / im.height)), alt), Image.LANCZOS)
    im.save(O / f"{saida or nome}.webp", quality=85, method=6, lossless=False)

for n in ["lupa", "chave", "caderno", "apostila", "perola", "caixinha", "pedra", "cesto",
          "dedeira_a", "fitaam_novo", "ostra_kit", "corda", "dom_dorme", "dom_senta"]:
    png(n, 220, f"i_{n}")
png("mergulhador_nada", 420, "s_nada")
png("mergulhador_preso", 560, "s_preso")
for i in range(8):
    png(f"ostra{i}", 200, f"o_{i}")

# moeda desperta (quadro de baixo a esquerda da folha)
m = Image.open(F / "moeda.png").convert("RGB")
web(m.crop((40, 650, 610, 1220)), "moeda", larg=500)
print(sorted(p.name for p in O.iterdir()))
