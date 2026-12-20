"""Assets da v2: mapas de profundidade, cenas novas, ontem e hoje. python3 src/prepara2.py (depois de prepara.py)"""
import pathlib
import numpy as np
from PIL import Image, ImageFilter

R = pathlib.Path(__file__).resolve().parent.parent
G, F, O = R / "gen", R / "refs", R / "build" / "img"


def web(im, nome, larg=1600, q=78):
    im = im.convert("RGB")
    if im.width > larg:
        im = im.resize((larg, round(larg * im.height / im.width)), Image.LANCZOS)
    im.save(O / f"{nome}.webp", quality=q, method=6)


def profundidade(arq, nome, peso_y=0.0, desfoca=5):
    """mapa cinza: perto = claro. Mistura com a altura na tela (o chao embaixo esta mais perto)."""
    d = Image.open(G / f"{arq}.png").convert("L").resize((1024, 572), Image.LANCZOS)
    a = np.asarray(d).astype(float) / 255
    a = (a - a.min()) / max(1e-6, a.max() - a.min())
    if peso_y:
        y = np.linspace(0, 1, a.shape[0])[:, None] * np.ones_like(a)
        a = a * (1 - peso_y) + y * peso_y
    im = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(desfoca))
    im.save(O / f"{nome}.webp", quality=70, method=6)


profundidade("d_loja", "p_sala1_loja", peso_y=0.5)
profundidade("d_conves", "p_sala2_conves", peso_y=0.45)
profundidade("d_fundo", "p_sala3_fundo", peso_y=0.2)
profundidade("d_no", "p_sala4_no", peso_y=0.15)
# profundidade generica: so a altura
y = np.linspace(0, 1, 286)[:, None] * np.ones((286, 512))
Image.fromarray((y * 255).astype(np.uint8)).save(O / "p_y.webp", quality=70)

for arq, nome in [("20_fachada", "fachada"), ("19_escada", "escada"), ("18_nariz", "nariz")]:
    web(Image.open(G / f"{arq}.png"), nome)

# ontem e hoje: o quadro de cima a esquerda de cada folha, mesmo enquadramento
for arq, nome in [("cais1920", "ontem"), ("creekhoje", "hoje")]:
    im = Image.open(F / f"{arq}.png").convert("RGB")
    W, H = im.size
    web(im.crop((10, 10, W // 2 - 8, H // 2 - 8)), nome, larg=1300)
print("ok")
