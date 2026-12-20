# GUARDADOS · Held Breath · fabrica de modelos 3D (Blender 4.x, sem tela)
# uso: blender -b -P src/blender/monta_3d.py -- <pasta_saida>
# Gera, 100% local e procedural:
#   barco.glb        dhow de pesca de perolas (casco, convés, mastro, vela enrolada, props)
#   personagens.glb  Khamis, Mergulhador, Bento, Zeca e Dom, com juntas nomeadas para animar no three.js
#   fundo.glb        pedras, ostras, algas e corais para espalhar no fundo do mar
# Cores vao em atributo de vertice (COLOR_0): 1 material por arquivo, poucas chamadas de desenho no celular.
import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Matrix, Quaternion

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/tmp/glb"
os.makedirs(OUT, exist_ok=True)
random.seed(7)

def lin(h):  # hex sRGB -> linear
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

def mix(a, b, t): return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))

def nova_cena():
    global MAT
    MAT = None
    bpy.ops.wm.read_factory_settings(use_empty=True)

MAT = None
def material():
    global MAT
    if MAT is not None: return MAT
    MAT = bpy.data.materials.new("Cor"); MAT.use_nodes = True
    bsdf = MAT.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (1, 1, 1, 1); bsdf.inputs["Roughness"].default_value = .75
    vc = MAT.node_tree.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
    MAT.node_tree.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    return MAT

# ---------------------------------------------------------------- construtor de segmentos
class Seg:
    """Uma malha (um no do glTF). Primitivas sao somadas num bmesh so, cada uma com sua cor."""
    def __init__(s, nome):
        s.nome = nome; s.bm = bmesh.new(); s.col = s.bm.loops.layers.float_color.new("Col")

    def _pinta(s, verts, rgb, fn=None, liso=True):
        fs = set(f for v in verts for f in v.link_faces)
        for f in fs:
            f.smooth = liso
            for l in f.loops:
                c = fn(l.vert.co, rgb) if fn else rgb
                l[s.col] = (*c, 1.0)

    def _pos(s, verts, centro, escala=(1, 1, 1), rot=None):
        for v in verts:
            co = Vector((v.co.x * escala[0], v.co.y * escala[1], v.co.z * escala[2]))
            if rot: co = rot @ co
            v.co = co + Vector(centro)

    def esfera(s, centro, r, rgb, escala=(1, 1, 1), u=16, v=10, rot=None, fn=None, forma=1.0):
        res = bmesh.ops.create_uvsphere(s.bm, u_segments=u, v_segments=v, radius=r)
        vs = res["verts"]
        if forma != 1.0:  # superelipsoide: < 1 deixa mais quadrado (almofada)
            for vv in vs:
                c = vv.co / r
                vv.co = Vector([math.copysign(abs(x) ** forma, x) for x in c]) * r
        s._pos(vs, centro, escala, rot); s._pinta(vs, rgb, fn); return vs

    def capsula(s, a, b, r, rgb, u=12, v=8, fn=None, r2=None):
        a, b = Vector(a), Vector(b); d = b - a; L = d.length
        res = bmesh.ops.create_uvsphere(s.bm, u_segments=u, v_segments=v, radius=r)
        vs = res["verts"]
        for vv in vs:
            if vv.co.z > 1e-5:
                if r2: k = r2 / r; vv.co.x *= k; vv.co.y *= k; vv.co.z *= k
                vv.co.z += L
        q = Vector((0, 0, 1)).rotation_difference(d.normalized())
        s._pos(vs, a, (1, 1, 1), q.to_matrix()); s._pinta(vs, rgb, fn); return vs

    def cilindro(s, centro, r1, r2, alt, rgb, seg=14, rot=None, tampa=True, fn=None, liso=True):
        res = bmesh.ops.create_cone(s.bm, cap_ends=tampa, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=alt)
        vs = res["verts"]; s._pos(vs, centro, (1, 1, 1), rot); s._pinta(vs, rgb, fn, liso); return vs

    def caixa(s, centro, tam, rgb, rot=None, fn=None):
        res = bmesh.ops.create_cube(s.bm, size=1.0); vs = res["verts"]
        s._pos(vs, centro, tam, rot); s._pinta(vs, rgb, fn, liso=False); return vs

    def toro(s, centro, R, r, rgb, seg=20, lados=8, rot=None, escala=(1, 1, 1), fn=None):
        vs = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            for j in range(lados):
                b = 2 * math.pi * j / lados
                vs.append(s.bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
        for i in range(seg):
            for j in range(lados):
                i2, j2 = (i + 1) % seg, (j + 1) % lados
                s.bm.faces.new((vs[i * lados + j], vs[i2 * lados + j], vs[i2 * lados + j2], vs[i * lados + j2]))
        s._pos(vs, centro, escala, rot); s._pinta(vs, rgb, fn); return vs

    def objeto(s, pivo=(0, 0, 0)):
        me = bpy.data.meshes.new(s.nome)
        s.bm.normal_update(); s.bm.to_mesh(me); s.bm.free()
        me.transform(Matrix.Translation(-Vector(pivo)))
        try:
            me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(50)
        except AttributeError:
            pass
        if me.color_attributes:
            me.color_attributes.active_color_index = 0
            try: me.color_attributes.render_color_index = 0
            except Exception: pass
        me.materials.append(material())
        ob = bpy.data.objects.new(s.nome, me); bpy.context.scene.collection.objects.link(ob)
        ob.location = Vector(pivo); return ob

def vazio(nome, pos=(0, 0, 0), pai=None):
    ob = bpy.data.objects.new(nome, None); bpy.context.scene.collection.objects.link(ob)
    ob.empty_display_size = .2
    if pai: liga(ob, pai, pos)
    else: ob.location = Vector(pos)
    return ob

def liga(filho, pai, pos_mundo):
    """parenta sem matriz inversa: local = mundo - mundo do pai (sem rotacoes nos pais)"""
    filho.parent = pai
    filho.location = Vector(pos_mundo) - mundo(pai)

def mundo(ob):
    p = Vector((0, 0, 0)); o = ob
    while o: p += o.location; o = o.parent
    return p

def exporta(nome):
    caminho = os.path.join(OUT, nome)
    kw = dict(filepath=caminho, export_format="GLB", export_apply=True, export_yup=True,
              export_texcoords=False, export_materials="EXPORT", export_animations=False, export_cameras=False, export_lights=False)
    try:
        bpy.ops.export_scene.gltf(export_colors=True, **kw)
    except TypeError:
        bpy.ops.export_scene.gltf(export_vertex_color="ACTIVE", **kw)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.context.scene.objects if o.type == "MESH")
    print(f"EXPORTADO {nome}: {os.path.getsize(caminho)//1024} KB, {tris} triangulos")

