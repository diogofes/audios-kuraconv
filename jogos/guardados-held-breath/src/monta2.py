"""Gera a v2: dist2/pasta/ (index.html + img/ som/ fontes/) e dist2/GUARDADOS_HELD_BREATH_v2.html (arquivo unico).
python3 src/monta2.py"""
import base64, json, pathlib, shutil
R = pathlib.Path(__file__).resolve().parent.parent
B, D = R / "build", R / "dist2"
tpl = (R / "src" / "jogo2.html").read_text(encoding="utf-8")
alvos = json.loads((B / "alvos.json").read_text())
imgs = sorted(p for p in (B / "img").glob("*.webp"))
sons = sorted(p for p in (B / "som").glob("*.mp3"))
import re
usados = sorted(set(re.findall(r'v:"([^"]+)"', tpl)))
vids = [B / "vid" / f"{n}.mp4" for n in usados]
faltam = [v.name for v in vids if not v.exists()]
assert not faltam, f"clipes faltando: {faltam}"
fontes = {"caveat400": "caveat-latin-400-normal", "caveat700": "caveat-latin-700-normal", "baloo500": "baloo-2-latin-500-normal", "baloo700": "baloo-2-latin-700-normal", "baloo800": "baloo-2-latin-800-normal"}
def html(img_ref, som_ref, fonte_ref, vid_ref):
    h = tpl.replace("__ALVOS__", json.dumps(alvos, separators=(",", ":")))
    h = h.replace("__IMAGENS__", json.dumps({p.stem: img_ref(p) for p in imgs}))
    h = h.replace("__SONS__", json.dumps({p.stem: som_ref(p) for p in sons}))
    h = h.replace("__VIDEOS__", json.dumps({p.stem: vid_ref(p) for p in vids}))
    for k, f in fontes.items():
        h = h.replace(f"__F_{k}__", fonte_ref(B / "fontes" / f"{f}.woff2"))
    return h
pasta = D / "pasta"; shutil.rmtree(pasta, ignore_errors=True)
for sub, lst in (("img", imgs), ("som", sons), ("vid", vids), ("fontes", list((B / "fontes").glob("*.woff2")))):
    (pasta / sub).mkdir(parents=True, exist_ok=True)
    for p in lst: shutil.copy(p, pasta / sub / p.name)
(pasta / "index.html").write_text(html(lambda p: f"img/{p.name}", lambda p: f"som/{p.name}", lambda p: f"fontes/{p.name}", lambda p: f"vid/{p.name}"), encoding="utf-8")
uri = lambda mime: (lambda p: f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode())
unico = D / "GUARDADOS_HELD_BREATH_v2.html"
unico.write_text(html(uri("image/webp"), uri("audio/mpeg"), uri("font/woff2"), uri("video/mp4")), encoding="utf-8")
print("pasta:", sum(f.stat().st_size for f in pasta.rglob("*") if f.is_file()) // 1024, "KB · arquivo unico:", unico.stat().st_size // 1024, "KB")
