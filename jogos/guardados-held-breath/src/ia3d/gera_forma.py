"""Forma 3D a partir de uma imagem recortada (Hunyuan3D-2mini, roda na CPU, sem placa de video).
uso: python gera_forma.py entrada.png saida.glb [passos=30] [octree=256] [modelo=mini|mini-turbo]
Licenca do modelo: Tencent Hunyuan 3D 2.0 Community License (nao vale na UE, Reino Unido e Coreia do Sul)."""
import sys, time, torch
from PIL import Image
sys.path.insert(0, "/opt/h3d/Hunyuan3D-2")
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline
import os
ent, sai = sys.argv[1], sys.argv[2]
passos = int(sys.argv[3]) if len(sys.argv) > 3 else 30
octree = int(sys.argv[4]) if len(sys.argv) > 4 else 256
qual = sys.argv[5] if len(sys.argv) > 5 else "mini"
torch.set_num_threads(4)
sub = {"mini": "hunyuan3d-dit-v2-mini", "mini-turbo": "hunyuan3d-dit-v2-mini-turbo"}[qual]
t0 = time.time()
pipe = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained("tencent/Hunyuan3D-2mini", subfolder=sub, device="cpu", dtype=torch.float32, variant="fp16")
if os.environ.get("FLASHVDM", "1") == "1":
    pipe.enable_flashvdm(mc_algo="mc")   # decodificacao hierarquica: muito mais rapida, mesma forma
    pipe.vae.to(device="cpu", dtype=torch.float32)
print(f"carregou em {time.time()-t0:.0f}s", flush=True)
img = Image.open(ent).convert("RGBA")
t0 = time.time()
malha = pipe(image=img, num_inference_steps=passos, octree_resolution=octree, num_chunks=8000, generator=torch.manual_seed(7), output_type="trimesh")[0]
malha.export(sai.replace(".glb", "_bruta.glb"))     # guarda antes de qualquer limpeza
try:   # limpeza com trimesh: fica so com os pedacos grandes (tira farelos soltos)
    partes = malha.split(only_watertight=False)
    maior = max(len(p.faces) for p in partes)
    import trimesh
    malha = trimesh.util.concatenate([p for p in partes if len(p.faces) > maior * .02])
except Exception as e:
    print("limpeza falhou, usando a bruta:", e)
malha.export(sai)
print(f"FORMA {sai}: {len(malha.faces)} faces em {time.time()-t0:.0f}s", flush=True)