# ================================================================= PERSONAGENS
PELE_K = lin("#a86a44"); PELE_M = lin("#8e5634"); PELE_B = lin("#c98d64"); PELE_Z = lin("#b97a52")
PRETO = lin("#1d1512"); BRANCO = lin("#f7f4ee")

def rosto(sg, c, r, pele, cab, olho=lin("#3a2414"), brava=0.0, bochecha=True, sorriso=True):
    c = Vector(c)
    def sup(x, y, z, k=1.0):
        d = Vector((x, y, z)).normalized(); return c + d * r * k
    for lado in (-1, 1):
        e = sup(.36 * lado, -.86, .10, .93)
        sg.esfera(e, r * .25, BRANCO, escala=(1, .55, 1.12), u=12, v=8)
        sg.esfera(e + Vector((0, -r * .1, -r * .01)), r * .16, olho, escala=(1, .5, 1.1), u=10, v=6)
        sg.esfera(e + Vector((0, -r * .13, -r * .02)), r * .09, PRETO, escala=(1, .5, 1), u=8, v=6)
        sg.esfera(e + Vector((r * .05 * lado, -r * .17, r * .06)), r * .035, (1, 1, 1), u=6, v=4)
        sb = sup(.37 * lado, -.82, .40, 1.0)
        a = sb + Vector((-.11 * r * lado, 0, -brava * r * .06)); b = sb + Vector((.12 * r * lado, 0, brava * r * .05))
        sg.capsula(a, b, r * .045, cab, u=6, v=4)
        sg.esfera(sup(lado, -.05, .02, .98), r * .22, mix(pele, (0, 0, 0), .08), escala=(.55, 1, 1.15), u=10, v=6)  # orelha
        if bochecha: sg.esfera(sup(.55 * lado, -.78, -.25, .93), r * .14, mix(pele, lin("#e0605a"), .35), escala=(1, .35, .7), u=8, v=5)
    sg.esfera(sup(0, -1, -.18, .98), r * .14, mix(pele, (0, 0, 0), .05), escala=(1, .9, .9), u=10, v=6)  # nariz
    if sorriso:
        for i in range(7):
            t = (i - 3) / 3; p = sup(t * .26, -.93, -.44 + .09 * t * t, .985)
            sg.esfera(p, r * .045, lin("#5a2620"), u=6, v=4)
    else:
        sg.capsula(sup(-.12, -.94, -.45, .985), sup(.12, -.94, -.45, .985), r * .04, lin("#5a2620"), u=6, v=4)

