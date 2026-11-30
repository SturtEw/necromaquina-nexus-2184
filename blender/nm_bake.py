# =============================================================================
# NECROMÁQUINA — bake de sprites (câmera ortográfica 30° do jogo)
# Tropas: 12 modelos × tiers 1/5/9 × 5 direções (3 espelhadas no jogo) × idle 2 + walk 4 + attack 3
# Prédios: 15 arquétipos × tiers 1/4/7/10 → B (corpo), A:0..7 (peças animadas), H:0..7 (cabeça das torres)
# Cada quadro vira um PNG + âncora (pixel do ponto de chão do modelo) num JSON; o recorte e o
# empacotamento dos atlas são feitos depois (nm_pack.py).
# =============================================================================
import json, math, os, time

PPM_U = 52.0
HD = 2.0          # bake em 2x: o atlas HD usa direto; o padrão é reduzido pela metade no empacotamento
BAKE = ROOT + r'\bake'
U_DIRS = (-135, -90, -45, 0, 45)
U_CLIPS = (('idle', 2), ('walk', 4), ('attack', 3))

def _prep_render():
    sc = bpy.context.scene
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    try: sc.eevee.taa_render_samples = 24
    except Exception: pass
    p = bpy.data.objects.get('NM_BG')
    if p: p.hide_render = True
    return sc

def _set_frame(ppm, center, w_m, h_m):
    frame_camera(ppm, center=center, w_m=w_m, h_m=h_m)
    ax, ay = project((0, 0, 0))
    return ax, ay

def bake_units(uids=None, tiers=(1, 5, 9)):
    sc = _prep_render(); _isolate('NM_UNITS')
    os.makedirs(BAKE + r'\u', exist_ok=True)
    uids = uids or list(UNIT_BUILDERS.keys())
    out = {}
    t0 = time.time()
    for uid in uids:
        for tier in tiers:
            clear_collection('NM_UNITS')
            U = build_unit(uid, tier)
            fr = 3.4 if uid in ('TITAN_X', 'VTOL') else 2.8
            ax, ay = _set_frame(PPM_U * HD, (0, 0, 0.55), fr, fr)
            meta = {'air': bool(U.get('air')), 'hgt': U.get('hgt', 1.0)}
            frames = {}
            for d in U_DIRS:
                U['root'].rotation_euler.z = -math.radians(d)
                for clip, n in U_CLIPS:
                    for i in range(n):
                        pose(U, clip, i, n)
                        bpy.context.view_layer.update()
                        key = 'U:%s:%d:%s:%d:%d' % (uid, tier, clip, d, i)
                        fn = '%s_%d_%s_%d_%d.png' % (uid, tier, clip, d, i)
                        render_to(os.path.join(BAKE, 'u', fn))
                        mz = None
                        if U.get('muzzle') is not None:
                            px, py = project(tuple(U['muzzle'].matrix_world.translation))
                            mz = [round(px - ax, 1), round(py - ay, 1)]
                        frames[key] = {'f': fn, 'ax': ax, 'ay': ay, 'mz': mz}
            out['%s_%d' % (uid, tier)] = {'meta': meta, 'frames': frames}
    with open(BAKE + r'\u\units_%s_%s.json' % ('_'.join(uids) if len(uids) < 4 else 'all', '_'.join(str(t) for t in tiers)), 'w', encoding='utf-8') as f:
        json.dump(out, f)
    return {'n': sum(len(v['frames']) for v in out.values()), 's': round(time.time() - t0, 1)}

# -------------------------------------------------------------------- prédios
def _mesh_under(objs):
    return [o for o in objs if o.type == 'MESH']

def _all_under(e):
    out = [e]
    for c in e.children: out += _all_under(c)
    return out

