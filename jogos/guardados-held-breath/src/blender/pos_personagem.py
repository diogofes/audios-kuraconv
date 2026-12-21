# GUARDADOS · pos-processamento de personagem 3D (Blender 4.x, sem tela)
# Recebe um GLB vindo de imagem-para-3D (ex.: Hunyuan3D-2 rodando no computador do Diogo) e devolve um GLB
# pronto para o jogo no celular: escala real, pes no chao, de frente para a camera, malha reduzida,
# esqueleto com os nomes que o jogo anima (Nome_quadril, Nome_tronco, Nome_cabeca, Nome_bracoE ...) e pesos automaticos.
#
# uso: blender -b --factory-startup -P src/blender/pos_personagem.py -- entrada.glb saida.glb Nome altura_m [triangulos] [giro_graus]
#      Nome = Zeca | Bento | Khamis | Mergulhador   (cachorro: ver pos_cachorro, a fazer)
#      giro_graus: gira o modelo em Z se ele nao vier olhando para -Y (frente do Blender)
# teste sem modelo: blender -b --factory-startup -P src/blender/pos_personagem.py -- TESTE saida.glb Zeca 1.18
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix

a = sys.argv[sys.argv.index("--") + 1:]
ENTRADA, SAIDA, NOME, ALT = a[0], a[1], a[2], float(a[3])
TRIS = int(a[4]) if len(a) > 4 else 16000
GIRO = float(a[5]) if len(a) > 5 else 0.0
ATLAS = a[6] if len(a) > 6 else None          # textura montada por src/ia3d/prepara_textura.py (projetada de frente)

bpy.ops.wm.read_factory_settings(use_empty=True)

def boneco_teste(H):
    """Boneco provisorio em pose A (modificador Skin), so para testar o esqueleto e a exportacao."""
    me = bpy.data.meshes.new("teste"); ob = bpy.data.objects.new("teste", me); bpy.context.scene.collection.objects.link(ob)
    P = {"pe": (0, 0, .47), "pei": (0, 0, .72), "pes": (0, 0, .80), "cab": (0, 0, .93), "topo": (0, 0, 1.0)}
    vs = [(0, 0, .47), (0, 0, .62), (0, 0, .76), (0, 0, .81), (0, 0, .92)]
    ed = [(0, 1), (1, 2), (2, 3), (3, 4)]
    for s in (1, -1):
        b = len(vs); vs += [(s * .13, 0, .74), (s * .20, 0, .55), (s * .25, -.01, .38)]; ed += [(2, b), (b, b + 1), (b + 1, b + 2)]
        b = len(vs); vs += [(s * .06, 0, .46), (s * .07, -.01, .26), (s * .07, 0, .04), (s * .07, -.06, .01)]; ed += [(0, b), (b, b + 1), (b + 1, b + 2), (b + 2, b + 3)]
    me.from_pydata([Vector(v) * H for v in vs], ed, [])
    sk = ob.modifiers.new("skin", "SKIN"); ob.modifiers.new("sub", "SUBSURF").levels = 2
    raios = [.11, .12, .13, .05, .13] + [.045, .038, .035] + [.06, .05, .04, .035] + [.045, .038, .035] + [.06, .05, .04, .035]
    for v, r in zip(me.skin_vertices[0].data, raios): v.radius = (r * H, r * H * .85)
    me.skin_vertices[0].data[0].use_root = True
    bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    return ob

# ---------------------------------------------------------------- 1. importa e junta
if ENTRADA == "TESTE":
    corpo = boneco_teste(ALT)
else:
    bpy.ops.import_scene.gltf(filepath=ENTRADA)
    malhas = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    for o in bpy.context.scene.objects: o.select_set(o in malhas)
    bpy.context.view_layer.objects.active = malhas[0]
    if len(malhas) > 1: bpy.ops.object.join()
    corpo = bpy.context.view_layer.objects.active
    for o in [o for o in bpy.context.scene.objects if o.type != "MESH"]: bpy.data.objects.remove(o)
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
corpo.name = NOME + "_corpo"
bpy.ops.object.select_all(action="DESELECT"); corpo.select_set(True); bpy.context.view_layer.objects.active = corpo
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# ---------------------------------------------------------------- 2. escala real, pes no chao, de frente
me = corpo.data
if GIRO: me.transform(Matrix.Rotation(math.radians(GIRO), 4, "Z"))
zs = [v.co.z for v in me.vertices]; h = max(zs) - min(zs)
me.transform(Matrix.Scale(ALT / h, 4))
xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; z0 = min(v.co.z for v in me.vertices)
me.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -z0)))

# ---------------------------------------------------------------- 3. limpa e reduz para celular
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=ALT * .0008)
bm.to_mesh(me); bm.free()
tris = sum(len(p.vertices) - 2 for p in me.polygons)
if tris > TRIS:
    d = corpo.modifiers.new("reduz", "DECIMATE"); d.ratio = TRIS / tris; d.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier="reduz")
for p in me.polygons: p.use_smooth = True