def cabelo_curto(sg, c, r, cor, franja=.55, k=1.07):
    vs = sg.esfera(c, r * k, cor, u=18, v=12)
    mata = []
    for v in vs:
        p = (v.co - Vector(c)) / (r * k)
        if p.z < -.05 and not (p.y > .15 and p.z > -.55): mata.append(v)
        elif p.y < -.45 and p.z < franja: mata.append(v)
    bmesh.ops.delete(sg.bm, geom=mata, context="VERTS")

def cachos(sg, c, r, cor):
    random.seed(3)
    for i in range(46):
        a = random.uniform(0, 2 * math.pi); z = random.uniform(-.15, 1)
        d = Vector((math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z))
        if d.y < -.4 and d.z < .55: continue
        sg.esfera(Vector(c) + d * r * 1.0, r * random.uniform(.2, .28), mix(cor, (0, 0, 0), random.uniform(0, .25)), u=8, v=6)

def pessoa(nome, H, pele, cab, roupa, cabeca_k=.115, tipo="menino", detalhes=None):
    """Monta um humano estilizado. roupa: dict(top, top_cor, baixo, baixo_cor, pe_cor, listras)"""
    raiz = vazio(nome)
    rh = cabeca_k * H
    zq = .47 * H; zo = .70 * H; zp = .25 * H; zt = .045 * H
    ombro = .142 * H if tipo != "adulto" else .165 * H
    quad = Seg(nome + "_quadril")
    bc = roupa["baixo_cor"]
    if roupa["baixo"] == "short":
        quad.cilindro((0, 0, zq - .03 * H), .115 * H, .125 * H, .14 * H, bc)
    elif roupa["baixo"] == "calca":
        quad.cilindro((0, 0, zq), .112 * H, .118 * H, .09 * H, bc)
    else:  # pano enrolado (izar)
        quad.cilindro((0, 0, zq - .07 * H), .118 * H, .15 * H, .24 * H, bc, seg=16)
        quad.toro((0, 0, zq + .045 * H), .115 * H, .02 * H, mix(bc, (0, 0, 0), .12), seg=18, lados=6)
    oq = quad.objeto((0, 0, zq)); liga(oq, raiz, (0, 0, zq))

    tr = Seg(nome + "_tronco")
    tc = roupa.get("top_cor", pele)
    lis = roupa.get("listras")
    fn = None
    if lis: fn = lambda co, rgb: lis[0] if int((co.z - zq) / (.035 * H)) % 2 else lis[1]
    larg = .135 * H if tipo != "adulto" else .155 * H
    tr.esfera((0, 0, (zq + zo) / 2 + .01 * H), 1, tc, escala=(larg, .085 * H, (zo - zq) / 2 + .045 * H), u=18, v=12, forma=.7, fn=fn)
    if roupa["top"] == "tunica":
        tr.cilindro((0, 0, zq - .02 * H), larg * .98, larg * 1.08, .16 * H, tc, seg=18)
    tr.cilindro((0, 0, zo + .04 * H), .045 * H, .05 * H, .07 * H, pele, seg=10)  # pescoco
    if detalhes == "fitaam":  # cordao com o prendedor de nariz de madeira no peito
        tr.toro((0, -.01 * H, zo + .01 * H), .06 * H, .006 * H, lin("#6b4a2b"), seg=16, lados=4, rot=Matrix.Rotation(math.radians(-25), 3, "X"))
        tr.caixa((0, -.095 * H, zo - .07 * H), (.035 * H, .015 * H, .05 * H), lin("#8a5a32"))
    ot = tr.objeto((0, 0, zq)); liga(ot, oq, (0, 0, zq))

    cz = zo + .06 * H + rh * .92
    cb = Seg(nome + "_cabeca")
    cb.esfera((0, 0, cz), rh, pele, escala=(1, .96, 1.04), u=20, v=14)
    rosto(cb, (0, 0, cz), rh, pele, cab, bochecha=tipo != "adulto", brava=.6 if nome == "Bento" else 0)
    if nome == "Zeca":
        cachos(cb, (0, 0, cz), rh, cab)
        bone = lin("#d08a2a")
        vs = cb.esfera((0, 0, cz + rh * .12), rh * 1.1, bone, escala=(1, 1, .82), u=18, v=10)
        bmesh.ops.delete(cb.bm, geom=[v for v in vs if v.co.z < cz + rh * .12], context="VERTS")
        cb.cilindro((0, rh * 1.05, cz + rh * .14), rh * .72, rh * .72, rh * .05, mix(bone, (0, 0, 0), .15), seg=16, rot=None)
        cb.esfera((0, 0, cz + rh * 1.0), rh * .1, mix(bone, (0, 0, 0), .2), u=8, v=6)
    elif nome == "Khamis":
        cabelo_curto(cb, (0, 0, cz), rh, cab, franja=.4)
        verm = lin("#b8322a")
        vs = cb.esfera((0, 0, cz + rh * .05), rh * 1.13, verm, escala=(1, 1, .95), u=18, v=10,
                       fn=lambda co, rgb: mix(rgb, (0, 0, 0), .18) if int((co.z) / (rh * .12)) % 2 else rgb)
        bmesh.ops.delete(cb.bm, geom=[v for v in vs if v.co.z < cz + rh * .25], context="VERTS")
        cb.toro((0, 0, cz + rh * .32), rh * 1.06, rh * .14, mix(verm, (0, 0, 0), .1), seg=22, lados=8)
        cb.esfera((rh * .55, rh * .85, cz + rh * .2), rh * .25, verm, escala=(1, 1, 1.4), u=8, v=6)  # no do pano
    else:
        cabelo_curto(cb, (0, 0, cz), rh, cab, franja=.5 if nome == "Bento" else .62)
        if nome == "Bento":
            for i in range(7):
                a = -1.2 + i * .4
                cb.esfera((math.sin(a) * rh * .55, -rh * .72, cz + rh * (.62 + .08 * math.cos(a * 2))), rh * .2, cab, escala=(1, .7, .8), u=8, v=6)
    ocb = cb.objeto((0, 0, zo + .06 * H)); liga(ocb, ot, (0, 0, zo + .06 * H))

    manga = roupa["top"] in ("camiseta", "tunica")
    for lado, sfx in ((1, "E"), (-1, "D")):
        sh = Vector((lado * ombro, 0, zo - .01 * H)); el = Vector((lado * (ombro + .02 * H), .01 * H, zo - .21 * H)); pu = Vector((lado * (ombro + .03 * H), -.01 * H, zo - .40 * H))
        br = Seg(f"{nome}_braco{sfx}")
        br.capsula(sh, el, .042 * H, pele, u=10, v=6)
        if manga: br.capsula(sh, sh + (el - sh) * .55, .055 * H, tc, u=12, v=6, fn=fn)
        ob = br.objeto(sh); liga(ob, ot, sh)
        an = Seg(f"{nome}_antebraco{sfx}")
        an.capsula(el, pu, .038 * H, pele, u=10, v=6)
        an.esfera(pu + Vector((0, -.005 * H, -.035 * H)), .05 * H, pele, escala=(.8, .9, 1.1), u=10, v=6)
        oa = an.objeto(el); liga(oa, ob, el)

        hp = Vector((lado * .065 * H, 0, zq - .02 * H)); jo = Vector((lado * .07 * H, -.005 * H, zp)); tz = Vector((lado * .07 * H, 0, zt + .02 * H))
        cx = Seg(f"{nome}_coxa{sfx}")
        perna_cor = bc if roupa["baixo"] == "calca" else pele
        cx.capsula(hp, jo, .058 * H, perna_cor, u=10, v=6)
        if roupa["baixo"] == "short": cx.capsula(hp, hp + (jo - hp) * .55, .07 * H, bc, u=12, v=6)
        oc = cx.objeto(hp); liga(oc, oq, hp)
        pn = Seg(f"{nome}_perna{sfx}")
        pn.capsula(jo, tz, .048 * H, perna_cor, u=10, v=6)
        pe = roupa.get("pe_cor", pele)
        pn.esfera(tz + Vector((0, -.04 * H, -.012 * H)), 1, pe, escala=(.05 * H, .09 * H, .035 * H), u=12, v=8, forma=.8)
        op = pn.objeto(jo); liga(op, oc, jo)
    return raiz

