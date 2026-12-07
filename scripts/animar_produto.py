# =====================================================================
# Animacao do comercial (10s, 30 fps, 5 cenas de 2s com corte seco)
# Todas as chaves em bezier com as curvas do Editor de Curvas do Naamã.
# Gera so a PREVIA em baixa qualidade. O render final fica para depois
# da aprovacao (RENDER_PREVIA = False desliga ate a previa).
# =====================================================================
import bpy, math, os
from mathutils import Vector

MODE_OVERRIDE = 'BUILD'
_p = r"C:\Users\Naamã Rodrigues\Documents\perfume 3D\scripts\cena_produto.py"
exec(compile(open(_p, encoding="utf-8").read(), _p, "exec"))

RENDER_PREVIA = True
TESTE = globals().get('TESTE_QUADROS')   # lista de quadros: renderiza so esses (checagem rapida)
PREV_DIR = os.path.join(BASE, "previa")
FPS, CENA = 30, 60                       # 60 quadros = 2s por cena

# presets do Editor de Curvas (cubic-bezier x1, y1, x2, y2)
CURVAS = {
    'pico':       (.825, 0, .15, 1),
    'pico_suave': (.695, 0, .29, 1),
    'arranque':   (1, 0, .75, 1),
    'freio':      (.35, 0, 0, 1),      # speed ramp: entra rapido e freia
    'geo':        (.37, 0, .33, .98),  # Geo All Day: deriva continua
    'easy':       (1 / 3, 0, 2 / 3, 1),
    'estalo':     (.16, 1, .3, 1),     # explosao: abre num estalo e assenta
}


def fr(t):
    return 1 + round(t * FPS)


def fcurves_of(obj):
    ad = obj.animation_data
    act = ad.action
    try:
        fcs = act.fcurves
        if fcs is not None and len(fcs):
            return fcs
    except AttributeError:
        pass
    from bpy_extras import anim_utils
    return anim_utils.action_get_channelbag_for_slot(act, ad.action_slot).fcurves


def anim(obj, path, idx, keys):
    """keys: lista de (quadro, valor, curva ate a proxima chave)."""
    for f, v, _ in keys:
        if idx is None:
            setattr(obj, path, v); obj.keyframe_insert(path, frame=f)
        else:
            getattr(obj, path)[idx] = v; obj.keyframe_insert(path, index=idx, frame=f)
    for fc in fcurves_of(obj):
        if fc.data_path != path or (idx is not None and fc.array_index != idx):
            continue
        pts = sorted(fc.keyframe_points, key=lambda k: k.co.x)
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            nome = keys[i][2]
            if nome == 'hold':
                a.interpolation = 'CONSTANT'; continue
            x1, y1, x2, y2 = CURVAS[nome]
            dt, dv = b.co.x - a.co.x, b.co.y - a.co.y
            a.interpolation = 'BEZIER'
            a.handle_right_type = 'FREE'; b.handle_left_type = 'FREE'
            a.handle_right = (a.co.x + x1 * dt, a.co.y + y1 * dv)
            b.handle_left = (a.co.x + x2 * dt, a.co.y + y2 * dv)
        fc.update()


for o in [perf] + [e['h'] for e in ELS] + [c for c, _ in CAMS] + [ch for e in ELS for ch in e['h'].children_recursive]:
    o.animation_data_clear()
sc.frame_start, sc.frame_end, sc.render.fps = 1, 300, FPS

# ---------------------------------------------------------------- frasco
perf.rotation_euler = (0, TILT, 0)
perf.location = (0, 0, PIVOT_Z)
anim(perf, 'location', 0, [(fr(0), -2.8, 'freio'), (fr(DUR), 0.0, 'geo'), (300, 0.0, None)])
st = lambda k: 1 + CENA * k
en = lambda k: CENA * (k + 1)
anim(perf, 'rotation_euler', 2, [
    (fr(0), 0.0, 'freio'), (fr(DUR), 4 * math.pi, 'easy'), (en(0), 4 * math.pi + 0.25, 'easy'),
    (st(1), 0.10, 'easy'), (en(1), 0.25, 'easy'),
    (st(2), -0.70, 'pico_suave'), (en(2), 0.70, 'easy'),
    (st(3), 0.30, 'easy'), (en(3), -0.10, 'easy'),
    (st(4), -0.12, 'easy'), (300, 0.12, None)])
anim(perf, 'location', 2, [(1, PIVOT_Z, 'geo'), (300, PIVOT_Z, None)])
anim(perf, 'scale', None, [(1, (1.0,) * 3, 'geo'), (300, (1.4,) * 3, None)])
for fc in fcurves_of(perf):            # flutuacao suave no ar
    if fc.data_path == 'location' and fc.array_index == 2:
        m = fc.modifiers.new('NOISE'); m.strength = 0.08; m.scale = 45; m.phase = 3

# ---------------------------------------------------------------- ingredientes (explosao no pouso)
T_END = 300 / FPS
for el in ELS:
    h, P = el['h'], el['P']
    Cy = Vector((C.x, P.y, C.z))
    Pa = Vector((C.x + (P.x - C.x), P.y, C.z + (P.z - C.z)))
    kz = 1 + (T_END - TE) * 0.035
    Pz = Vector((C.x + (P.x - C.x) * kz, P.y, C.z + (P.z - C.z) * kz))
    anim(h, 'location', None, [(1, Cy, 'hold'), (fr(TE), Cy, 'estalo'), (fr(TE + 0.7), Pa, 'geo'), (300, Pz, None)])
    s0, s1 = el['size'], el['size'] * (1 + (T_END - TE) * 0.02)
    anim(h, 'scale', None, [(1, (0.001,) * 3, 'hold'), (fr(TE), (0.2 * s0,) * 3, 'estalo'),
                            (fr(TE + 0.7), (s0,) * 3, 'geo'), (300, (s1,) * 3, None)])
    r0 = el['rot']
    anim(h, 'rotation_euler', None, [(fr(TE), r0, 'geo'), (300, r0, None)])

