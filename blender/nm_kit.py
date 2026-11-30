# =============================================================================
# NECROMÁQUINA — Kit estilizado para Blender 4.x/5.x (bpy)
# Formas suaves (cilindros/esferas/caixas biseladas + Subdivision + Weighted Normal),
# materiais PBR procedurais dungeon-punk e câmera 2.5D casada com o jogo.
# =============================================================================
import bpy, bmesh, math, os, json
from mathutils import Vector, Matrix, Euler

ROOT = r"C:\Users\carlo\Downloads\NecromaquinaV1\nm_blender"
os.makedirs(ROOT, exist_ok=True)
TAU = math.tau
D2R = math.pi / 180

# ---------------------------------------------------------------- materiais
def _hex(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, a)

MATS = {}
EMIT_K = 0.42   # fator de emissão para sprites (a especificação fica em m['nm_estr'] e no .glb)
def mat(name, base='#6E351A', metal=0.6, rough=0.5, wear=None, emit=None, estr=0.0, trans=0.0, grunge=0.35, flat=False, coat=0.0):
    """Principled BSDF com desgaste procedural (ruído + AO) e opção de emissão/transmissão."""
    key = name
    if key in MATS and MATS[key].name in bpy.data.materials:
        return MATS[key]
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (900, 0)
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled'); bsdf.location = (600, 0)
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    bsdf.inputs['Metallic'].default_value = metal
    bsdf.inputs['Roughness'].default_value = rough
    if 'Coat Weight' in bsdf.inputs: bsdf.inputs['Coat Weight'].default_value = coat
    col = _hex(base)
    if grunge > 0 and not emit:
        tc = nt.nodes.new('ShaderNodeTexCoord'); tc.location = (-800, 0)
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.location = (-600, 0)
        nz.inputs['Scale'].default_value = 11.0; nz.inputs['Detail'].default_value = 8.0
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.location = (-380, 0)
        ramp.color_ramp.elements[0].position = 0.47; ramp.color_ramp.elements[1].position = 0.6
        # micro-riscos / metal martelado: varia rugosidade e relevo fino
        fz = nt.nodes.new('ShaderNodeTexNoise'); fz.location = (-600, -320)
        fz.inputs['Scale'].default_value = 70.0; fz.inputs['Detail'].default_value = 3.0
        nt.links.new(tc.outputs['Object'], fz.inputs['Vector'])
        rmap = nt.nodes.new('ShaderNodeMapRange'); rmap.location = (300, -420)
        rmap.inputs['To Min'].default_value = max(0.05, rough - 0.14); rmap.inputs['To Max'].default_value = min(1.0, rough + 0.14)
        nt.links.new(fz.outputs['Fac'], rmap.inputs['Value']); nt.links.new(rmap.outputs['Result'], bsdf.inputs['Roughness'])
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.location = (-120, 60)
        nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
        gm = nt.nodes.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; gm.location = (-250, 120)
        nt.links.new(ramp.outputs['Color'], gm.inputs[0]); gm.inputs[1].default_value = grunge * 0.7
        nt.links.new(gm.outputs[0], mix.inputs['Factor'])
        mix.inputs[6].default_value = col
        mix.inputs[7].default_value = _hex(wear) if wear else tuple(c * 0.45 for c in col[:3]) + (1,)
        # cavidades mais escuras (AO) e arestas levemente mais claras
        ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.location = (-120, -160)
        ao.inputs['Distance'].default_value = 0.25
        mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.location = (200, 0)
        mul.inputs[0].default_value = 0.55
        nt.links.new(mix.outputs[2], mul.inputs[6])
        nt.links.new(ao.outputs['AO'], mul.inputs[7])
        nt.links.new(mul.outputs[2], bsdf.inputs['Base Color'])
        bump = nt.nodes.new('ShaderNodeBump'); bump.location = (300, -260); bump.inputs['Strength'].default_value = 0.1
        nt.links.new(nz.outputs['Fac'], bump.inputs['Height'])
        bump2 = nt.nodes.new('ShaderNodeBump'); bump2.location = (450, -300); bump2.inputs['Strength'].default_value = 0.07
        nt.links.new(fz.outputs['Fac'], bump2.inputs['Height']); nt.links.new(bump.outputs['Normal'], bump2.inputs['Normal'])
        bump = bump2
        nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    else:
        bsdf.inputs['Base Color'].default_value = col
    if emit:
        bsdf.inputs['Emission Color'].default_value = _hex(emit)
        bsdf.inputs['Emission Strength'].default_value = estr * EMIT_K
        m['nm_estr'] = estr
    if trans > 0:
        bsdf.inputs['Transmission Weight'].default_value = trans
        try: m.surface_render_method = 'DITHERED'
        except Exception: pass
    m.diffuse_color = col
    MATS[key] = m
    return m