def cachorro():
    raiz = vazio("Dom")
    G = lin("#8f9396"); GE = lin("#6f7376"); CLARO = lin("#b5b8ba"); AMBAR = lin("#c98a2c")
    zc = .52
    co = Seg("Dom_corpo")
    co.esfera((0, 0, zc), 1, G, escala=(.17, .36, .16), u=18, v=12, forma=.92)
    co.esfera((0, -.2, zc + .01), .19, G, escala=(1, 1, 1.05), u=14, v=10)  # peito
    co.esfera((0, -.24, zc - .08), .12, CLARO, escala=(1, .8, 1), u=10, v=6)
    co.capsula((0, -.26, zc + .08), (0, -.36, zc + .3), .085, G, u=12, v=8)  # pescoco
    co.toro((0, -.32, zc + .2), .095, .022, lin("#6b3d1f"), seg=18, lados=6, rot=Matrix.Rotation(math.radians(-35), 3, "X"))
    co.cilindro((0, -.42, zc + .12), .035, .035, .008, lin("#d9b44a"), seg=14, rot=Matrix.Rotation(math.radians(90), 3, "X"))
    oc = co.objeto((0, 0, zc)); liga(oc, raiz, (0, 0, zc))

    hz = zc + .36; hy = -.4
    cb = Seg("Dom_cabeca")
    cb.esfera((0, hy, hz), .12, G, escala=(.95, 1.1, .95), u=16, v=12)
    cb.capsula((0, hy - .06, hz - .02), (0, hy - .2, hz - .05), .065, G, u=12, v=8, r2=.055)  # focinho
    cb.esfera((0, hy - .255, hz - .03), .03, lin("#3a3132"), escala=(1.2, 1, .9), u=10, v=6)  # nariz
    for lado in (-1, 1):
        e = Vector((lado * .055, hy - .1, hz + .035))
        cb.esfera(e, .028, AMBAR, escala=(1, .6, 1), u=10, v=6)
        cb.esfera(e + Vector((0, -.012, 0)), .015, PRETO, escala=(1, .5, 1), u=8, v=4)
        cb.esfera(e + Vector((lado * .006, -.019, .01)), .006, (1, 1, 1), u=6, v=4)
        cb.capsula(e + Vector((-lado * .02, 0, .03)), e + Vector((lado * .02, 0, .04)), .008, GE, u=6, v=4)
    ocb = cb.objeto((0, -.36, zc + .3)); liga(ocb, oc, (0, -.36, zc + .3))
    for lado, sfx in ((1, "E"), (-1, "D")):
        p = Vector((lado * .1, hy + .02, hz + .06))
        orl = Seg("Dom_orelha" + sfx)
        orl.esfera(p + Vector((lado * .04, 0, -.1)), 1, GE, escala=(.025, .075, .12), u=10, v=8)
        oo = orl.objeto(p); liga(oo, ocb, p)
    for (x, y, n) in ((.09, -.24, "FE"), (-.09, -.24, "FD"), (.1, .26, "TE"), (-.1, .26, "TD")):
        top = Vector((x, y, zc - .02)); pe = Vector((x * 1.05, y - .01, .04))
        pt = Seg("Dom_pata" + n)
        if n[0] == "T":
            pt.esfera(top + Vector((0, .02, .02)), .1, G, escala=(.7, 1, 1.2), u=10, v=8)
            pt.capsula(top + Vector((0, .05, -.05)), Vector((x, y + .06, .2)), .045, G, u=10, v=6)
            pt.capsula(Vector((x, y + .06, .2)), pe, .035, G, u=10, v=6)
        else:
            pt.capsula(top, pe, .042, G, u=10, v=6, r2=.035)
        pt.esfera(pe + Vector((0, -.03, -.01)), .045, mix(G, CLARO, .3), escala=(1, 1.3, .6), u=10, v=6)
        op = pt.objeto(top); liga(op, oc, top)
    rb = Seg("Dom_rabo"); b = Vector((0, .35, zc + .08))
    rb.capsula(b, b + Vector((0, .3, .12)), .03, G, u=8, v=6, r2=.018)
    orb = rb.objeto(b); liga(orb, oc, b)
    return raiz

