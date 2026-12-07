# =====================================================================
# Comercial 3D - Stronger With You Parfum (9:16, 10s, 30 fps)
# NR7 Studio Academy - curso Motion com Claude
# Monta a cena no Blender: frasco de vidro grosso com liquido,
# gargalo metalico, tampa, rotulo, ingredientes da campanha
# (madeira, castanha, especiaria, cerejas e tangerina) sempre
# virados para a camera, luz copiada da foto oficial, fundo em
# degrade vermelho e as 5 cameras do storyboard.
# =====================================================================
import bpy, bmesh, math, os, random
from mathutils import Vector, Quaternion

BASE = r"C:\Users\Naamã Rodrigues\Documents\perfume 3D"
DL = r"C:\Users\Naamã Rodrigues\Downloads"
BARK = "coast_redwood_bark_piece_sequoia_sempervirens.glb"
BARK_FRONT = (90, 0, 0)
OUT = os.path.join(BASE, "storyboard")
RENDER_STORYBOARD = True
RENDER_ONLY = None        # None = renderiza as 5 cenas
MODE = globals().get('MODE_OVERRIDE', 'STORYBOARD')            # 'SWEEP' testa rotacoes do HDRI | 'STORYBOARD' renderiza as 5 cenas
HDRI = os.path.join(BASE, "GSG_ProStudiosMetal_Vol2_43_Env.exr")
HDRI_STR = 1.2            # intensidade do HDRI (controla toda a luz da cena)
HDRI_ROT = 135              # rotacao do HDRI em graus (eixo Z): posicao dos reflexos nas bordas
FSTOP = 1.2             # DOF da camera em f-stop real (quanto menor, mais desfoque)
DOF_ESCALA = 0.1        # Cycles ignora a escala da cena no DOF: 1 unidade = 10 cm -> f-stop x 0.1 vira f/1.2 real
KEY_W = 480             # potencia da luz principal (W)
RIM_W = 260             # potencia de cada filete de luz que desenha a borda do frasco
os.makedirs(OUT, exist_ok=True)
random.seed(11)
sc = bpy.context.scene


def asset(nome):
    p = os.path.join(BASE, "assets", nome)
    return p if os.path.exists(p) else os.path.join(DL, nome)


# ---------------------------------------------------------------- limpar
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras,
             bpy.data.curves, bpy.data.worlds, bpy.data.node_groups, bpy.data.textures,
             bpy.data.images):
    for d in list(coll):
        if d.users == 0:
            coll.remove(d)

# ---------------------------------------------------------------- render
sc.unit_settings.scale_length = 0.1   # frasco em tamanho real (10 cm)
sc.render.engine = 'CYCLES'
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for dt in ('OPTIX', 'CUDA', 'HIP'):
        try:
            prefs.compute_device_type = dt
            break
        except TypeError:
            pass
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type != 'CPU'
    sc.cycles.device = 'GPU'
except Exception as e:
    print('GPU:', e)
sc.cycles.samples = 160
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 32
sc.cycles.transmission_bounces = 32
sc.cycles.transparent_max_bounces = 16
sc.cycles.glossy_bounces = 8
sc.cycles.diffuse_bounces = 4
sc.cycles.caustics_reflective = False
sc.cycles.blur_glossy = 0.5
sc.render.resolution_x = 1080
sc.render.resolution_y = 1920
sc.render.resolution_percentage = 50
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, 300
for vt in ('Khronos PBR Neutral', 'Filmic'):
    try:
        sc.view_settings.view_transform = vt
        break
    except TypeError:
        pass
sc.view_settings.look = 'None'


def link(o):
    sc.collection.objects.link(o)
    return o


def active():
    return bpy.context.view_layer.objects.active