def base_materials():
    return {
        'rust':   mat('Mat_Rusted_Scrap', '#7A3B1E', 0.45, 0.55, wear='#C77A45', grunge=0.5),
        'gun':    mat('Mat_Gunmetal_Armor', '#2E3A4A', 0.55, 0.38, wear='#6B7A8C', grunge=0.3),
        'steel':  mat('Mat_Brushed_Steel', '#55657A', 0.6, 0.35, wear='#8C9BAD', grunge=0.3),
        'bronze': mat('Mat_Bronze', '#A06A35', 0.6, 0.38, wear='#E0A86A', grunge=0.35),
        'gold':   mat('Mat_Gold_Trim', '#D8A43A', 0.75, 0.3, wear='#FFE2A0', grunge=0.2),
        'dark':   mat('Mat_Dark_Iron', '#262B33', 0.45, 0.5, wear='#3A4048', grunge=0.3),
        'cloth':  mat('Mat_Cloak', '#3A3C52', 0.0, 0.85, wear='#4A4B60', grunge=0.4),
        'cloth_v': mat('Mat_Cloak_Violet', '#3E2760', 0.0, 0.8, wear='#4C2C6E', grunge=0.4),
        'leather': mat('Mat_Leather', '#3D2A1E', 0.0, 0.7, wear='#6B4A33', grunge=0.4),
        'skin':   mat('Mat_Skin', '#C08A68', 0.0, 0.6, grunge=0.08),
        'red':    mat('Mat_Red_Plate', '#9A3220', 0.45, 0.45, wear='#C0563A', grunge=0.4),
        'olive':  mat('Mat_Olive_Plate', '#5E7034', 0.4, 0.45, wear='#8A9A50', grunge=0.4),
        'teal':   mat('Mat_Teal_Plate', '#2A6A75', 0.5, 0.4, wear='#5FA4AE', grunge=0.35),
        'violet': mat('Mat_Violet_Plate', '#55358F', 0.5, 0.4, wear='#7E5BC4', grunge=0.35),
        'cyan':   mat('Mat_Ether_Cyan', '#00F0FF', 0.0, 0.3, emit='#00F0FF', estr=6.5, grunge=0),
        'goldE':  mat('Mat_Liquid_Light_Gold', '#FFB800', 0.0, 0.3, emit='#FFB800', estr=7.0, grunge=0),
        'quartz': mat('Mat_Abyssal_Quartz', '#A855F7', 0.0, 0.15, emit='#A855F7', estr=5.5, trans=0.45, grunge=0),
        'emer':   mat('Mat_Bio_Emerald', '#00F5A0', 0.0, 0.3, emit='#00F5A0', estr=6.0, grunge=0),
        'amber':  mat('Mat_Amber_Glow', '#FF8A1F', 0.0, 0.3, emit='#FF8A1F', estr=6.0, grunge=0),
        'magenta': mat('Mat_Magenta_Glow', '#E879F9', 0.0, 0.3, emit='#E879F9', estr=5.0, grunge=0),
        'glass':  mat('Mat_Glass_Tint', '#7FE7FF', 0.0, 0.08, emit='#2BC7E8', estr=1.2, trans=0.6, grunge=0),
        'black':  mat('Mat_Rubber', '#0B0C0E', 0.0, 0.8, grunge=0.1),
    }

# ---------------------------------------------------------------- malhas
COL = {'c': None}
def collection(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    COL['c'] = c
    return c

def _obj(name, bm, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), smooth=True, bevel=0.0, segs=3, subd=0, wn=True, tag=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    (COL['c'] or bpy.context.scene.collection).objects.link(o)
    if m: o.data.materials.append(m)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = rot; o.scale = scale
    if bevel > 0:
        b = o.modifiers.new('Bevel', 'BEVEL'); b.width = bevel; b.segments = segs; b.limit_method = 'ANGLE'; b.angle_limit = 0.6
        try: b.harden_normals = False
        except Exception: pass
    if subd > 0:
        s = o.modifiers.new('Subd', 'SUBSURF'); s.levels = subd; s.render_levels = subd + 1
    if wn and smooth:
        try:
            w = o.modifiers.new('WN', 'WEIGHTED_NORMAL'); w.keep_sharp = True
        except Exception: pass
    if tag: o['nm_tag'] = tag
    return o

def empty(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), tag=None):
    o = bpy.data.objects.new(name, None); o.empty_display_size = 0.1
    (COL['c'] or bpy.context.scene.collection).objects.link(o)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = rot
    if tag: o['nm_tag'] = tag
    return o