def faz_personagens():
    nova_cena()
    k = pessoa("Khamis", 1.62, PELE_K, PRETO, dict(top="tunica", top_cor=BRANCO, baixo="pano", baixo_cor=lin("#ece6d8")), cabeca_k=.1, tipo="jovem")
    m = pessoa("Mergulhador", 1.74, PELE_M, PRETO, dict(top="nada", baixo="pano", baixo_cor=lin("#efe9dc")), cabeca_k=.092, tipo="adulto", detalhes="fitaam")
    b = pessoa("Bento", 1.48, PELE_B, lin("#2a1c14"), dict(top="camiseta", top_cor=lin("#1f2a4a"), baixo="calca", baixo_cor=lin("#b9a27c"), pe_cor=lin("#f2f2f2")), cabeca_k=.118)
    z = pessoa("Zeca", 1.18, PELE_Z, lin("#2b1a10"), dict(top="camiseta", top_cor=lin("#e9dcc0"), listras=(lin("#e9dcc0"), lin("#b89a72")), baixo="short", baixo_cor=lin("#6b6a3a")), cabeca_k=.135)
    d = cachorro()
    for i, o in enumerate((k, m, b, z, d)): o.location.x = i * 1.2  # lado a lado (o jogo reposiciona)
    exporta("personagens.glb")

