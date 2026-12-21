"""Monta a textura (atlas) de um personagem a partir da imagem recortada, sem IA e sem custo.
Metade esquerda: a frente (a propria imagem). Metade direita: as costas, sintetizadas a partir da frente
(corpo espelhado; parte de tras da cabeca com a cor do cabelo/bone/pano; nuca com cor de pele).
uso: python3 prepara_textura.py recorte.png atlas.png [humano|lado]
     lado = imagem de perfil (Dom): as costas sao a frente espelhada, sem tratar a cabeca.
Gera tambem atlas.json com o retangulo de cada metade e o recorte da silhueta (para mapear UV no Blender)."""
import sys, json
import numpy as np
from PIL import Image, ImageFilter

ent, sai = sys.argv[1], sys.argv[2]
tipo = sys.argv[3] if len(sys.argv) > 3 else "humano"
im = Image.open(ent).convert("RGBA")
im = im.crop(im.getbbox())
L = 1024
esc = min(L / im.width, L / im.height) * .96
im = im.resize((round(im.width * esc), round(im.height * esc)), Image.LANCZOS)
quad = Image.new("RGBA", (L, L), (0, 0, 0, 0)); ox, oy = (L - im.width) // 2, (L - im.height) // 2
quad.paste(im, (ox, oy))
a = np.asarray(quad).astype(np.float32) / 255
rgb, al = a[..., :3], a[..., 3]

def preenche(rgb, al):
    """push-pull: espalha a cor da silhueta para fora, para a borda da malha nao pegar fundo"""
    niveis = [(rgb * al[..., None], al)]
    while niveis[-1][1].shape[0] > 4:
        c, w = niveis[-1]; h2 = c.shape[0] // 2
        c2 = c[:h2 * 2, :h2 * 2].reshape(h2, 2, h2, 2, 3).sum((1, 3)); w2 = w[:h2 * 2, :h2 * 2].reshape(h2, 2, h2, 2).sum((1, 3))
        niveis.append((c2, w2))
    c, w = niveis[-1]; cor = c / np.maximum(w, 1e-6)[..., None]
    for c, w in reversed(niveis[:-1]):
        cor = np.repeat(np.repeat(cor, 2, 0), 2, 1)[:c.shape[0], :c.shape[1]]
        if cor.shape[:2] != c.shape[:2]: cor = np.pad(cor, ((0, c.shape[0] - cor.shape[0]), (0, c.shape[1] - cor.shape[1]), (0, 0)), mode="edge")
        k = np.clip(w, 0, 1)[..., None]; cor = (c / np.maximum(w, 1e-6)[..., None]) * k + cor * (1 - k)
    return cor

frente = preenche(rgb, al)
costas = frente[:, ::-1].copy()      # corpo: o mesmo pano/pele, espelhado (visto de tras)
alc = al[:, ::-1]
if tipo == "humano":
    linhas = np.where(al.max(1) > .5)[0]; topo, base = linhas[0], linhas[-1]; H = base - topo
    larg = np.array([(al[y] > .5).sum() for y in range(L)])
    faixa = range(topo + int(H * .06), topo + int(H * .30))
    pescoco = min(faixa, key=lambda y: larg[y])                 # linha mais estreita no alto = pescoco
    cab = int(topo + (pescoco - topo) * .78)                    # ate onde vai o cabelo/pano por tras
    sel = (alc[topo:topo + max(4, (pescoco - topo) // 4)] > .5)
    cor_cabelo = np.median(costas[topo:topo + max(4, (pescoco - topo) // 4)][sel], axis=0)
    xs = np.where(alc[pescoco] > .5)[0]; cx = int(xs.mean()) if len(xs) else L // 2
    cor_pele = np.median(costas[pescoco - 3:pescoco + 3, cx - 6:cx + 6].reshape(-1, 3), axis=0)
    for y in range(topo, pescoco + 1):
        t = 1.0 if y <= cab else 0.0
        if cab < y: t = max(0.0, 1 - (y - cab) / max(1, (pescoco - cab)))
        cor = cor_cabelo * t + cor_pele * (1 - t)
        m = alc[y] > .05
        # variacao leve para nao ficar chapado
        ruido = (np.sin(np.arange(L) * .37 + y * .21) * .025)[:, None]
        costas[y, m] = np.clip(cor + ruido[m], 0, 1)
    costas = np.asarray(Image.fromarray((costas * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))).astype(np.float32) / 255
atlas = np.concatenate([frente, costas], axis=1)
Image.fromarray((np.clip(atlas, 0, 1) * 255).astype(np.uint8)).save(sai, quality=90)
bb = [ox / L, oy / L, (ox + im.width) / L, (oy + im.height) / L]          # silhueta dentro de cada metade
json.dump({"bbox": bb, "tipo": tipo}, open(sai.rsplit(".", 1)[0] + ".json", "w"))
print("ATLAS", sai, "bbox", [round(x, 3) for x in bb])