# ---------------------------------------------------------------- 3b. textura: projeta a imagem da ficha (frente) e as costas sintetizadas
if ATLAS:
    import json, os
    bb = json.load(open(ATLAS.rsplit(".", 1)[0] + ".json"))["bbox"]
    xs = [v.co.x for v in me.vertices]; zs = [v.co.z for v in me.vertices]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    uv = me.uv_layers.new(name="UVMap"); me.uv_layers.active = uv
    for p in me.polygons:
        frente = p.normal.y < 0                       # -Y do Blender = lado que olha para a camera da ficha
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            u = bb[0] + (co.x - x0) / (x1 - x0) * (bb[2] - bb[0])
            v = bb[1] + (z1 - co.z) / (z1 - z0) * (bb[3] - bb[1])
            uv.data[li].uv = ((u * .5) if frente else (.5 + (1 - u) * .5), 1 - v)
    mat = bpy.data.materials.new(NOME + "_pele"); mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]; bsdf.inputs["Roughness"].default_value = .62
    tx = mat.node_tree.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.abspath(ATLAS)); tx.interpolation = "Linear"
    mat.node_tree.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
    me.materials.clear(); me.materials.append(mat)
    print("TEXTURA projetada de", ATLAS)

# ---------------------------------------------------------------- 4. acha as juntas pela propria malha
H = ALT
V = [v.co.copy() for v in me.vertices]
def faixa(z0, z1, cond=lambda v: True):
    return [v for v in V if z0 * H <= v.z <= z1 * H and cond(v)]
def centro(vs):
    if not vs: return None
    s = Vector((0, 0, 0))
    for v in vs: s += v
    return s / len(vs)
def braco(lado):
    # vertices do braco: laterais ao tronco, entre o quadril e o ombro
    larg_tronco = max(abs(v.x) for v in faixa(.55, .62)) if faixa(.55, .62) else .12 * H
    vs = [v for v in faixa(.30, .76) if v.x * lado > larg_tronco * .92]
    if len(vs) < 30: vs = [v for v in faixa(.30, .76) if v.x * lado > .11 * H]
    alto = max(vs, key=lambda v: v.z); baixo = min(vs, key=lambda v: v.z - abs(v.x) * .3)
    ombro = Vector((lado * max(larg_tronco * .85, abs(alto.x) - .03 * H), 0, min(alto.z, .76 * H) - .02 * H))
    pulso = centro([v for v in vs if v.z < baixo.z + .06 * H]) + Vector((0, 0, .04 * H))
    cotovelo = (ombro + pulso) / 2 + Vector((0, .01 * H, 0))
    mao = pulso + (pulso - cotovelo).normalized() * .07 * H
    return ombro, cotovelo, pulso, mao
def perna(lado):
    lad = lambda v: v.x * lado > .005 * H
    joelho = centro(faixa(.25, .29, lad)); tornozelo = centro(faixa(.04, .07, lad)); quadril = centro(faixa(.44, .48, lad))
    joelho = joelho or Vector((lado * .07 * H, 0, .27 * H)); tornozelo = tornozelo or Vector((lado * .07 * H, 0, .055 * H))
    quadril = Vector((lado * max(.05 * H, abs(quadril.x) * .8 if quadril else .06 * H), 0, .47 * H))
    ponta = Vector((tornozelo.x, tornozelo.y - .08 * H, .01 * H))
    return quadril, joelho, tornozelo, ponta

# ---------------------------------------------------------------- 5. esqueleto com os nomes do jogo
arm = bpy.data.armatures.new(NOME + "_esqueleto"); rig = bpy.data.objects.new(NOME, arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
def osso(n, cab, cauda, pai=None, conecta=False):
    b = arm.edit_bones.new(NOME + "_" + n); b.head = cab; b.tail = cauda
    if pai: b.parent = arm.edit_bones[NOME + "_" + pai]; b.use_connect = conecta
    return b
osso("quadril", Vector((0, 0, .47 * H)), Vector((0, 0, .56 * H)))
osso("tronco", Vector((0, 0, .56 * H)), Vector((0, 0, .78 * H)), "quadril", True)
osso("cabeca", Vector((0, 0, .79 * H)), Vector((0, 0, 1.0 * H)), "tronco")
for lado, s in ((1, "E"), (-1, "D")):
    ombro, cot, pul, mao = braco(lado)
    osso("braco" + s, ombro, cot, "tronco"); osso("antebraco" + s, cot, pul, "braco" + s, True); osso("mao" + s, pul, mao, "antebraco" + s, True)
    q, j, t, p = perna(lado)
    osso("coxa" + s, q, j, "quadril"); osso("perna" + s, j, t, "coxa" + s, True); osso("pe" + s, t, p, "perna" + s, True)
bpy.ops.object.mode_set(mode="OBJECT")

# ---------------------------------------------------------------- 6. pesos automaticos (calor) e exporta
bpy.ops.object.select_all(action="DESELECT"); corpo.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
sem_peso = sum(1 for v in me.vertices if not v.groups)
print(f"PESOS: {len(me.vertices)} vertices, {sem_peso} sem peso")
bpy.ops.object.select_all(action="SELECT")
kw = dict(filepath=SAIDA, export_format="GLB", export_yup=True, export_apply=False, export_skins=True, export_animations=False, use_selection=True)
try:
    bpy.ops.export_scene.gltf(export_colors=True, **kw)
except TypeError:
    bpy.ops.export_scene.gltf(**kw)
tris = sum(len(p.vertices) - 2 for p in me.polygons)
print(f"PRONTO {SAIDA}: {tris} triangulos, {len(arm.bones)} ossos")
