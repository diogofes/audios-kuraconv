# GUARDADOS · pos-processamento de personagem 3D (Blender 4.x, sem tela)
# Recebe um GLB vindo de imagem-para-3D (ex.: Hunyuan3D-2 rodando no computador do Diogo) e devolve um GLB
# pronto para o jogo no celular: escala real, pes no chao, de frente para a camera, malha reduzida,
# esqueleto com os nomes que o jogo anima (Nome_quadril, Nome_tronco, Nome_cabeca, Nome_bracoE ...) e pesos automaticos.
#
# uso: blender -b --factory-startup -P src/blender/pos_personagem.py -- entrada.glb saida.glb Nome altura_m [triangulos] [giro_graus]
#      Nome = Zeca | Bento | Khamis | Mergulhador | Dom (Dom = cachorro: esqueleto de quatro patas)
#      giro_graus: gira o modelo em Z se ele nao vier olhando para -Y (frente do Blender).
#      No Dom o giro e aplicado DEPOIS da textura (a ficha e de perfil, cabeca para +X; no jogo a cabeca fica em -Y: use -90)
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
CAO = NOME == "Dom"
if GIRO and not CAO: me.transform(Matrix.Rotation(math.radians(GIRO), 4, "Z"))
zs = [v.co.z for v in me.vertices]; h = max(zs) - min(zs)
me.transform(Matrix.Scale(ALT / h, 4))
xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; z0 = min(v.co.z for v in me.vertices)
me.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -z0)))

# ---------------------------------------------------------------- 3. limpa e reduz para celular
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=ALT * .0008)
# farelos: tira pedacos soltos menores que LIMIAR (fracao do maior pedaco)
LIMIAR = .12
bm.verts.ensure_lookup_table(); vistos = set(); ilhas = []
for v0 in bm.verts:
    if v0.index in vistos: continue
    pilha = [v0]; ilha = []; vistos.add(v0.index)
    while pilha:
        v = pilha.pop(); ilha.append(v)
        for e in v.link_edges:
            o = e.other_vert(v)
            if o.index not in vistos: vistos.add(o.index); pilha.append(o)
    ilhas.append(ilha)
maior = max(len(i) for i in ilhas)
lixo = [v for i in ilhas if len(i) < maior * LIMIAR for v in i]
if lixo: bmesh.ops.delete(bm, geom=lixo, context="VERTS")
print(f"PEDACOS: {len(ilhas)} ilhas {sorted([len(i) for i in ilhas])[-6:]}, removidos {len(lixo)} vertices soltos")
bm.to_mesh(me); bm.free()
zs = [v.co.z for v in me.vertices]; h = max(zs) - min(zs)          # re-escala sem os farelos
me.transform(Matrix.Scale(ALT / h, 4))
xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; z0 = min(v.co.z for v in me.vertices)
me.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -z0)))
tris = sum(len(p.vertices) - 2 for p in me.polygons)
if tris > TRIS:
    d = corpo.modifiers.new("reduz", "DECIMATE"); d.ratio = TRIS / tris; d.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier="reduz")
for p in me.polygons: p.use_smooth = True

def silhueta(mesh, NL=360, NC=480):
    """silhueta da malha vista de frente, linha a linha (raios ao longo de +Y): lista de trechos [x0, x1] por linha, do topo para baixo"""
    from mathutils.bvhtree import BVHTree
    xs = [v.co.x for v in mesh.vertices]; zs = [v.co.z for v in mesh.vertices]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    bvh = BVHTree.FromPolygons([v.co for v in mesh.vertices], [p.vertices for p in mesh.polygons])
    ylo = min(v.co.y for v in mesh.vertices) - 1
    tm = []; zr = []
    for r in range(NL):
        z = z1 - (r + .5) / NL * (z1 - z0); cheio = []
        for c in range(NC):
            x = x0 + (c + .5) / NC * (x1 - x0)
            cheio.append(bvh.ray_cast(Vector((x, ylo, z)), Vector((0, 1, 0)))[0] is not None)
        tr = []; c = 0
        while c < NC:
            if cheio[c]:
                c0 = c
                while c < NC and cheio[c]: c += 1
                tr.append([x0 + c0 / NC * (x1 - x0), x0 + c / NC * (x1 - x0)])
            else: c += 1
        tm.append(tr); zr.append(z)
    return tm, zr