# ================================================================= BARCO
def casco(sg, L=10.0, B=2.8, D=1.05, s0=.62):
    NS, NP = 40, 26
    linhas = []
    for i in range(NS + 1):
        t = -1 + 2 * i / NS
        b = B / 2 * max(0.0, 1 - abs(t) ** 2.2) ** .5
        d = D * max(0.0, 1 - t * t) ** .35 + .05
        s = s0 + (.8 if t > 0 else 1.0) * abs(t) ** 3
        anel = []
        for j in range(NP + 1):
            f = math.pi * j / NP
            sf = abs(math.sin(f)) ** .7
            y = b * math.cos(f); z = s - (s + d) * sf
            h = (z + d) / (s + d)                      # 0 na quilha, 1 na borda
            x = t * L / 2 * (.80 + .20 * h) + (.55 if t > 0 else .25) * max(0.0, abs(t) - .6) * h * (1 if t > 0 else -1)
            anel.append(sg.bm.verts.new((x, y, z)))
        linhas.append(anel)
    for i in range(NS):
        for j in range(NP):
            sg.bm.faces.new((linhas[i][j], linhas[i][j + 1], linhas[i + 1][j + 1], linhas[i + 1][j]))
    bmesh.ops.remove_doubles(sg.bm, verts=sg.bm.verts[:], dist=1e-4)
    bmesh.ops.recalc_face_normals(sg.bm, faces=sg.bm.faces[:])
    teca = lin("#8a5a32"); escura = lin("#5a3820"); cal = lin("#ddd2b6")
    def cor(co, rgb):
        if co.z < -.02: return mix(cal, lin("#c4b898"), .5 + .5 * math.sin(co.x * 2.3))
        if co.z < .06: return lin("#3e2a1a")
        borda = s0 + .8 * (abs(co.x) / 5) ** 3
        if co.z > borda - .07: return escura
        return mix(teca, lin("#a26b3c"), .5 + .5 * math.sin(co.z * 22))
    sg._pinta(sg.bm.verts[:], teca, cor)
    return linhas

