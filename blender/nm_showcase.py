# =============================================================================
# NECROMÁQUINA — vitrines (folhas de apresentação) das tropas e construções
# =============================================================================
import math

def world_bg(sc):
    w = sc.world
    for n in w.node_tree.nodes:
        if n.type == 'BACKGROUND': return n
    n = w.node_tree.nodes.new('ShaderNodeBackground')
    out = [x for x in w.node_tree.nodes if x.type == 'OUTPUT_WORLD']
    if out: w.node_tree.links.new(n.outputs[0], out[0].inputs[0])
    return n

def _screen_place(root, col, row, dx, dy):
    """Coloca o objeto numa grade alinhada à tela (direita = (1,1)/√2, baixo = (1,-1)/√2 no mundo)."""
    sx, sy = col * dx, row * dy
    root.location = (sx * 0.7071 + sy * 0.7071, sx * 0.7071 - sy * 0.7071, 0)

def _screen_extents(objs):
    el = CAM_ELEV * D2R; a = 0.70710678
    r = Vector((a, a, 0)); u = Vector((-a * math.sin(el), a * math.sin(el), math.cos(el)))
    xs, ys = [], []
    bpy.context.view_layer.update()
    for o in objs:
        if o.type != 'MESH' or o.hide_render: continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); xs.append(w.dot(r)); ys.append(w.dot(u))
    return min(xs), max(xs), min(ys), max(ys), r, u

def _isolate(keep):
    for c in bpy.data.collections:
        if c.name.startswith('NM_') and c.name != keep:
            c.hide_render = True
    if keep in bpy.data.collections: bpy.data.collections[keep].hide_render = False

def _shoot(path, objs, res_w, pad=0.06, bgcol=(0.035, 0.026, 0.02, 1)):
    sc = bpy.context.scene
    x0, x1, y0, y1, r, u = _screen_extents(objs)
    W, H = (x1 - x0), (y1 - y0)
    span = max(W, H) * (1 + 2 * pad)
    sc.render.resolution_x = res_w
    sc.render.resolution_y = max(64, int(res_w * (H * (1 + 2 * pad)) / (W * (1 + 2 * pad))))
    el = CAM_ELEV * D2R; d = Vector((1, -1, 0)).normalized()
    c = r * ((x0 + x1) / 2) + u * ((y0 + y1) / 2)
    cam = sc.camera
    cam.location = c + (d * math.cos(el) + Vector((0, 0, math.sin(el)))) * 80
    cam.data.ortho_scale = span
    sc.render.film_transparent = False
    plane = bpy.data.objects.get('NM_BG')
    if not plane:
        me = bpy.data.meshes.new('NM_BG'); S = 400
        me.from_pydata([(-S, -S, 0), (S, -S, 0), (S, S, 0), (-S, S, 0)], [], [(0, 1, 2, 3)])
        plane = bpy.data.objects.new('NM_BG', me); sc.collection.objects.link(plane)
        m = bpy.data.materials.new('NM_BG_mat'); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission')
        e.inputs[0].default_value = bgcol; e.inputs[1].default_value = 1.0
        nt.links.new(e.outputs[0], o.inputs[0]); plane.data.materials.append(m)
    plane.hide_render = False
    plane.location = (c.x, c.y, -0.05)
    render_to(path)
    plane.hide_render = True
    sc.render.film_transparent = True
    return path

def showcase_units(path, tiers=(1, 5, 9), res_w=2400, dir_deg=45):
    clear_collection('NM_UNITS'); _isolate('NM_UNITS')
    for ti, t in enumerate(tiers):
        for i, uid in enumerate(UNIT_BUILDERS.keys()):
            U = build_unit(uid, t)
            pose(U, 'idle', 0, 2)
            _screen_place(U['root'], i, ti, 1.9, 2.9)
            U['root'].rotation_euler.z = -math.radians(dir_deg)
    bpy.context.view_layer.update()
    return _shoot(path, list(bpy.data.collections['NM_UNITS'].all_objects), res_w)

def showcase_buildings(path, archs=None, tiers=TIERS, res_w=2400):
    clear_collection('NM_BUILD'); _isolate('NM_BUILD')
    archs = archs or list(BUILD_BUILDERS.keys())
    half = (len(archs) + 1) // 2
    groups = [archs[:half], archs[half:]]
    xoff = 0.0
    for g in groups:
        dx = max(BUILD_SIZE.get(a, 1.4) for a in g) * 1.15 + 1.4
        y = 0.0
        for a in g:
            sz = BUILD_SIZE.get(a, 1.4)
            y += sz * 0.75 + 1.1
            for ti, t in enumerate(tiers):
                B = build_building(a, t)
                sx, sy = xoff + ti * dx, y
                B['root'].location = (sx * 0.7071 + sy * 0.7071, sx * 0.7071 - sy * 0.7071, 0)
            y += sz * 0.75 + 1.1
        xoff += 4 * dx + 1.5
    bpy.context.view_layer.update()
    return _shoot(path, list(bpy.data.collections['NM_BUILD'].all_objects), res_w)