# ---------------------------------------------------------------- 3b. textura: projeta a imagem da ficha (frente) e as costas sintetizadas
if ATLAS:
    import json, os
    info = json.load(open(ATLAS.rsplit(".", 1)[0] + ".json")); bb = info["bbox"]; LIN = info.get("linhas")
    xs = [v.co.x for v in me.vertices]; zs = [v.co.z for v in me.vertices]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    def u_global(x): return bb[0] + (x - x0) / (x1 - x0) * (bb[2] - bb[0])
    NL = 360; tm = silhueta(me, NL)[0]
    def junta(tr, folga):   # une trechos separados por vaos pequenos
        out = []
        for a in tr:
            if out and a[0] - out[-1][1] < folga: out[-1] = [out[-1][0], a[1]]
            else: out.append(list(a))
        return out
    casou = [0, 0]
    def u_de(x, z):
        if not LIN: return u_global(x)
        t = min(max((z1 - z) / (z1 - z0), 0), .99999)
        # linha propria; se as partes nao casarem, tenta as linhas vizinhas (evita saltos de textura entre linhas)
        for d in (0, 1, -1, 2, -2, 3, -3, 5, -5, 8, -8, 12, -12):
            tt = min(max(t + d / NL, 0), .99999)
            r = casa(x, tm[int(tt * NL)], LIN[int(tt * len(LIN))])
            if r is not None:
                casou[0] += 1; return r
        casou[1] += 1
        return u_global(x)
    def casa(x, tmm, ti):
        for folga_m, folga_i in ((0, 0), ((x1 - x0) * .02, (bb[2] - bb[0]) * .02), ((x1 - x0) * .05, (bb[2] - bb[0]) * .05)):
            a = junta(tmm, folga_m) if folga_m else tmm; b = junta(ti, folga_i) if folga_i else ti
            if a and len(a) == len(b):
                k = min(range(len(a)), key=lambda i: 0 if a[i][0] <= x <= a[i][1] else min(abs(x - a[i][0]), abs(x - a[i][1])))
                f = (x - a[k][0]) / max(a[k][1] - a[k][0], 1e-6); f = min(max(f, 0), 1)
                # encolhe 1% para dentro: a borda da imagem e a parte mais incerta
                f = .01 + f * .98
                return b[k][0] + f * (b[k][1] - b[k][0])
        return None
    uv = me.uv_layers.new(name="UVMap"); me.uv_layers.active = uv
    cache = {}
    esc_u = (bb[2] - bb[0]) / (x1 - x0); rasgo = 0
    for p in me.polygons:
        frente = p.normal.y < 0                       # -Y do Blender = lado que olha para a camera da ficha
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index
            if vi not in cache:
                co = me.vertices[vi].co
                cache[vi] = (u_de(co.x, co.z), bb[1] + (z1 - co.z) / (z1 - z0) * (bb[3] - bb[1]))
        vis = [me.loops[li].vertex_index for li in p.loop_indices]
        us = [cache[vi][0] for vi in vis]; xs_f = [me.vertices[vi].co.x for vi in vis]
        # face "rasgada" (vertices casados com partes diferentes): usa um deslocamento so, o do vertice do meio
        rasgada = (max(us) - min(us)) > (max(xs_f) - min(xs_f)) * esc_u * 2.5 + .004
        if rasgada:
            rasgo += 1
            k = sorted(range(len(us)), key=lambda i: us[i])[len(us) // 2]
            off = us[k] - u_global(xs_f[k])
        for i, li in enumerate(p.loop_indices):
            u, v = cache[vis[i]]
            if rasgada: u = u_global(xs_f[i]) + off
            uv.data[li].uv = ((u * .5) if frente else (.5 + (1 - u) * .5), 1 - v)
    print(f"FACES rasgadas corrigidas: {rasgo}")
    print(f"SILHUETA: {casou[0]} vertices casados por parte, {casou[1]} pela caixa")
    mat = bpy.data.materials.new(NOME + "_pele"); mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]; bsdf.inputs["Roughness"].default_value = .62
    tx = mat.node_tree.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.abspath(ATLAS)); tx.interpolation = "Linear"
    mat.node_tree.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
    me.materials.clear(); me.materials.append(mat)
    print("TEXTURA projetada de", ATLAS)