def bake_buildings(archs=None, tiers=TIERS):
    sc = _prep_render(); _isolate('NM_BUILD')
    os.makedirs(BAKE + r'\b', exist_ok=True)
    archs = archs or list(BUILD_BUILDERS.keys())
    out = {}; t0 = time.time()
    for arch in archs:
        for t in tiers:
            clear_collection('NM_BUILD')
            B = build_building(arch, t)
            bpy.context.view_layer.update()
            allo = list(bpy.data.collections['NM_BUILD'].all_objects)
            anim = set(); head = set()
            for e in B['anim']: anim.update(_mesh_under(_all_under(e)))
            for e in B['head']: head.update(_mesh_under(_all_under(e)))
            body = [o for o in _mesh_under(allo) if o not in anim and o not in head]
            # enquadramento exato (+ margem), mesma escala do jogo
            x0, x1, y0, y1, r, u = _screen_extents(_mesh_under(allo))
            # cabeças giram: margem extra
            pad = 0.35 + (0.4 if B['head'] else 0.0)
            W, H = (x1 - x0) + pad * 2, (y1 - y0) + pad * 2
            c = r * ((x0 + x1) / 2) + u * ((y0 + y1) / 2)
            # centro da câmera: ponto no mundo cuja projeção é o centro do retângulo
            sc_ = bpy.context.scene; cam = sc_.camera
            el = CAM_ELEV * D2R; dvec = Vector((1, -1, 0)).normalized()
            PP = PPM_BUILD * HD
            Wp = max(16, int(math.ceil(W * PP))); Hp = max(16, int(math.ceil(H * PP)))
            sc_.render.resolution_x = Wp; sc_.render.resolution_y = Hp
            cam.data.ortho_scale = max(Wp, Hp) / PP
            cam.location = c + (dvec * math.cos(el) + Vector((0, 0, math.sin(el)))) * 60
            bpy.context.view_layer.update()
            ax, ay = project((0, 0, 0))
            topz = max((o.matrix_world @ Vector(v)).z for o in _mesh_under(allo) for v in o.bound_box)
            key = '%s_%d' % (arch, t)
            ent = {'B': None, 'A': [], 'H': [], 'ax': ax, 'ay': ay}
            def vis(objs, show, hold=False):
                for o in objs: o.hide_render = not show; o.is_holdout = hold
            # B: corpo
            vis(body, True); vis(anim, False); vis(head, False)
            fn = 'B_%s.png' % key; render_to(os.path.join(BAKE, 'b', fn)); ent['B'] = fn
            # A: peças animadas, corpo como máscara (oclusão correta)
            if B['anim']:
                vis(body, True, True); vis(anim, True); vis(head, False)
                base = [e.rotation_euler.z for e in B['anim']]
                for i in range(8):
                    for e, b0 in zip(B['anim'], base): e.rotation_euler.z = b0 + i / 8 * math.tau
                    bpy.context.view_layer.update()
                    fn = 'A_%s_%d.png' % (key, i); render_to(os.path.join(BAKE, 'b', fn)); ent['A'].append(fn)
                for e, b0 in zip(B['anim'], base): e.rotation_euler.z = b0
            # H: cabeça da torre nas 8 direções do jogo (di × 45° = atan2 na grade; Blender yaw = −ângulo)
            if B['head']:
                vis(body, True, True); vis(anim, True, True); vis(head, True)
                for di in range(8):
                    for e in B['head']: e.rotation_euler.z = -di * math.pi / 4
                    bpy.context.view_layer.update()
                    fn = 'H_%s_%d.png' % (key, di); render_to(os.path.join(BAKE, 'b', fn)); ent['H'].append(fn)
            vis(body + list(anim) + list(head), True)
            meta = {'anim': 8 if B['anim'] else 0, 'head': 8 if B['head'] else 0, 'h': round(topz, 4), 'size': BUILD_SIZE[arch]}
            if B.get('core'): meta['core'] = [B['core'][0], -B['core'][1], B['core'][2]]
            if B.get('alcoves'): meta['alcoves'] = [[a[0], -a[1], a[2]] for a in B['alcoves']]
            ent['meta'] = meta
            out[key] = ent
    with open(BAKE + r'\b\build_%s.json' % ('_'.join(archs) if len(archs) < 4 else 'all'), 'w', encoding='utf-8') as f:
        json.dump(out, f)
    return {'n': len(out), 's': round(time.time() - t0, 1)}
