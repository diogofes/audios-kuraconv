"""Gera o jogo: dist/pasta/index.html (com img/) e dist/GUARDADOS_HELD_BREATH.html (arquivo unico).
python3 src/monta.py"""
import base64, json, pathlib, shutil
R = pathlib.Path(__file__).resolve().parent.parent
I, D = R / "build" / "img", R / "dist"
tpl = (R / "src" / "jogo.html").read_text(encoding="utf-8")
alvos = json.loads((R / "build" / "alvos.json").read_text())
nomes = sorted(p.stem for p in I.glob("*.webp"))
pasta = D / "pasta"; shutil.rmtree(pasta, ignore_errors=True); (pasta / "img").mkdir(parents=True)
for n in nomes: shutil.copy(I / f"{n}.webp", pasta / "img" / f"{n}.webp")
html = tpl.replace("__ALVOS__", json.dumps(alvos, separators=(",", ":")))
(pasta / "index.html").write_text(html.replace("__IMAGENS__", json.dumps({n: f"img/{n}.webp" for n in nomes})), encoding="utf-8")
uri = {n: "data:image/webp;base64," + base64.b64encode((I / f"{n}.webp").read_bytes()).decode() for n in nomes}
unico = D / "GUARDADOS_HELD_BREATH.html"
unico.write_text(html.replace("__IMAGENS__", json.dumps(uri)), encoding="utf-8")
print("pasta:", sum(f.stat().st_size for f in pasta.rglob("*") if f.is_file()) // 1024, "KB")
print("arquivo unico:", unico.stat().st_size // 1024, "KB")