def only_select(o):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def mat(name, vals, volume=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    for k, v in vals.items():
        b.inputs[k].default_value = v
    if volume:
        nt = m.node_tree
        va = nt.nodes.new('ShaderNodeVolumeAbsorption')
        va.inputs['Color'].default_value = volume[0]
        va.inputs['Density'].default_value = volume[1]
        nt.links.new(va.outputs[0], nt.nodes['Material Output'].inputs['Volume'])
    return m


# ---------------------------------------------------------------- materiais
M_VIDRO = mat('Vidro', {'Base Color': (1, 1, 1, 1), 'Roughness': 0.0,
                        'IOR': 1.5, 'Transmission Weight': 1.0})
M_LIQ = mat('Liquido', {'Base Color': (1, 1, 1, 1), 'Roughness': 0.0,
                        'IOR': 1.36, 'Transmission Weight': 1.0},
            volume=((0.97, 0.82, 0.82, 1), 1.2))   # liquido transparente
M_METAL = mat('Metal_Gargalo', {'Base Color': (0.22, 0.22, 0.24, 1),
                                'Metallic': 1.0, 'Roughness': 0.12})
M_TAMPA = mat('Tampa_Cromo_Preto', {'Base Color': (0.25, 0.25, 0.27, 1),
                                    'Metallic': 1.0, 'Roughness': 0.05})
M_BRANCO = mat('Rotulo_Branco', {'Base Color': (1, 1, 1, 1), 'Roughness': 0.3,
                                 'Emission Color': (1, 1, 1, 1), 'Emission Strength': 0.35})
M_VERM = mat('Rotulo_Vermelho', {'Base Color': (0.9, 0.02, 0.02, 1), 'Roughness': 0.3})
M_CASCA_CEREJA = mat('Cereja_Casca', {'Base Color': (0.10, 0.003, 0.012, 1), 'Roughness': 0.12,
                                      'Coat Weight': 1.0, 'Coat Roughness': 0.03})
M_POLPA_CEREJA = mat('Cereja_Polpa', {'Base Color': (0.06, 0.002, 0.006, 1), 'Roughness': 0.45,
                                      'Subsurface Weight': 0.4, 'Coat Weight': 0.1})
M_CAROCO = mat('Cereja_Caroco', {'Base Color': (0.22, 0.1, 0.05, 1), 'Roughness': 0.35})
M_CASTANHA = mat('Castanha_Glaceada', {'Base Color': (0.045, 0.012, 0.006, 1), 'Roughness': 0.22,
                                       'Coat Weight': 1.0, 'Coat Roughness': 0.04})
def add_bump(m, scale, strength):
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])


add_bump(M_POLPA_CEREJA, 30, 0.6); add_bump(M_CASTANHA, 8, 0.2)
M_PO = mat('Po_Especiaria', {'Base Color': (0.22, 0.07, 0.03, 1), 'Roughness': 0.95})

# ---------------------------------------------------------------- frasco
W, D, HB = 1.0, 0.55, 1.08      # largura, profundidade, altura do corpo
T = 0.07                        # vidro grosso, como o frasco real
parts = []

bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, HB / 2))
body = active(); body.name = 'Frasco_Vidro'
body.scale = (W, D, HB)
bpy.ops.object.transform_apply(scale=True)
bv = body.modifiers.new('Bevel', 'BEVEL'); bv.width = 0.18; bv.segments = 14
bv.harden_normals = True
so = body.modifiers.new('Solidify', 'SOLIDIFY'); so.thickness = T; so.offset = -1
so.use_even_offset = True
bpy.ops.object.shade_smooth()
body.data.materials.append(M_VIDRO)
parts.append(body)

LH = HB - 2 * T - 0.05
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, T + 0.003 + LH / 2))
liq = active(); liq.name = 'Liquido'
liq.scale = (W - 2 * T - 0.006, D - 2 * T - 0.006, LH)
bpy.ops.object.transform_apply(scale=True)
bl = liq.modifiers.new('Bevel', 'BEVEL'); bl.width = 0.11; bl.segments = 14
bl.harden_normals = True
bpy.ops.object.shade_smooth()
liq.data.materials.append(M_LIQ)
parts.append(liq)

bpy.ops.mesh.primitive_cylinder_add(radius=0.145, depth=0.24, vertices=64,
                                    location=(0, 0, HB + 0.11))
core = active(); core.name = 'Gargalo_Base'
core.data.materials.append(M_METAL); bpy.ops.object.shade_smooth()
parts.append(core)
for i in range(4):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.034,
                                     major_segments=72, minor_segments=18,
                                     location=(0, 0, HB + 0.035 + i * 0.045))
    r = active(); r.name = f'Gargalo_Anel_{i+1}'
    r.rotation_euler = (math.radians(7 * (-1) ** i), math.radians(5 * (-1) ** (i + 1)), 0)
    r.data.materials.append(M_METAL); bpy.ops.object.shade_smooth()
    parts.append(r)

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.18, segments=96, ring_count=48,
                                     location=(0, 0, HB + 0.34))
cap = active(); cap.name = 'Tampa'
cap.scale = (1, 1, 0.88)
cap.data.materials.append(M_TAMPA); bpy.ops.object.shade_smooth()
parts.append(cap)


def font(p):
    try:
        return bpy.data.fonts.load(p, check_existing=True)
    except Exception:
        return None


F_LIGHT = font(r"C:\Windows\Fonts\segoeuil.ttf")
F_REG = font(r"C:\Windows\Fonts\segoeui.ttf")
F_SERIF = font(r"C:\Windows\Fonts\times.ttf")
YF = -D / 2 - 0.0015


def texto(s, f, z, w, m, name, spacing=1.0):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = s
    if f:
        cu.font = f
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.size = 0.1; cu.extrude = 0.004; cu.space_character = spacing
    o = link(bpy.data.objects.new(name, cu))
    o.location = (0, YF, z); o.rotation_euler = (math.radians(90), 0, 0)
    bpy.context.view_layer.update()
    k = w / max(o.dimensions.x, 1e-4)
    o.scale = (k, k, 0.15)
    o.data.materials.append(m)
    parts.append(o)
    return o