# orbita + giro lento continuo (todas as cenas): funcoes senoidais somadas as chaves,
# entram suaves logo depois da explosao (blend in) e nunca param
F0 = fr(TE + 0.35)
def gerador(fc, tipo, amp, periodo_s, fase):
    if tipo == 'giro':                 # rotacao constante: amp = radianos por segundo
        g = fc.modifiers.new('GENERATOR'); g.use_additive = True
        g.mode = 'POLYNOMIAL'; g.poly_order = 1
        w = amp / FPS
        g.coefficients[0] = -w * F0; g.coefficients[1] = w
    else:                              # orbita / balanco: seno
        g = fc.modifiers.new('FNGENERATOR'); g.use_additive = True
        g.function_type = 'SIN'; g.amplitude = amp
        g.phase_multiplier = 2 * math.pi / (periodo_s * FPS); g.phase_offset = fase
    g.use_restricted_range = True; g.frame_start = F0; g.frame_end = 400; g.blend_in = 24


ORB = [  # raio, periodo(s), giro rad/s, inclinacao 3D (rad)
    (0.10, 6.0, 0.11, 0.14), (0.08, 7.0, 0.15, 0.16), (0.12, 8.0, 0.07, 0.10),
    (0.07, 5.5, 0.16, 0.18), (0.06, 6.5, 0.20, 0.18), (0.08, 7.5, 0.14, 0.16)]
for i, el in enumerate(ELS):
    h = el['h']; r, T, giro, inc = ORB[i % len(ORB)]; d = el['dir']; fase = i * 1.3
    for fc in fcurves_of(h):
        if fc.data_path == 'location':
            if fc.array_index == 0: gerador(fc, 'sin', r, T, fase)
            if fc.array_index == 2: gerador(fc, 'sin', r * 0.8, T, fase + math.pi / 2 * d)
            if fc.array_index == 1: gerador(fc, 'sin', r * 0.6, T * 1.4, fase + 0.7)
        if fc.data_path == 'rotation_euler':
            if fc.array_index == 1: gerador(fc, 'giro', giro * d, 0, 0)
            if fc.array_index == 0: gerador(fc, 'sin', inc, T * 0.9, fase + 0.4)
            if fc.array_index == 2: gerador(fc, 'sin', inc, T * 1.1, fase + 1.9)
FLY.hide_render = True

# ---------------------------------------------------------------- cameras: corte seco + leve aproximacao
sc.timeline_markers.clear()
# cada camera gira devagar em volta do frasco (eixos X e Y da tela) presa a um pivo no alvo
ORBITA = [  # (giro horizontal graus inicio, fim), (inclinacao graus inicio, fim)
    ((7, -5), (2.5, -1.5)), ((5, -5), (1.5, -1.5)), ((-11, 10), (3, -1)),
    ((9, -8), (-2.5, 2.5)), ((-8, 6), (2, -1.5))]
bpy.context.view_layer.update()
for k, (c, _) in enumerate(CAMS):
    m = sc.timeline_markers.new(f'Cena_{k+1}', frame=st(k)); m.camera = c
    pv = bpy.data.objects.new(f'Pivo_Orbita_{k+1}', None); sc.collection.objects.link(pv)
    pv.location = Vector(c['alvo']); pv.rotation_mode = 'XYZ'
    bpy.context.view_layer.update()
    mw = c.matrix_world.copy()
    c.parent = pv; c.matrix_parent_inverse = pv.matrix_world.inverted(); c.matrix_world = mw
    L0 = c.location.copy()
    q = mw.to_quaternion()
    fwd = (q @ Vector((0, 0, -1))).normalized(); dirx = (q @ Vector((1, 0, 0))).normalized()
    if k == 1:   # cena 2: camera passa rente ao frasco, da direita para a esquerda
        anim(c, 'location', None, [(st(k), L0, 'easy'), (en(k), L0 - dirx * 0.45 + fwd * 0.15, None)])
    else:
        push = (0.35, 0, 0.35, 0.25, 0.30)[k]
        anim(c, 'location', None, [(st(k), L0, 'pico_suave'), (en(k), L0 + fwd * push, None)])
    (y0, y1), (p0, p1) = ORBITA[k]
    anim(pv, 'rotation_euler', 2, [(st(k), math.radians(y0), 'easy'), (en(k), math.radians(y1), None)])
    anim(pv, 'rotation_euler', 0, [(st(k), math.radians(p0), 'easy'), (en(k), math.radians(p1), None)])
sc.camera = CAMS[0][0]
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, 'perfume_3d.blend'))
print('ANIMACAO PRONTA')

# ---------------------------------------------------------------- previa (baixa qualidade, so para aprovar o movimento)
if TESTE:
    os.makedirs(os.path.join(BASE, 'previa_teste'), exist_ok=True)
    sc.render.resolution_percentage = 34; sc.cycles.samples = 16
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 85
    for f in TESTE:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(BASE, 'previa_teste', f't_{f:04d}.jpg')
        bpy.ops.render.render(write_still=True)
    print('TESTE PRONTO')
elif RENDER_PREVIA:
    os.makedirs(PREV_DIR, exist_ok=True)
    sc.render.resolution_percentage = 34
    sc.cycles.samples = 16
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 82
    sc.render.filepath = os.path.join(PREV_DIR, 'f_')
    bpy.ops.render.render(animation=True)
    print('PREVIA PRONTA')