def faz_barco():
    nova_cena()
    raiz = vazio("Barco")
    sg = Seg("Barco_casco")
    casco(sg)
    sg.bm.verts.ensure_lookup_table()
    me_ob = sg.objeto()
    mod = me_ob.modifiers.new("esp", "SOLIDIFY"); mod.thickness = .07; mod.offset = -1
    liga(me_ob, raiz, (0, 0, 0))

    dk = Seg("Barco_conves")
    zd = .5
    tab = lin("#a8794a")
    pts = []
    for i in range(29):
        t = -1 + 2 * i / 28
        b = 2.8 / 2 * max(0.0, 1 - abs(t) ** 2.4) ** .55 * .93
        pts.append((t * 5.0 * .97, b))
    vs_top = [dk.bm.verts.new((x, y, zd)) for x, y in pts] + [dk.bm.verts.new((x, -y, zd)) for x, y in reversed(pts)]
    f = dk.bm.faces.new(vs_top)
    bmesh.ops.triangulate(dk.bm, faces=[f])
    dk._pinta(vs_top, tab, lambda co, rgb: mix(rgb, lin("#7d5531"), .5) if (co.y * 6) % 1 < .1 else rgb, liso=False)
    # bancos, mastro, verga com vela enrolada, estais
    madeira = lin("#6b4a2b")
    for x in (-2.6, -.8, 2.4):
        dk.caixa((x, 0, zd + .3), (.3, 2.3, .08), madeira)
    mast = Matrix.Rotation(math.radians(-8), 3, "Y")
    dk.cilindro((1.1 + .45, 0, zd + 3.1), .1, .07, 6.2, madeira, seg=10, rot=mast)
    verga = Matrix.Rotation(math.radians(70), 3, "Y") @ Matrix.Rotation(math.radians(0), 3, "X")
    vc = Vector((1.9, -.15, zd + 5.4))
    dk.cilindro(vc, .06, .04, 8.5, madeira, seg=8, rot=verga)
    dk.cilindro(vc + Vector((0, -.1, -.12)), .17, .1, 7.4, lin("#e7dcc2"), seg=12, rot=verga,
                fn=lambda co, rgb: mix(rgb, lin("#c9b994"), .5) if (co.x * 2.2) % 1 < .2 else rgb)
    topo = Vector((1.95, 0, zd + 6.1))
    for alvo in (Vector((5.6, 0, 1.25)), Vector((-4.6, .9, 1.3)), Vector((-4.6, -.9, 1.3))):
        dk.capsula(topo, alvo, .012, lin("#c8a878"), u=5, v=2)
    # popa alta com corrimao
    dk.caixa((-4.0, 0, 1.05), (1.4, 1.5, .08), tab)
    for y in (-.7, .7):
        for x in (-4.6, -4.0, -3.4):
            dk.cilindro((x, y, 1.25), .025, .025, .4, madeira, seg=6)
        dk.capsula((-4.7, y, 1.45), (-3.3, y, 1.45), .03, madeira, u=6, v=4)
    # roldana/viga por onde a corda do mergulhador desce (lado da camera = -Y)
    viga_y = -1.55
    dk.caixa((.3, -1.15, .72), (.16, .9, .12), madeira)
    dk.cilindro((.3, viga_y, .72), .09, .09, .14, lin("#4a3120"), seg=12, rot=Matrix.Rotation(math.radians(90), 3, "Y"))
    # rolo de corda, cesto, jarro de agua, tigela de tamaras
    for k in range(5):
        dk.toro((-.5 + .0, -.75, zd + .04 + k * .045), .28 - k * .015, .035, lin("#b8955e"), seg=20, lados=6)
    cesto = lin("#b0844a")
    dk.cilindro((-1.5, -.6, zd + .18), .26, .3, .34, cesto, seg=16, tampa=False,
                fn=lambda co, rgb: mix(rgb, lin("#7d5a2e"), .6) if (co.z * 14) % 1 < .3 else rgb)
    dk.cilindro((-1.5, -.6, zd + .015), .26, .26, .03, cesto, seg=16)
    for i in range(6):
        a = i * 1.1; dk.esfera((-1.5 + .14 * math.cos(a), -.6 + .14 * math.sin(a), zd + .3), .07, lin("#8c8278"), escala=(1, .8, .35), u=8, v=5)
    dk.esfera((-2.2, .6, zd + .3), .26, lin("#b86a3c"), escala=(1, 1, 1.2), u=14, v=10)
    dk.cilindro((-2.2, .6, zd + .62), .08, .1, .14, lin("#a85e34"), seg=12)
    dk.cilindro((-.9, .7, zd + .06), .22, .14, .12, lin("#8a5a32"), seg=14)
    for i in range(9):
        a = i * .7; dk.esfera((-.9 + .1 * math.cos(a), .7 + .1 * math.sin(a), zd + .14), .045, lin("#4a2016"), escala=(1, .7, .7), u=8, v=5)
    odk = dk.objeto(); liga(odk, raiz, (0, 0, 0))

    vazio("ancora_corda", (.3, viga_y - .02, .72), raiz)
    for nome, pos in (("pos_khamis", (.55, -.95, zd)), ("pos_bento", (-.55, -1.0, zd)), ("pos_zeca", (-1.25, -1.05, zd)), ("pos_dom", (1.35, -.9, zd)), ("pos_mergulhador", (.8, -1.0, zd))):
        vazio(nome, pos, raiz)
    exporta("barco.glb")