TEX = os.path.join(BASE, 'rotulo e texturas')


def card_mat(name, path, rough=0.35, emit=0.35):
    """Material com a foto (PNG com transparencia): cor + alpha da propria imagem."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(path, check_existing=True)
    tx.extension = 'CLIP'
    nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(tx.outputs['Alpha'], b.inputs['Alpha'])
    nt.links.new(tx.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = emit
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = 0.08   # a foto ja tem o proprio brilho
    return m, tx.image


# rotulo original (PNG enviado) aplicado na frente do vidro
M_ROT, IMG_ROT = card_mat('Rotulo_Original', os.path.join(TEX, 'rotulo.png'), 0.3, 0.3)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, YF - 0.0015, 0.49), rotation=(math.radians(90), 0, 0))
rot_lbl = active(); rot_lbl.name = 'Rotulo_Original'
RH = 0.80
rot_lbl.scale = (RH * IMG_ROT.size[0] / IMG_ROT.size[1], RH, 1)
rot_lbl.data.materials.append(M_ROT)
parts.append(rot_lbl)

PIVOT_Z = 0.6
perf = link(bpy.data.objects.new('Perfume', None))
perf.empty_display_type = 'PLAIN_AXES'; perf.location = (0, 0, PIVOT_Z)
bpy.context.view_layer.update()
for p in parts:
    p.parent = perf
    p.matrix_parent_inverse = perf.matrix_world.inverted()


# ---------------------------------------------------------------- ingredientes
def finish_template(o, size, name):
    """Aplica transformacoes, centraliza, escala para 'size' e esconde (modelo base)."""
    o.name = name
    only_select(o)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
    o.location = (0, 0, 0)
    k = size / max(o.dimensions)
    o.scale = (k, k, k)
    bpy.ops.object.transform_apply(scale=True)
    o.hide_render = True; o.hide_viewport = True
    print(name, 'dims', tuple(round(x, 3) for x in o.dimensions))
    return o


def keep_main_cluster(o, by_volume=False):
    """Fica so com a peca principal (ex.: uma fatia entre varias no prato)."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    comp = [-1] * len(bm.verts); comps = []
    for v in bm.verts:
        if comp[v.index] >= 0:
            continue
        stack = [v]; comp[v.index] = len(comps); ids = []
        while stack:
            x = stack.pop(); ids.append(x.index)
            for e in x.link_edges:
                y = e.other_vert(x)
                if comp[y.index] < 0:
                    comp[y.index] = len(comps); stack.append(y)
        comps.append(ids)

    def bbox(ids):
        cs = [bm.verts[i].co for i in ids]
        return (Vector((min(c.x for c in cs), min(c.y for c in cs), min(c.z for c in cs))),
                Vector((max(c.x for c in cs), max(c.y for c in cs), max(c.z for c in cs))))
    def vol(ids):
        mn, mx = bbox(ids); d = mx - mn
        return d.x * d.y * d.z
    bigi = max(range(len(comps)), key=lambda i: vol(comps[i]) if by_volume else len(comps[i]))
    mn0, mx0 = bbox(comps[bigi])
    keep = set(comps[bigi])
    if by_volume:   # inclui o cabo que sai de cima da bola
        sz = mx0 - mn0
        for ids in comps:
            mn, mx = bbox(ids)
            if (mn.z >= mn0.z + sz.z * 0.5 and mn.x <= mx0.x and mx.x >= mn0.x
                    and mn.y <= mx0.y and mx.y >= mn0.y and mn.z <= mx0.z + sz.z * 0.1):
                keep.update(ids)
    else:
        for ids in comps:
            mn, mx = bbox(ids); c = (mn + mx) / 2
            if all(mn0[k] <= c[k] <= mx0[k] for k in range(3)):
                keep.update(ids)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context='VERTS')
    bm.to_mesh(o.data); bm.free()


def import_glb(path, name, size, name_filter=None, pick='all', main_cluster=False, by_volume=False):
    before = set(bpy.data.objects.keys())
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=path)
    new_names = list(set(bpy.data.objects.keys()) - before)
    new = [bpy.data.objects[n] for n in new_names]
    meshes = [o for o in new if o.type == 'MESH' and (name_filter is None or name_filter(o.name))]
    for o in meshes:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    bpy.context.view_layer.update()
    big = max(max(o.dimensions) for o in meshes)
    meshes = [o for o in meshes if max(o.dimensions) > 0.05 * big]
    if pick == 'most_verts':
        meshes = [max(meshes, key=lambda o: len(o.data.vertices))]
    keep = {o.name for o in meshes}
    for n in new_names:
        if n not in keep and n in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
    meshes = [bpy.data.objects[n] for n in keep]
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    o = active()
    only_select(o)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if main_cluster:
        keep_main_cluster(o, by_volume)
    bpy.ops.object.shade_smooth()
    return finish_template(o, size, name)