if CAO and GIRO:
    me.transform(Matrix.Rotation(math.radians(GIRO), 4, "Z"))
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    me.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, 0)))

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
SIL = None
def y_medio(x, z, r=.035):
    vs = [v.y for v in V if abs(v.x - x) < r * H and abs(v.z - z) < r * H]
    return sum(vs) / len(vs) if vs else 0
def braco_sil(lado, pz):
    """braco pela silhueta de frente: o trecho mais de fora, separado do tronco. Axila = linha mais alta separada; mao = mais baixa."""
    global SIL
    if SIL is None: SIL = silhueta(me, 300, 400)
    tm_, zr_ = SIL; seq = []
    for tr, z in zip(tm_, zr_):
        if not (.25 * H < z < .88 * H) or len(tr) < 2: continue
        sp = max(tr, key=lambda a: lado * (a[0] + a[1]) / 2); c = (sp[0] + sp[1]) / 2
        if lado * c > .11 * H and lado * sp[0] > 0 if lado > 0 else lado * c > .11 * H and sp[1] < 0:
            seq.append((z, c, sp[1] - sp[0]))
    if len(seq) < 15: return None
    seq.sort(key=lambda a: -a[0])
    # so o trecho continuo a partir do topo (a axila), descendo
    run = [seq[0]]
    for a in seq[1:]:
        if run[-1][0] - a[0] < 4 * H / 300: run.append(a)
        else: break
    if len(run) < 15: return None
    axila, fundo = run[0], run[-1]
    def em(z):
        a = min(run, key=lambda a: abs(a[0] - z)); return a[1]
    ombro_z = min(axila[0] + .07 * H, pz - .035 * H); ombro_x = axila[1] - lado * axila[2] * .55
    mao_z = fundo[0] + .01 * H; pulso_z = fundo[0] + .085 * H * (1.18 / max(H, 1.18)) ** 0 * .9
    pulso_x = em(pulso_z); mao_x = em(mao_z)
    cot_z = (ombro_z + pulso_z) / 2; cot_x = em(cot_z)
    P = lambda x, z, dy=0: Vector((x, y_medio(x, z) + dy, z))
    ombro = Vector((ombro_x, y_medio(ombro_x, ombro_z), ombro_z))
    return ombro, P(cot_x, cot_z, .005 * H), P(pulso_x, pulso_z), P(mao_x, mao_z)
def pescoco_sil():
    """linha mais estreita acima dos ombros (um trecho so)"""
    global SIL
    if SIL is None: SIL = silhueta(me, 300, 400)
    cands = [(tr[0][1] - tr[0][0], z) for tr, z in zip(*SIL) if .62 * H < z < .92 * H and len(tr) == 1]
    return min(cands)[1] if cands else .79 * H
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
def esqueleto_cao():
    # cabeca em -Y, rabo em +Y. Acha patas, peito, quadril, cabeca e rabo pela malha.
    ys = [v.y for v in V]; y0, y1 = min(ys), max(ys); L = y1 - y0
    pernas = [v for v in V if v.z < .30 * H]
    ym = centro(pernas).y if pernas else 0
    def pata(frente, lado):
        vs = [v for v in pernas if (v.y < ym) == frente and v.x * lado > 0]
        if len(vs) < 10: vs = [v for v in pernas if (v.y < ym) == frente]
        c = centro(vs); pe = Vector((c.x, c.y, .03 * H))
        return Vector((c.x * .8, c.y, .55 * H)), pe
    fe, fd, te, td = pata(True, 1), pata(True, -1), pata(False, 1), pata(False, -1)
    peito = Vector((0, (fe[0].y + fd[0].y) / 2, .6 * H)); anca = Vector((0, (te[0].y + td[0].y) / 2, .6 * H))
    cab = [v for v in V if v.z > .72 * H and v.y < peito.y + .05 * L]
    cc = centro(cab) or Vector((0, y0 + .1 * L, .85 * H))
    pesc = Vector((0, peito.y - .03 * L, .7 * H))
    traseira = [v for v in V if v.y > anca.y + .04 * L and v.z > .25 * H]
    ponta = max(traseira, key=lambda v: v.y) if traseira else Vector((0, y1, .5 * H))
    base = Vector((0, anca.y + .06 * L, .62 * H))
    osso("corpo", anca, peito)
    osso("cabeca", pesc, Vector((0, cc.y - .06 * L, cc.z)), "corpo")
    osso("rabo", base, Vector((0, ponta.y, ponta.z)), "corpo")
    for n, (top, pe) in (("FE", fe), ("FD", fd), ("TE", te), ("TD", td)): osso("pata" + n, top, pe, "corpo")