# ================================================================= FUNDO DO MAR
def faz_fundo():
    nova_cena()
    random.seed(11)
    for k in range(5):
        sg = Seg(f"pedra{k}")
        r = 1.0
        vs = sg.esfera((0, 0, 0), r, lin("#6e6252"), u=14, v=10)
        fase = [random.uniform(0, 6) for _ in range(6)]
        for v in vs:
            p = v.co.normalized()
            n = (math.sin(p.x * 3.1 + fase[0]) * math.sin(p.y * 2.7 + fase[1]) * .18 + math.sin(p.z * 5 + p.x * 4 + fase[2]) * .08 + random.uniform(-.04, .04))
            v.co = p * (1 + n)
            v.co.z *= .62
        alga = lin("#4d6a3a"); base = mix(lin("#7a6a58"), lin("#5b6668"), k / 4)
        sg._pinta(vs, base, lambda co, rgb: mix(rgb, alga, min(1, max(0, co.z * 2.2))) if co.z > 0 else mix(rgb, (0, 0, 0), .15))
        for f in sg.bm.faces: f.smooth = False
        sg.objeto().location.x = k * 2.5
    for k in range(3):
        sg = Seg(f"ostra{k}")
        c1 = mix(lin("#7d7480"), lin("#8a7a6a"), k / 2)
        sg.esfera((0, 0, .03), .12, c1, escala=(1, 1.2, .3), u=14, v=8, fn=lambda co, rgb: mix(rgb, (0, 0, 0), .25) if (math.hypot(co.x, co.y) * 40) % 1 < .3 else rgb)
        sg.esfera((0, .01, .07), .11, mix(c1, (1, 1, 1), .15), escala=(1, 1.15, .25), u=14, v=8, fn=lambda co, rgb: mix(rgb, (0, 0, 0), .2) if (math.hypot(co.x, co.y) * 40) % 1 < .3 else rgb)
        sg.objeto().location = (k * .6, 3, 0)
    for k in range(3):
        sg = Seg(f"alga{k}")
        verde = mix(lin("#3f7a3a"), lin("#7a8a2a"), k / 2)
        for j in range(5):
            a = j * 1.3 + k; x, y = math.cos(a) * .12, math.sin(a) * .12; h = random.uniform(.6, 1.2)
            pts = [Vector((x + math.sin(i * .9 + j) * .06, y, h * i / 6)) for i in range(7)]
            for i in range(6):
                sg.capsula(pts[i], pts[i + 1], .03 * (1 - i / 8), verde, u=6, v=2)
        sg.objeto().location = (k * 1.2, 5, 0)
    for k in range(2):
        sg = Seg(f"coral{k}")
        cc = lin("#e07a5a") if k == 0 else lin("#d8a0b8")
        def galho(p, d, n, r):
            if n == 0: return
            q = p + d * random.uniform(.15, .25)
            sg.capsula(p, q, r, cc, u=6, v=3)
            for _ in range(2):
                nd = (d + Vector((random.uniform(-.7, .7), random.uniform(-.7, .7), random.uniform(0, .4)))).normalized()
                galho(q, nd, n - 1, r * .75)
        galho(Vector((0, 0, 0)), Vector((0, 0, 1)), 4, .05)
        sg.objeto().location = (k * 1.2, 7, 0)
    exporta("fundo.glb")

faz_personagens()
faz_barco()
faz_fundo()
print("PRONTO")