def juicy(o, tint=(1, 0.26, 0.0, 1)):
    """Deixa a fruta mais saturada e brilhante (suculenta)."""
    for m in o.data.materials:
        if not m or not m.use_nodes:
            continue
        nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
        if not b:
            continue
        b.inputs['Roughness'].default_value = 0.28
        b.inputs['Coat Weight'].default_value = 0.35
        b.inputs['Subsurface Weight'].default_value = 0.0
        if b.inputs['Base Color'].links:
            src = b.inputs['Base Color'].links[0].from_socket
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
            mx.inputs['Factor'].default_value = 0.8
            mx.inputs['B'].default_value = tint
            nt.links.new(src, mx.inputs['A']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])


def boost(o, sat=1.5, val=1.0):
    """Ajusta saturacao/brilho da textura original do modelo baixado."""
    for m in o.data.materials:
        if not m or not m.use_nodes:
            continue
        nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
        if not b or not b.inputs['Base Color'].links:
            continue
        src = b.inputs['Base Color'].links[0].from_socket
        hs = nt.nodes.new('ShaderNodeHueSaturation')
        hs.inputs['Saturation'].default_value = sat; hs.inputs['Value'].default_value = val
        nt.links.new(src, hs.inputs['Color']); nt.links.new(hs.outputs['Color'], b.inputs['Base Color'])


T_CEREJAS = import_glb(asset('cherries.glb'), 'Base_Cerejas', 0.6, main_cluster=True, by_volume=True)
T_TANGERINA = import_glb(asset('grapes_and_orange_slice_fbx.glb'), 'Base_Tangerina', 0.62,
                         name_filter=lambda n: 'Orange_Slices' in n, main_cluster=True)
def make_bark():
    """Pedaco de madeira (amberwood) modelado: fibras no sentido do comprimento."""
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = active(); o.scale = (1.0, 0.26, 0.11)
    bpy.ops.object.transform_apply(scale=True)
    sub = o.modifiers.new('Sub', 'SUBSURF'); sub.subdivision_type = 'SIMPLE'; sub.levels = 5
    bpy.ops.object.modifier_apply(modifier='Sub')
    tex = bpy.data.textures.new('Madeira_Forma', 'CLOUDS'); tex.noise_scale = 0.18
    d = o.modifiers.new('Forma', 'DISPLACE'); d.texture = tex; d.strength = 0.06
    bpy.ops.object.modifier_apply(modifier='Forma')
    from mathutils import noise
    for v in o.data.vertices:
        c = v.co
        f = noise.noise(Vector((c.x * 1.5, c.y * 30, c.z * 30))) * 0.025
        taper = 1 - 0.55 * abs(c.x) * 2
        v.co = Vector((c.x, c.y * taper, c.z * taper)) + v.normal * f
    o.data.update()
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new('Madeira_Amberwood'); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.65
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0, 45.0, 45.0)
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0
    nz.inputs['Detail'].default_value = 15.0
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (0.012, 0.004, 0.002, 1)
    cr.color_ramp.elements[1].color = (0.09, 0.035, 0.016, 1)
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.6
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    o.data.materials.append(m)
    return finish_template(o, 1.0, 'Base_Madeira')


T_MADEIRA = make_bark()


def face_thin_axis_to_camera(o):
    """Gira a malha para o eixo mais fino olhar para a camera (-Y): mostra o perfil do gomo."""
    import numpy as np
    from mathutils import Matrix
    co = np.array([v.co[:] for v in o.data.vertices]); co -= co.mean(0)
    w_, V = np.linalg.eigh(np.cov(co.T))           # autovalores em ordem crescente
    thin, mid, big = V[:, 0], V[:, 1], V[:, 2]
    R = Matrix((tuple(big), tuple(-thin), tuple(mid)))   # big->X, thin->-Y, mid->Z
    if R.determinant() < 0:
        R = Matrix((tuple(big), tuple(-thin), tuple(-mid)))
    o.data.transform(R.to_4x4()); o.data.update()


face_thin_axis_to_camera(T_TANGERINA)
boost(T_TANGERINA, 1.8, 1.1); juicy(T_TANGERINA); boost(T_CEREJAS, 1.0, 0.4)


def make_half_cherry():
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, segments=64, ring_count=32)
    o = active(); o.scale = (1, 0.95, 0.92)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(M_CASCA_CEREJA); o.data.materials.append(M_POLPA_CEREJA)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                           plane_co=(0, 0, 0), plane_no=(0, 1, 0), clear_inner=True)
    res = bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=0)
    for f in res['faces']:
        f.material_index = 1
    bm.to_mesh(o.data); bm.free()
    bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, segments=32, ring_count=16, location=(0, 0.02, 0.03))
    pit = active(); pit.scale = (0.85, 0.5, 1.0)
    pit.data.materials.append(M_CAROCO); bpy.ops.object.shade_smooth()
    bpy.ops.object.select_all(action='DESELECT')
    pit.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.join()
    return finish_template(o, 0.27, 'Base_Cereja_Metade')