if CAO: esqueleto_cao()
else:
  pz = pescoco_sil(); print(f"PESCOCO em {pz / H:.2f} da altura")
  osso("quadril", Vector((0, 0, .47 * H)), Vector((0, 0, .56 * H)))
  osso("tronco", Vector((0, 0, .56 * H)), Vector((0, 0, pz - .01 * H)), "quadril", True)
  osso("cabeca", Vector((0, 0, pz)), Vector((0, 0, 1.0 * H)), "tronco")
  BS = {1: braco_sil(1, pz), -1: braco_sil(-1, pz)}
  espelha = lambda pts: tuple(Vector((-q.x, q.y, q.z)) for q in pts)
  for l in (1, -1):
    if BS[l] is None and BS[-l] is not None: BS[l] = espelha(BS[-l]); print("BRACO", l, "espelhado do outro lado")
  for lado, s in ((1, "E"), (-1, "D")):
    print("BRACO", s, "pela silhueta" if BS[lado] else "pela faixa (antigo)")
    ombro, cot, pul, mao = BS[lado] or braco(lado)
    osso("braco" + s, ombro, cot, "tronco"); osso("antebraco" + s, cot, pul, "braco" + s, True); osso("mao" + s, pul, mao, "antebraco" + s, True)
    q, j, t, p = perna(lado)
    osso("coxa" + s, q, j, "quadril"); osso("perna" + s, j, t, "coxa" + s, True); osso("pe" + s, t, p, "perna" + s, True)
bpy.ops.object.mode_set(mode="OBJECT")
for b in arm.bones: print("OSSO %-16s %s -> %s" % (b.name, tuple(round(c, 3) for c in b.head_local), tuple(round(c, 3) for c in b.tail_local)))

# ---------------------------------------------------------------- 6. pesos automaticos (calor) e exporta
def pesos_por_calor(ob):
    # o calor do Blender falha em malhas pequenas: calcula com tudo 10x maior (os pesos nao mudam com a escala)
    for g in list(ob.vertex_groups): ob.vertex_groups.remove(g)
    for m in list(ob.modifiers): ob.modifiers.remove(m)
    ob.parent = None; ob.matrix_world = Matrix.Identity(4)
    ob.scale = (10, 10, 10); rig.scale = (10, 10, 10); bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    ob.scale = (1, 1, 1); rig.scale = (1, 1, 1); ob.matrix_parent_inverse = Matrix.Identity(4); bpy.context.view_layer.update()
    return sum(1 for v in ob.data.vertices if not v.groups)
def ilhas_de(mesh):
    bx = bmesh.new(); bx.from_mesh(mesh); bx.verts.ensure_lookup_table(); vis = set(); ils = []
    for v0 in bx.verts:
        if v0.index in vis: continue
        pl = [v0]; il = []; vis.add(v0.index)
        while pl:
            v = pl.pop(); il.append(v.index)
            for e in v.link_edges:
                o = e.other_vert(v)
                if o.index not in vis: vis.add(o.index); pl.append(o)
        ils.append(il)
    bx.free(); return sorted(ils, key=len)
def so_maior(ob):
    ils = ilhas_de(ob.data)
    if len(ils) > 1:
        bx = bmesh.new(); bx.from_mesh(ob.data); bx.verts.ensure_lookup_table()
        bmesh.ops.delete(bx, geom=[bx.verts[i] for il in ils[:-1] for i in il], context="VERTS"); bx.to_mesh(ob.data); bx.free()
    return ils
def pesos_por_distancia(ob):
    # ultimo recurso: peso pela distancia ao segmento de cada osso (suave, os 3 mais proximos)
    for g in list(ob.vertex_groups): ob.vertex_groups.remove(g)
    grupos = {b.name: ob.vertex_groups.new(name=b.name) for b in arm.bones}
    segs = [(b.name, b.head_local.copy(), b.tail_local.copy()) for b in arm.bones]
    for v in ob.data.vertices:
        ds = []
        for n, h, t in segs:
            ht = t - h; f = max(0, min(1, (v.co - h).dot(ht) / max(ht.length_squared, 1e-9)))
            ds.append(((v.co - (h + ht * f)).length, n))
        ds.sort(); ws = [(1 / (d + H * .01) ** 4, n) for d, n in ds[:3]]; tot = sum(w for w, _ in ws)
        for w, n in ws: grupos[n].add([v.index], w / tot, "REPLACE")
    ob.parent = rig; ob.matrix_parent_inverse = Matrix.Identity(4)
    am = ob.modifiers.new("esqueleto", "ARMATURE"); am.object = rig