def cyl(name, r, h, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), r2=None, segs=20, bevel=0.03, z0=True, **kw):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=h)
    if z0: bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, h / 2))
    o = _obj(name, bm, m, parent, loc, rot, bevel=bevel, **kw)
    o['nm_shape'] = [0.0, r, h, r if r2 is None else r2, 1.0 if z0 else 0.0, float(segs)]
    return o

def sph(name, r, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), segs=20, rings=12, **kw):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    return _obj(name, bm, m, parent, loc, rot, scale, **kw)

def rbox(name, sx, sy, sz, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=None, segs=3, z0=True, taper=1.0, **kw):
    """Caixa SEMPRE biselada (cantos arredondados); taper < 1 afina o topo."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        k = taper if v.co.z > 0 else 1.0
        v.co.x *= sx * k; v.co.y *= sy * k; v.co.z *= sz
        if z0: v.co.z += sz / 2
    bw = bevel if bevel is not None else min(sx, sy, sz) * 0.22
    o = _obj(name, bm, m, parent, loc, rot, bevel=bw, segs=segs, **kw)
    o['nm_shape'] = [1.0, sx, sy, sz, taper, 1.0 if z0 else 0.0]
    return o

def torus(name, R, r, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), segs=28, rsegs=10, **kw):
    bm = bmesh.new(); rings = []
    for i in range(segs):
        a = i / segs * TAU; ring = []
        for j in range(rsegs):
            b = j / rsegs * TAU
            x = (R + r * math.cos(b)) * math.cos(a); y = (R + r * math.cos(b)) * math.sin(a); z = r * math.sin(b)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for i in range(segs):
        for j in range(rsegs):
            a, b2 = rings[i], rings[(i + 1) % segs]
            bm.faces.new((a[j], b2[j], b2[(j + 1) % rsegs], a[(j + 1) % rsegs]))
    return _obj(name, bm, m, parent, loc, rot, **kw)

def crystal(name, r, h, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), sides=6, tip=0.32, **kw):
    """Cristal facetado (prisma + ponta), sombreamento plano."""
    bm = bmesh.new()
    bot = [bm.verts.new((r * 0.7 * math.cos(i / sides * TAU), r * 0.7 * math.sin(i / sides * TAU), 0)) for i in range(sides)]
    mid = [bm.verts.new((r * math.cos(i / sides * TAU), r * math.sin(i / sides * TAU), h * (1 - tip))) for i in range(sides)]
    top = bm.verts.new((0, 0, h))
    bm.faces.new(list(reversed(bot)))
    for i in range(sides):
        j = (i + 1) % sides
        bm.faces.new((bot[i], bot[j], mid[j], mid[i]))
        bm.faces.new((mid[i], mid[j], top))
    kw.setdefault('wn', False)
    return _obj(name, bm, m, parent, loc, rot, smooth=False, **kw)

def cone(name, r, h, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), segs=16, **kw):
    return cyl(name, r, h, m, parent, loc, rot, r2=0.0, segs=segs, bevel=0.0, **kw)

def tube_arc(name, R, r, a0, a1, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), segs=14, rsegs=8, **kw):
    """Arco tubular (contrafortes curvos, alças, cabos)."""
    bm = bmesh.new(); rings = []
    for i in range(segs + 1):
        a = a0 + (a1 - a0) * i / segs; ring = []
        for j in range(rsegs):
            b = j / rsegs * TAU
            ring.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), r * math.sin(b), (R + r * math.cos(b)) * math.sin(a))))
        rings.append(ring)
    for i in range(segs):
        for j in range(rsegs):
            bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % rsegs], rings[i][(j + 1) % rsegs]))
    return _obj(name, bm, m, parent, loc, rot, **kw)

def ring_of(fn, n, radius, z=0.0, start=0.0, face_out=True):
    out = []
    for i in range(n):
        a = start + i / n * TAU
        out.append(fn(i, (radius * math.cos(a), radius * math.sin(a), z), a))
    return out

# ---------------------------------------------------------------- cena de bake
CAM_ELEV = 30.0             # projeção do jogo (TILE 50×25 → 30° de elevação, ortográfica)
PPM_BUILD = 70.7107         # 2 px de sprite por px de jogo × 35,355 px de jogo por metro

def clear_collection(name):
    c = bpy.data.collections.get(name)
    if not c: return
    for o in list(c.all_objects):
        me = o.data if o.type == 'MESH' else None
        bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users == 0: bpy.data.meshes.remove(me)

def bake_scene():
    sc = bpy.data.scenes.get('NM_BAKE') or bpy.data.scenes.new('NM_BAKE')
    bpy.context.window.scene = sc
    r = sc.render
    r.engine = 'BLENDER_EEVEE'
    r.film_transparent = True
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '8'
    r.resolution_percentage = 100
    try: sc.eevee.taa_render_samples = 24
    except Exception: pass
    try: sc.eevee.use_shadows = True
    except Exception: pass
    try:
        sc.view_settings.view_transform = 'AgX'
        for lk in ('AgX - Medium High Contrast', 'Medium High Contrast', 'AgX - Punchy', 'Punchy'):
            try: sc.view_settings.look = lk; break
            except Exception: pass
    except Exception: pass
    w = sc.world or bpy.data.worlds.new('NM_World'); sc.world = w; w.use_nodes = True
    bg = next((n for n in w.node_tree.nodes if n.type == 'BACKGROUND'), None)
    if bg: bg.inputs[0].default_value = (0.32, 0.3, 0.3, 1); bg.inputs[1].default_value = 1.0
    # câmera ortográfica 2.5D
    cam = bpy.data.objects.get('NM_Cam')
    if not cam:
        cam = bpy.data.objects.new('NM_Cam', bpy.data.cameras.new('NM_Cam')); sc.collection.objects.link(cam)
    elif cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    cam.data.type = 'ORTHO'; cam.data.clip_start = 0.1; cam.data.clip_end = 200
    el = CAM_ELEV * D2R
    d = Vector((1, -1, 0)).normalized()
    pos = d * math.cos(el) * 50 + Vector((0, 0, math.sin(el) * 50))
    cam.location = pos
    cam.rotation_euler = (-pos).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    # luzes: sol quente do deserto, preenchimento ciano de Éter, contraluz
    def light(name, kind, energy, color, rot, size=None):
        L = bpy.data.objects.get(name)
        if not L:
            L = bpy.data.objects.new(name, bpy.data.lights.new(name, kind)); sc.collection.objects.link(L)
        elif L.name not in sc.collection.objects:
            sc.collection.objects.link(L)
        L.data.energy = energy; L.data.color = color; L.rotation_euler = rot
        if size is not None and hasattr(L.data, 'angle'): L.data.angle = size
        return L
    light('NM_Key', 'SUN', 5.0, (1.0, 0.86, 0.66), (52 * D2R, 0, -20 * D2R), 0.12)
    light('NM_Fill', 'SUN', 1.6, (0.45, 0.85, 1.0), (60 * D2R, 0, 150 * D2R))
    light('NM_Rim', 'SUN', 2.6, (0.85, 0.95, 1.0), (-70 * D2R, 0, 45 * D2R))
    return sc

def frame_camera(ppm, center=(0, 0, 0.6), w_m=2.0, h_m=2.0):
    """Resolução e escala da câmera para ppm pixels por metro; devolve (W,H)."""
    sc = bpy.context.scene; cam = sc.camera
    W = max(16, int(math.ceil(w_m * ppm))); H = max(16, int(math.ceil(h_m * ppm)))
    sc.render.resolution_x = W; sc.render.resolution_y = H
    cam.data.ortho_scale = max(W, H) / ppm
    el = CAM_ELEV * D2R; d = Vector((1, -1, 0)).normalized()
    cam.location = Vector(center) + d * math.cos(el) * 50 + Vector((0, 0, math.sin(el) * 50))
    return W, H

def project(co):
    """Coordenada de mundo → pixel (x da esquerda, y de cima) na imagem renderizada."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    v = world_to_camera_view(sc, sc.camera, Vector(co))
    return v.x * sc.render.resolution_x, (1 - v.y) * sc.render.resolution_y

def world_bbox(objs):
    import itertools
    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    bpy.context.view_layer.update()
    for o in objs:
        if o.type != 'MESH': continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector((min(mn[i], w[i]) for i in range(3))); mx = Vector((max(mx[i], w[i]) for i in range(3)))
    return mn, mx

def render_to(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path