def make_chestnut():
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=0.5)
    o = active(); o.scale = (1, 0.85, 0.9)
    bpy.ops.object.transform_apply(scale=True)
    tex = bpy.data.textures.new('Castanha_Ruido', 'CLOUDS'); tex.noise_scale = 0.35
    d = o.modifiers.new('Relevo', 'DISPLACE'); d.texture = tex; d.strength = 0.15
    bpy.ops.object.modifier_apply(modifier='Relevo')
    bpy.ops.object.shade_smooth()
    o.data.materials.append(M_CASTANHA)
    return finish_template(o, 0.27, 'Base_Castanha')


def make_powder(name, n=9000, seed=3):
    rnd = random.Random(seed)
    verts = [Vector((rnd.gauss(0, 0.33), rnd.gauss(0, 0.2), rnd.gauss(0, 0.28))) for _ in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], [])
    o = link(bpy.data.objects.new(name, me))
    ng = bpy.data.node_groups.new(name + '_GN', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    gi = ng.nodes.new('NodeGroupInput'); go = ng.nodes.new('NodeGroupOutput')
    ico = ng.nodes.new('GeometryNodeMeshIcoSphere')
    ico.inputs['Radius'].default_value = 0.009; ico.inputs['Subdivisions'].default_value = 1
    iop = ng.nodes.new('GeometryNodeInstanceOnPoints')
    sm = ng.nodes.new('GeometryNodeSetMaterial'); sm.inputs['Material'].default_value = M_PO
    ng.links.new(gi.outputs[0], iop.inputs['Points'])
    ng.links.new(ico.outputs['Mesh'], iop.inputs['Instance'])
    ng.links.new(iop.outputs['Instances'], sm.inputs['Geometry'])
    ng.links.new(sm.outputs['Geometry'], go.inputs[0])
    o.modifiers.new('Graos', 'NODES').node_group = ng
    return o


T_CEREJA_METADE = make_half_cherry()
T_CASTANHA = make_chestnut()

def make_card(name, png, rough=0.35, bend=14, mirror=False):
    """Ingrediente fotografado (recorte PNG) como cartao levemente curvado."""
    m, img = card_mat(name + '_Mat', os.path.join(TEX, png), rough)
    bpy.ops.mesh.primitive_plane_add(size=1)
    o = active(); o.name = name
    asp = img.size[0] / img.size[1]
    o.scale = (asp, 1, 1)
    bpy.ops.object.transform_apply(scale=True)
    if mirror:   # espelha so a imagem (UV), mantendo a face virada para a camera
        for loop_uv in o.data.uv_layers.active.data:
            loop_uv.uv.x = 1.0 - loop_uv.uv.x
    sub = o.modifiers.new('Sub', 'SUBSURF'); sub.subdivision_type = 'SIMPLE'
    sub.levels = 4; sub.render_levels = 4
    bd = o.modifiers.new('Curva', 'SIMPLE_DEFORM'); bd.deform_method = 'BEND'
    bd.deform_axis = 'Y'; bd.angle = math.radians(bend)
    o.data.materials.append(m)
    return o


# ---------------------------------------------------------------- composicao (igual a foto)
# P = posicao final (explosao completa), roll = inclinacao na tela,
# front = correcao para a "cara" do ingrediente olhar para a camera.
C = Vector((0, 0, 0.72))
# Diagramacao copiada da referencia (Acqua di Gio): posicoes medidas na tela da referencia
# e convertidas para o mundo 3D no frame heroi (cena 5). Tamanhos variados de proposito.
HERO_T = 9.0
SPEC_HERO = [
    # nome,         png,            alvo no frame heroi (x, y, z), altura, roll, rugos., espelhar, inclinacao 3D
    ('Laranja_1',  'laranja.png',   (-0.60, 0.60, 1.78), 0.95, -18, 0.30, False, (10, 0, 0)),   # fatia grande, alto esquerda (lugar do limao)
    ('Laranja_2',  'laranja.png',   (-1.10, 0.75, 0.92), 0.60, 40, 0.30, True, (-8, 0, 0)),     # fatia menor, meio esquerda
    ('Madeira',    'madeira.png',   (0.86, 0.55, 0.20), 1.25, -20, 0.60, False, (6, 0, 0)),     # baixo direita (lugar da pedra)
    ('Cereja_1',   'cereja_b.png',  (-0.62, 0.55, -0.48), 0.52, 12, 0.15, False, (0, 0, 0)),   # grande, baixo esquerda
    ('Cereja_2',   'cereja_a.png',  (0.26, 0.65, -0.72), 0.28, -20, 0.15, True, (0, 0, 0)),    # pequena, baixo centro
    ('Cereja_3',   'cereja_a.png',  (0.78, 0.60, 1.78), 0.40, 25, 0.15, False, (0, 0, 0)),     # media, alto direita
]
_kf = 1 + (HERO_T - 0.5) * 0.035     # quanto a explosao ja abriu no frame heroi
_sf = 1 + (HERO_T - 0.5) * 0.02      # quanto os elementos ja cresceram
SPEC = []
for (n, png, T_, h_, r_, ro_, mi_, rot_) in SPEC_HERO:
    Cc = (0.0, 0.0, 0.72)
    P_ = (Cc[0] + (T_[0] - Cc[0]) / _kf, T_[1], Cc[2] + (T_[2] - Cc[2]) / _kf)
    SPEC.append((n, png, P_, h_ / _sf, r_, ro_, mi_, rot_))
ELS = []
for i, (nome, png, P, size, roll, rough, mirror, rot3d) in enumerate(SPEC):
    h = link(bpy.data.objects.new(f'Elemento_{nome}', None))
    h.rotation_mode = 'XYZ'
    o = make_card(nome, png, rough, mirror=mirror)
    o.parent = h
    o.location = (0, 0, 0)
    o.rotation_mode = 'XYZ'
    o.rotation_euler = (math.radians(90), math.radians(roll), 0)   # cartao de frente, girado na tela
    ELS.append({'h': h, 'P': Vector(P), 'size': size, 'roll': math.radians(roll),
                'rot': Vector([math.radians(a) for a in rot3d]),
                'dir': -1 if i % 2 else 1})

# poeira de especiaria voando para a lente (cena 4)
FLY = make_powder('Especiaria_Voo', n=900, seed=9)


def eo(x):
    return 1.0 if x >= 1 else 1 - 2 ** (-10 * x)


def clamp01(x):
    return max(0.0, min(1.0, x))


TILT = math.radians(20)
TE, DUR = 0.5, 1.1   # explosao comeca no pouso do frasco


def set_state(t, cam):
    if t < DUR:
        p = eo(t / DUR); x = -2.8 * (1 - p); rz = 4 * math.pi * p
    else:
        x = 0.0; rz = 0.3 * (t - DUR)
    if 2 <= t < 4:
        rz = -0.2 + 0.06 * (t - 2)
    elif 4 <= t < 6:
        rz = -0.7 + 0.7 * (t - 4)
    elif 6 <= t < 8:
        rz = 0.3 - 0.2 * (t - 6)
    elif t >= 8:
        rz = 0.12 * math.sin((t - 8) * 1.2)
    s = 1 + 0.04 * t
    perf.location = (x + 0.03 * math.sin(0.9 * t), 0, PIVOT_Z + 0.04 * math.sin(0.7 * t + 1))
    perf.rotation_euler = (0, TILT, rz)   # inclinado como na referencia
    perf.scale = (s, s, s)
    e = 0.0 if t < TE else eo(clamp01((t - TE) / 0.7))
    dr = max(0.0, t - TE)
    for el in ELS:
        P = el['P']
        k = e * (1 + dr * 0.035)
        pos = Vector((C.x + (P.x - C.x) * k, P.y, C.z + (P.z - C.z) * k))
        el['h'].location = pos
        z = el['size'] * (0.2 + 0.8 * e) * (1 + dr * 0.02)
        el['h'].scale = (max(z, 0.001),) * 3
        # rotacao 3D propria de cada ingrediente + giro lento continuo
        el['h'].rotation_euler = el['rot'] + Vector((0.025, 0.04, 0.025)) * dr * el['dir']
    FLY.hide_render = True
    for el in ELS:
        for ch in el['h'].children_recursive:
            ch.hide_render = False


# ---------------------------------------------------------------- luzes (copiadas da foto oficial)
def aim(o, target):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def area(name, loc, target, sx, sy, energy, color):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.shape = 'RECTANGLE'; ld.size = sx; ld.size_y = sy
    ld.energy = energy; ld.color = color
    o = link(bpy.data.objects.new(name, ld))
    o.location = loc; aim(o, target)
    o.visible_camera = False
    return o


# luz copiada da foto oficial (engenharia reversa):
# softbox grande no alto a esquerda, levemente atras -> brilho na tampa em cima/esq,
# sombras e luz atravessando o vidro caindo para baixo/direita (caustica vermelha no chao),
# mancha de luz no centro do fundo e bordas escuras. HDRI fica so como preenchimento/reflexo.
KEY = area('Luz_Key_Softbox_TopoEsq', (-3.2, 1.6, 4.6), (0.3, 0.0, 0.2), 3.0, 3.0, KEY_W, (1, 0.93, 0.86))
KEY.data.spread = math.radians(32)
KICK = area('Luz_Recorte_Borda_Dir', (2.6, 1.8, 1.2), (0, 0, 0.6), 0.35, 3.0, KEY_W * 0.12, (1, 0.95, 0.9))
# filetes de luz atras do frasco: desenham reflexo nas bordas do vidro (so o frasco recebe)
RIM_COLL = bpy.data.collections.new('Frasco_Recebe_Filete')
for ob_ in [perf] + list(perf.children_recursive):
    if ob_.type == 'MESH':
        RIM_COLL.objects.link(ob_)
RIMS = [area('Luz_Filete_Borda_Esq', (-1.7, 1.3, 0.9), (0, 0, 0.6), 0.10, 3.2, RIM_W, (1, 0.96, 0.92)),
        area('Luz_Filete_Borda_Dir', (1.7, 1.3, 0.7), (0, 0, 0.6), 0.10, 3.2, RIM_W, (1, 0.96, 0.92))]
for r_ in RIMS:
    try:
        r_.light_linking.receiver_collection = RIM_COLL
    except Exception as e:
        print('light linking:', e)
try:
    KEY.data.cycles.is_caustics_light = True
except Exception as e:
    print('caustica luz:', e)

# ---------------------------------------------------------------- fundo: degrade vermelho (cores da foto)
w = bpy.data.worlds.new('Fundo_Degrade_Vermelho'); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
N_ = nt.nodes.new; L_ = nt.links.new
tc = N_('ShaderNodeTexCoord')
asp = N_('ShaderNodeVectorMath'); asp.operation = 'MULTIPLY'
asp.inputs[1].default_value = (1.0, 16 / 9, 1.0)
L_(tc.outputs['Window'], asp.inputs[0])
dist = N_('ShaderNodeVectorMath'); dist.operation = 'DISTANCE'
dist.inputs[1].default_value = (0.55, 0.62 * 16 / 9, 0)
L_(asp.outputs['Vector'], dist.inputs[0])
mr = N_('ShaderNodeMapRange'); mr.inputs['From Max'].default_value = 1.05
L_(dist.outputs['Value'], mr.inputs['Value'])
r1 = N_('ShaderNodeValToRGB'); el_ = r1.color_ramp.elements
el_[0].position = 0.0; el_[0].color = (0.254, 0.0075, 0.0052, 1)
el_[1].position = 1.0; el_[1].color = (0.0144, 0.0012, 0.0, 1)
mid = el_.new(0.45); mid.color = (0.102, 0.003, 0.0018, 1)
L_(mr.outputs['Result'], r1.inputs['Fac'])
bg_cam = N_('ShaderNodeBackground'); L_(r1.outputs['Color'], bg_cam.inputs['Color'])
tc2 = N_('ShaderNodeTexCoord')
mp_h = N_('ShaderNodeMapping'); mp_h.name = 'HDRI_Rotacao'
mp_h.inputs['Rotation'].default_value = (0, 0, math.radians(HDRI_ROT))
env = N_('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(HDRI, check_existing=True)
L_(tc2.outputs['Generated'], mp_h.inputs['Vector']); L_(mp_h.outputs['Vector'], env.inputs['Vector'])
bg_amb = N_('ShaderNodeBackground'); bg_amb.name = 'HDRI_Intensidade'
bg_amb.inputs['Strength'].default_value = HDRI_STR
gm = N_('ShaderNodeGamma'); gm.inputs['Gamma'].default_value = 2.2   # contraste do HDRI
L_(env.outputs['Color'], gm.inputs['Color']); L_(gm.outputs['Color'], bg_amb.inputs['Color'])
lp = N_('ShaderNodeLightPath')
mx = N_('ShaderNodeMath'); mx.operation = 'MAXIMUM'
L_(lp.outputs['Is Camera Ray'], mx.inputs[0]); mx.inputs[1].default_value = 0.0   # vidro e liquido enxergam o HDRI
ms = N_('ShaderNodeMixShader')
L_(mx.outputs['Value'], ms.inputs['Fac'])
L_(bg_amb.outputs[0], ms.inputs[1]); L_(bg_cam.outputs[0], ms.inputs[2])
out = N_('ShaderNodeOutputWorld'); L_(ms.outputs[0], out.inputs['Surface'])

# ---------------------------------------------------------------- fundo infinito (ciclorama)
def make_cyclorama():
    """Chao que curva e vira parede: fundo infinito de estudio, iluminado pelo HDRI."""
    FLOOR_Z, WALL_Y, R = -0.75, 4.5, 3.0
    prof = []
    for k in range(9):                       # chao
        prof.append((-10 + k * (WALL_Y - R + 10) / 8, FLOOR_Z))
    for k in range(1, 17):                   # curva
        a = math.pi / 2 * k / 16
        prof.append((WALL_Y - R + R * math.sin(a), FLOOR_Z + R - R * math.cos(a)))
    for k in range(1, 9):                    # parede
        prof.append((WALL_Y, FLOOR_Z + R + k * 2.0))
    bm = bmesh.new(); cols = []
    for x in (-14, 14):
        cols.append([bm.verts.new((x, y, z)) for (y, z) in prof])
    for k in range(len(prof) - 1):
        bm.faces.new((cols[0][k], cols[1][k], cols[1][k + 1], cols[0][k + 1]))
    me = bpy.data.meshes.new('Fundo_Infinito'); bm.to_mesh(me); bm.free()
    for pl in me.polygons:
        pl.use_smooth = True
    o = link(bpy.data.objects.new('Fundo_Infinito', me))
    m = mat('Fundo_Vermelho_Ciclorama', {'Base Color': (0.17, 0.004, 0.004, 1), 'Roughness': 0.38})
    o.data.materials.append(m)
    return o


CYC = make_cyclorama()
# caustica: o vidro projeta luz vermelha no fundo
for ob, attr in ((CYC, 'is_caustics_receiver'), (body, 'is_caustics_caster'), (liq, 'is_caustics_caster')):
    ok = False
    for tgt in (ob, getattr(ob, 'cycles', None)):
        if tgt is not None and hasattr(tgt, attr):
            setattr(tgt, attr, True); ok = True
    print('caustica', ob.name, attr, ok)

# ---------------------------------------------------------------- cameras das 5 cenas
YOU_PT = (0.0, -D / 2, 0.63)


def cam(name, loc, target, lens, fstop, focus=None, escala=DOF_ESCALA):
    cd = bpy.data.cameras.new(name); cd.lens = lens
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = (FSTOP if fstop is None else fstop) * escala
    o = link(bpy.data.objects.new(name, cd))
    o.location = loc; aim(o, target)
    o['alvo'] = tuple(target)
    cd.dof.focus_distance = (Vector(focus or target) - Vector(loc)).length
    return o


CAMS = [
    (cam('Cam_1_Entrada', (0, -6.5, 1.55), (0, 0, 0.62), 50, None), 1.2),
    # close no frasco inteiro (sem macro): camera proxima passando de lado para mostrar os detalhes
    (cam('Cam_2_Detalhe_Letra', (0.30, -2.55, 0.95), (0.05, 0, 0.68), 50, 1.2, escala=0.2), 3.0),
    (cam('Cam_3_Levita_Gira', (0, -8.0, 1.8), (0, 0, 0.6), 48, None), 5.0),
    (cam('Cam_4_Contra_Plongee', (0, -3.2, -0.45), (0, 0, 0.9), 28, None, (0, -0.3, 0.6)), 7.0),
    (cam('Cam_5_Heroi', (0, -6.0, 1.35), (0, 0, 0.72), 55, None), 9.0),
]

# ponto de foco: a letra Y do rotulo (presa ao frasco, acompanha o giro)
foco = link(bpy.data.objects.new('Foco_Letra_Y', None))
foco.location = (-0.22, YF - 0.003, 0.557)
bpy.context.view_layer.update()
foco.parent = perf; foco.matrix_parent_inverse = perf.matrix_world.inverted()
CAMS[1][0].data.dof.focus_object = foco
# foco das outras cenas: frente do frasco (segue posicao e escala, nao o giro)
ancora = link(bpy.data.objects.new('Ancora_Frasco', None))
for tipo in ('COPY_LOCATION', 'COPY_SCALE'):
    ct = ancora.constraints.new(tipo); ct.target = perf
foco_f = link(bpy.data.objects.new('Foco_Frente_Frasco', None))
foco_f.parent = ancora; foco_f.location = (0, -D / 2, -0.08)
for k_ in (0, 2, 3, 4):
    CAMS[k_][0].data.dof.focus_object = foco_f

c4 = CAMS[3][0].location
FLY.location = Vector((0, 0, 0.7)).lerp(c4, 0.45) + Vector((-0.35, 0, -0.25))
FLY.scale = (0.7, 0.7, 0.7)

sc.camera = CAMS[0][0]
set_state(1.2, CAMS[0][0])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, 'perfume_3d.blend'))
print('CENA MONTADA')

if MODE == 'SWEEP':
    os.makedirs(os.path.join(BASE, 'testes_hdri'), exist_ok=True)
    sc.render.resolution_percentage = 30; sc.cycles.samples = 48
    c, t = CAMS[4]
    set_state(t, c); sc.camera = c
    for rot in range(0, 360, 45):
        mp_h.inputs['Rotation'].default_value = (0, 0, math.radians(rot))
        sc.render.filepath = os.path.join(BASE, 'testes_hdri', f'rot_{rot:03d}.png')
        bpy.ops.render.render(write_still=True)
        print('teste ok', rot)
    print('SWEEP PRONTO')
elif RENDER_STORYBOARD and MODE == 'STORYBOARD':
    for i, (c, t) in enumerate(CAMS):
        if RENDER_ONLY and i not in RENDER_ONLY:
            continue
        set_state(t, c)
        sc.camera = c
        sc.render.filepath = os.path.join(OUT, f'cena_{i+1:02d}.png')
        bpy.ops.render.render(write_still=True)
        print('render ok', sc.render.filepath)
    set_state(1.2, CAMS[0][0]); sc.camera = CAMS[0][0]
    print('STORYBOARD PRONTO')