sem_peso = pesos_por_calor(corpo)
print(f"PESOS (direto, 10x): {len(me.vertices)} vertices, {sem_peso} sem peso")
if sem_peso > len(me.vertices) * .01:
    # malha vinda de IA costuma ser aberta/remendada e o calor falha: calcula numa copia fechada (voxel) e transfere
    ok = False
    for vox in (.01, .016, .024, .035):
        prox = corpo.copy(); prox.data = corpo.data.copy(); prox.name = "proxy"; bpy.context.scene.collection.objects.link(prox)
        for m in list(prox.modifiers): prox.modifiers.remove(m)
        prox.parent = None; prox.matrix_world = Matrix.Identity(4)
        rm = prox.modifiers.new("voxel", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = ALT * vox
        bpy.ops.object.select_all(action="DESELECT"); prox.select_set(True); bpy.context.view_layer.objects.active = prox
        bpy.ops.object.modifier_apply(modifier="voxel")
        ils = so_maior(prox); tot = sum(len(i) for i in ils)
        sp = pesos_por_calor(prox) if len(ils[-1]) > tot * .8 else -1
        print(f"PROXY voxel {vox}: {len(ils)} ilhas, maior {len(ils[-1])} de {tot}; sem peso {sp}")
        if sp == 0: ok = True; break
        bpy.data.objects.remove(prox)
    for g in list(corpo.vertex_groups): corpo.vertex_groups.remove(g)
    for m in list(corpo.modifiers): corpo.modifiers.remove(m)
    if ok:
        for b in arm.bones: corpo.vertex_groups.new(name=b.name)
        dt = corpo.modifiers.new("passa", "DATA_TRANSFER"); dt.object = prox
        dt.use_vert_data = True; dt.data_types_verts = {"VGROUP_WEIGHTS"}; dt.vert_mapping = "POLYINTERP_NEAREST"
        dt.layers_vgroup_select_src = "ALL"; dt.layers_vgroup_select_dst = "NAME"
        bpy.ops.object.select_all(action="DESELECT"); corpo.select_set(True); bpy.context.view_layer.objects.active = corpo
        bpy.ops.object.modifier_apply(modifier="passa")
        bpy.data.objects.remove(prox)
        corpo.parent = rig; corpo.matrix_parent_inverse = Matrix.Identity(4)
        am = corpo.modifiers.new("esqueleto", "ARMATURE"); am.object = rig
        modo = "transferidos da copia voxel"
    else:
        pesos_por_distancia(corpo); modo = "por distancia"
    sem_peso = sum(1 for v in me.vertices if not v.groups)
    print(f"PESOS ({modo}): {len(me.vertices)} vertices, {sem_peso} sem peso")
# vertices que ficaram sem peso herdam do vizinho mais proximo com peso (sem isso viram espinhos no jogo)
orfaos = [v for v in me.vertices if not v.groups]
if orfaos:
    from mathutils.kdtree import KDTree
    com = [v for v in me.vertices if v.groups]; kd = KDTree(len(com))
    for i, v in enumerate(com): kd.insert(v.co, i)
    kd.balance()
    for v in orfaos:
        _, i, _ = kd.find(v.co)
        for g in com[i].groups: corpo.vertex_groups[g.group].add([v.index], g.weight, "REPLACE")
    print(f"ORFAOS: {len(orfaos)} vertices herdaram peso do vizinho")
bpy.ops.object.select_all(action="SELECT")
kw = dict(filepath=SAIDA, export_format="GLB", export_yup=True, export_apply=False, export_skins=True, export_animations=False, use_selection=True)
try:
    bpy.ops.export_scene.gltf(export_colors=True, **kw)
except TypeError:
    bpy.ops.export_scene.gltf(**kw)
tris = sum(len(p.vertices) - 2 for p in me.polygons)
print(f"PRONTO {SAIDA}: {tris} triangulos, {len(arm.bones)} ossos")
