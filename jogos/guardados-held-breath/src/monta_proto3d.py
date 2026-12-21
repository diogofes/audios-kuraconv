"""Gera dist3/proto3d.html (arquivo unico, offline). python3 src/monta_proto3d.py
Antes: blender -b --factory-startup -P src/blender/monta_3d.py -- build/glb   (modelos)
       esbuild src/three_entry.js ... --outfile=build/three.iife.js           (motor 3D)"""
import base64, json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
B = R / "build"
uri = lambda p, m: f"data:{m};base64," + base64.b64encode(p.read_bytes()).decode()
h = (R / "src" / "proto3d.html").read_text(encoding="utf-8")
glb = {p.stem: uri(p, "model/gltf-binary") for p in (B / "glb").glob("*.glb")}
# com os 5 modelos feitos a partir das fichas, os bonecos antigos nao entram no arquivo
if all(f"p_{n}" in glb for n in ["Khamis", "Mergulhador", "Bento", "Zeca", "Dom"]): glb.pop("personagens", None)
sons = {n: uri(B / "som" / f"{n}.mp3", "audio/mpeg") for n in ["x_ondas", "x_corda", "x_acha", "x_respira"]}
h = h.replace("__GLB__", json.dumps(glb)).replace("__SONS__", json.dumps(sons))
for k, f in {"baloo700": "baloo-2-latin-700-normal", "baloo800": "baloo-2-latin-800-normal"}.items():
    h = h.replace(f"__F_{k}__", uri(B / "fontes" / f"{f}.woff2", "font/woff2"))
h = h.replace("<script>__THREE__</script>", "<script>" + (B / "three.iife.js").read_text(encoding="utf-8").replace("</script", "<\\/script") + "</script>")
o = R / "dist3"; o.mkdir(exist_ok=True)
(o / "proto3d.html").write_text(h, encoding="utf-8")
print("dist3/proto3d.html", (o / "proto3d.html").stat().st_size // 1024, "KB")
