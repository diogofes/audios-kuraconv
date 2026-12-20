"""Gera dist3/proto_corda.html (arquivo unico). python3 src/monta_proto.py"""
import base64, json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
B = R / "build"
uri = lambda p, m: f"data:{m};base64," + base64.b64encode(p.read_bytes()).decode()
h = (R / "src" / "proto_corda.html").read_text(encoding="utf-8")
imgs = {p.stem: uri(p, "image/webp") for p in (B / "img3").glob("*.webp")}
sons = {n: uri(B / "som" / f"{n}.mp3", "audio/mpeg") for n in ["x_ondas", "x_corda", "x_acha", "x_respira"]}
h = h.replace("__IMAGENS__", json.dumps(imgs)).replace("__SONS__", json.dumps(sons))
for k, f in {"baloo700": "baloo-2-latin-700-normal", "baloo800": "baloo-2-latin-800-normal"}.items():
    h = h.replace(f"__F_{k}__", uri(B / "fontes" / f"{f}.woff2", "font/woff2"))
o = R / "dist3"; o.mkdir(exist_ok=True)
(o / "proto_corda.html").write_text(h, encoding="utf-8")
print("dist3/proto_corda.html", (o / "proto_corda.html").stat().st_size // 1024, "KB")
