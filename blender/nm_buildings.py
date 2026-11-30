# =============================================================================
# NECROMÁQUINA — 15 construções estilizadas em 4 tiers visuais (Lv1, Lv4, Lv7, Lv10)
# Lv1 sucata/bronze • Lv4 aço + Éter ciano + contrafortes curvos • Lv7 quartzo abissal violeta • Lv10 coroa dourada
# Peças marcadas: 'head' (gira para o alvo: 8 direções) e 'anim' (gira em loop: 8 quadros).
# =============================================================================
import math

BUILD_SIZE = {'CORE': 2.0, 'RIG': 1.4, 'RECYCLER': 1.4, 'SERVER': 1.4, 'TANK': 1.4, 'TURRET': 1.2, 'RAIL': 1.1, 'MORTAR': 1.3, 'SAM': 1.2,
              'LAB': 1.5, 'PAD': 1.5, 'DRONE_BAY': 1.3, 'WALL': 0.85, 'BASTION': 3.0, 'HANGAR': 3.0,
              'DOCK_KAEL': 1.6, 'DOCK_VALERIA': 1.6, 'DOCK_LYR': 1.6}
TIERS = (1, 4, 7, 10)

def tier_mats(t):
    M = MATS_B
    if t < 4:  return dict(body=M['rust'], trim=M['bronze'], dark=M['dark'], glow=M['amber'], glow2=M['cyan'], accent=M['bronze'])
    if t < 7:  return dict(body=M['gun'], trim=M['steel'], dark=M['dark'], glow=M['cyan'], glow2=M['cyan'], accent=M['teal'])
    if t < 10: return dict(body=M['gun'], trim=M['violet'], dark=M['dark'], glow=M['quartz'], glow2=M['cyan'], accent=M['violet'])
    return dict(body=M['gun'], trim=M['gold'], dark=M['dark'], glow=M['goldE'], glow2=M['quartz'], accent=M['violet'])

def new_b(arch, t):
    collection('NM_BUILD')
    B = {'arch': arch, 'tier': t, 'head': [], 'anim': [], 'core': None, 'alcoves': None}
    B['root'] = empty(arch + '_root')
    return B, tier_mats(t), MATS_B

def plinth(B, r, h, T, segs=8, z=0.0):
    o = cyl('plinth', r, h, T['dark'], B['root'], loc=(0, 0, z), segs=segs, bevel=0.04, rot=(0, 0, math.pi / segs))
    cyl('plinth_trim', r * 1.02, h * 0.28, T['trim'], B['root'], loc=(0, 0, z + h * 0.72), segs=segs, bevel=0.02, rot=(0, 0, math.pi / segs))
    return z + h

def buttresses(B, t, r, h, z, n=4, T=None, start=math.pi / 4):
    if t < 4: return
    for i in range(n):
        a = start + i / n * math.tau
        piv = empty('btr%d' % i, B['root'], (math.cos(a) * r, math.sin(a) * r, z), rot=(0, 0, a))
        tube_arc('btr_arc%d' % i, h * 0.55, 0.045 + 0.01 * (t >= 7), 0.0, math.pi * 0.62, T['trim'], piv, loc=(-h * 0.55, 0, 0), segs=12, rsegs=8)
        if t >= 7: crystal('btr_cr%d' % i, 0.05, 0.22, MATS_B['quartz'], piv, loc=(0.02, 0, 0.02), rot=(0, 0.5, 0))

def coils(B, t, r, z, n=2, T=None):
    if t < 4: return
    for i in range(n + (t >= 7)):
        torus('coil%d' % i, r, 0.03, T['glow2'] if t < 10 else MATS_B['cyan'], B['root'], loc=(0, 0, z + i * 0.09), segs=28, rsegs=8)

def crown(B, t, z, r, T=None, anim=True):
    """Lv7+: cristais de quartzo • Lv10: anéis dourados flutuantes (animados)."""
    if t >= 7:
        n = 3 if t < 10 else 5
        for i in range(n):
            a = i / n * math.tau
            crystal('crown_cr%d' % i, 0.06, 0.26 + 0.08 * (i % 2), MATS_B['quartz'], B['root'], loc=(math.cos(a) * r * 0.45, math.sin(a) * r * 0.45, z), rot=(math.sin(a) * 0.3, -math.cos(a) * 0.3, 0))
        crystal('crown_main', 0.1, 0.5, MATS_B['quartz'], B['root'], loc=(0, 0, z))
    if t >= 10:
        rg = empty('halo', B['root'], (0, 0, z + 0.62))
        torus('halo1', r * 0.55, 0.03, MATS_B['goldE'], rg, segs=36, rsegs=8)
        torus('halo2', r * 0.42, 0.02, MATS_B['magenta'], rg, loc=(0, 0, 0.08), rot=(0.25, 0, 0), segs=32, rsegs=6)
        if anim: B['anim'].append(rg)

# ----------------------------------------------------------------- arquétipos
def b_CORE(t):
    B, T, M = new_b('CORE', t)
    z = plinth(B, 0.95, 0.16, T, segs=8)
    cyl('body', 0.62, 0.55, T['body'], B['root'], loc=(0, 0, z), r2=0.5, segs=24, bevel=0.06)
    for i in range(6):
        a = i / 6 * math.tau
        rbox('rib%d' % i, 0.12, 0.08, 0.5, T['trim'], B['root'], loc=(math.cos(a) * 0.6, math.sin(a) * 0.6, z), rot=(0, 0, a), taper=0.8)
    sph('dome', 0.5, T['body'], B['root'], loc=(0, 0, z + 0.55), scale=(1, 1, 0.55), segs=28, rings=14)
    orb_z = z + 0.95 + 0.06 * (t >= 7)
    cyl('neck', 0.18, 0.2, T['trim'], B['root'], loc=(0, 0, z + 0.72), segs=16)
    sph('orb', 0.2, T['glow'] if t < 10 else M['goldE'], B['root'], loc=(0, 0, orb_z))
    rg = empty('orb_ring', B['root'], (0, 0, orb_z)); B['anim'].append(rg)
    torus('ring_a', 0.32, 0.025, T['glow2'] if t < 7 else M['magenta'], rg, rot=(0.5, 0, 0), segs=32, rsegs=6)
    torus('ring_b', 0.3, 0.02, M['goldE'] if t >= 4 else M['amber'], rg, rot=(-0.4, 0.5, 0), segs=32, rsegs=6)
    B['core'] = [0, 0, orb_z]
    for i in range(4):
        a = i / 4 * math.tau + math.pi / 4
        cyl('vent%d' % i, 0.08, 0.3, T['dark'], B['root'], loc=(math.cos(a) * 0.8, math.sin(a) * 0.8, z), segs=12)
        sph('vent_glow%d' % i, 0.06, T['glow2'], B['root'], loc=(math.cos(a) * 0.8, math.sin(a) * 0.8, z + 0.32))
    buttresses(B, t, 0.82, 0.9, z, n=4, T=T)
    if t >= 7: crown(B, t, orb_z + 0.15, 0.9, T)
    return B

def b_RIG(t):
    B, T, M = new_b('RIG', t)
    z = plinth(B, 0.62, 0.12, T, segs=8)
    rbox('housing', 0.8, 0.8, 0.42, T['body'], B['root'], loc=(0, 0, z))
    sph('cap', 0.36, T['trim'], B['root'], loc=(0, 0, z + 0.42), scale=(1, 1, 0.5))
    tower = empty('drill', B['root'], (0, 0, z + 0.5)); B['anim'].append(tower)
    cyl('drill_shaft', 0.08, 0.55 + 0.1 * (t >= 4), T['dark'], tower, segs=12)
    for i in range(3):
        a = i / 3 * math.tau
        rbox('drill_fin%d' % i, 0.04, 0.2, 0.5, T['glow'] if t >= 4 else M['amber'], tower, loc=(math.cos(a) * 0.1, math.sin(a) * 0.1, 0.05), rot=(0, 0, a), bevel=0.01)
    cyl('canister', 0.12, 0.34, M['goldE'], B['root'], loc=(0.32, -0.3, z), segs=14)
    cyl('canister2', 0.1, 0.28, M['goldE'] if t >= 4 else M['amber'], B['root'], loc=(-0.32, -0.3, z), segs=14)
    coils(B, t, 0.42, z + 0.1, n=1, T=T)
    crown(B, t, z + 1.15, 0.6, T)
    return B

def b_RECYCLER(t):
    B, T, M = new_b('RECYCLER', t)
    z = plinth(B, 0.62, 0.12, T, segs=10)
    cyl('vat_base', 0.48, 0.18, T['body'], B['root'], loc=(0, 0, z), segs=24)
    cyl('vat', 0.42, 0.55, M['glass'], B['root'], loc=(0, 0, z + 0.18), segs=24, bevel=0.02)
    cyl('sludge', 0.38, 0.4, M['emer'], B['root'], loc=(0, 0, z + 0.2), segs=24, bevel=0.02)
    for i in range(4):
        a = i / 4 * math.tau
        rbox('strap%d' % i, 0.06, 0.06, 0.6, T['trim'], B['root'], loc=(math.cos(a) * 0.43, math.sin(a) * 0.43, z + 0.15), rot=(0, 0, a))
    sph('lid', 0.44, T['body'], B['root'], loc=(0, 0, z + 0.73), scale=(1, 1, 0.35), segs=24)
    st = empty('stirrer', B['root'], (0, 0, z + 0.85)); B['anim'].append(st)
    cyl('motor', 0.1, 0.18, T['dark'], st, segs=12)
    for i in range(2): rbox('blade%d' % i, 0.5, 0.05, 0.02, T['trim'], st, loc=(0, 0, 0.18), rot=(0, 0, i * math.pi / 2), bevel=0.01)
    coils(B, t, 0.47, z + 0.3, n=1, T=T)
    crown(B, t, z + 1.05, 0.55, T)
    return B

def b_SERVER(t):
    B, T, M = new_b('SERVER', t)
    z = plinth(B, 0.62, 0.12, T, segs=4)
    rbox('rack', 0.78, 0.78, 0.9 + 0.15 * (t >= 7), T['body'], B['root'], loc=(0, 0, z))
    for i in range(5):
        rbox('led%d' % i, 0.02, 0.6, 0.035, T['glow2'] if i % 2 else M['goldE'], B['root'], loc=(0.4, 0, z + 0.15 + i * 0.15), bevel=0.01)
        rbox('ledb%d' % i, 0.6, 0.02, 0.035, T['glow2'], B['root'], loc=(0, -0.4, z + 0.15 + i * 0.15), bevel=0.01)
    top = z + 0.9 + 0.15 * (t >= 7)
    rbox('roof', 0.66, 0.66, 0.1, T['trim'], B['root'], loc=(0, 0, top))
    cyl('mast', 0.025, 0.35, T['dark'], B['root'], loc=(0.2, 0.2, top), segs=8, bevel=0)
    sph('mast_tip', 0.04, T['glow'], B['root'], loc=(0.2, 0.2, top + 0.37))
    if t >= 4:
        dish = empty('dish', B['root'], (-0.12, -0.1, top + 0.1)); B['anim'].append(dish)
        sph('dish_m', 0.2, T['trim'], dish, loc=(0.05, 0, 0.1), scale=(0.35, 1, 1), rot=(0, 0.6, 0))
    buttresses(B, t, 0.5, 0.7, z, n=4, T=T)
    crown(B, t, top + 0.12, 0.6, T)
    return B

def b_TANK(t):
    B, T, M = new_b('TANK', t)
    z = plinth(B, 0.62, 0.12, T, segs=12)
    cyl('tank_base', 0.4, 0.14, T['body'], B['root'], loc=(0, 0, z), segs=24)
    cyl('tank', 0.36, 0.7, M['glass'], B['root'], loc=(0, 0, z + 0.14), segs=24, bevel=0.03)
    cyl('fluid', 0.31, 0.62, M['emer'] if t < 7 else M['cyan'], B['root'], loc=(0, 0, z + 0.16), segs=24, bevel=0.03)
    sph('tank_top', 0.38, T['trim'], B['root'], loc=(0, 0, z + 0.84), scale=(1, 1, 0.45), segs=24)
    for i in range(3):
        a = i / 3 * math.tau + 0.4
        cyl('pipe%d' % i, 0.05, 0.75, T['dark'], B['root'], loc=(math.cos(a) * 0.46, math.sin(a) * 0.46, z), segs=10)
    coils(B, t, 0.39, z + 0.3, n=2, T=T)
    crown(B, t, z + 1.0, 0.55, T)
    return B

def _turret_head(B, T, M, t, build):
    h = empty('head', B['root'], (0, 0, B['_hz'])); B['head'].append(h)
    build(h)
    return h

def b_TURRET(t):
    B, T, M = new_b('TURRET', t)
    z = plinth(B, 0.55, 0.14, T, segs=8)
    cyl('base', 0.36, 0.3, T['body'], B['root'], loc=(0, 0, z), r2=0.3, segs=20)
    buttresses(B, t, 0.4, 0.5, z, n=4, T=T)
    B['_hz'] = z + 0.32
    def head(h):
        sph('hd', 0.28, T['trim'] if t >= 4 else T['body'], h, loc=(0, 0, 0.12), scale=(1.1, 1, 0.7), segs=24)
        for s in (1, -1):
            cyl('barrel%d' % s, 0.045, 0.5, T['dark'], h, loc=(0.18, s * 0.1, 0.12), rot=(0, math.pi / 2, 0), segs=12)
            sph('muz%d' % s, 0.05, T['glow'], h, loc=(0.69, s * 0.1, 0.12))
        rbox('sight', 0.1, 0.08, 0.08, T['glow2'], h, loc=(0.05, 0, 0.3), bevel=0.02)
        if t >= 7: crystal('hcr', 0.05, 0.22, M['quartz'], h, loc=(-0.15, 0, 0.25), rot=(0, -0.5, 0))
        if t >= 10: torus('hring', 0.2, 0.02, M['goldE'], h, loc=(-0.05, 0, 0.36), segs=24, rsegs=6)
    _turret_head(B, T, M, t, head)
    return B

def b_RAIL(t):
    B, T, M = new_b('RAIL', t)
    z = plinth(B, 0.5, 0.14, T, segs=8)
    cyl('tower', 0.24, 0.9, T['body'], B['root'], loc=(0, 0, z), r2=0.18, segs=16)
    for i in range(3): torus('tcoil%d' % i, 0.22 - i * 0.015, 0.025, T['glow2'], B['root'], loc=(0, 0, z + 0.25 + i * 0.22), segs=20, rsegs=6)
    buttresses(B, t, 0.32, 0.7, z, n=3, T=T)
    B['_hz'] = z + 0.92
    def head(h):
        rbox('rh', 0.3, 0.22, 0.18, T['trim'], h, loc=(0, 0, 0.0), bevel=0.05)
        for s in (1, -1): rbox('rail%d' % s, 0.75, 0.04, 0.05, T['dark'], h, loc=(0.36, s * 0.05, 0.08), bevel=0.012)
        cyl('rcore', 0.025, 0.72, T['glow2'], h, loc=(0.02, 0, 0.08), rot=(0, math.pi / 2, 0), segs=8, bevel=0)
        if t >= 7: crystal('rcr', 0.05, 0.2, M['quartz'], h, loc=(-0.1, 0, 0.16), rot=(0, -0.6, 0))
    _turret_head(B, T, M, t, head)
    if t >= 10: crown(B, t, z + 1.15, 0.5, T)
    return B

def b_MORTAR(t):
    B, T, M = new_b('MORTAR', t)
    z = plinth(B, 0.6, 0.12, T, segs=10)
    cyl('pit', 0.46, 0.16, T['body'], B['root'], loc=(0, 0, z), segs=24)
    for i in range(6):
        a = i / 6 * math.tau
        rbox('sand%d' % i, 0.2, 0.14, 0.14, M['leather'] if t < 4 else T['trim'], B['root'], loc=(math.cos(a) * 0.48, math.sin(a) * 0.48, z), rot=(0, 0, a))
    B['_hz'] = z + 0.16
    def head(h):
        sph('mbase', 0.24, T['trim'], h, loc=(0, 0, 0.05), scale=(1, 1, 0.6), segs=20)
        tube = empty('tube', h, (0, 0, 0.12), rot=(0, -0.75, 0))
        cyl('mtube', 0.13, 0.5, T['body'], tube, segs=18, r2=0.12)
        torus('mlip', 0.13, 0.03, T['glow'], tube, loc=(0, 0, 0.5), segs=20, rsegs=6)
        if t >= 7: crystal('mcr', 0.05, 0.18, M['quartz'], h, loc=(-0.2, 0, 0.1), rot=(0, -0.4, 0))
    _turret_head(B, T, M, t, head)
    buttresses(B, t, 0.5, 0.45, z, n=4, T=T)
    if t >= 10: crown(B, t, z + 0.7, 0.5, T)
    return B

def b_SAM(t):
    B, T, M = new_b('SAM', t)
    z = plinth(B, 0.55, 0.12, T, segs=8)
    cyl('mast', 0.16, 0.36, T['body'], B['root'], loc=(0, 0, z), segs=16)
    B['_hz'] = z + 0.38
    def head(h):
        rbox('pod', 0.34, 0.5, 0.26, T['trim'], h, loc=(0, 0, 0.0), rot=(0, -0.35, 0), bevel=0.06)
        for r in range(2):
            for c in range(3):
                cone('missile%d%d' % (r, c), 0.04, 0.12, T['glow'] if t >= 4 else M['amber'], h, loc=(0.18 + r * 0.04, -0.15 + c * 0.15, 0.1 + r * 0.1), rot=(0, math.pi / 2 - 0.35, 0), segs=8)
        sph('radar', 0.08, T['glow2'], h, loc=(-0.14, 0, 0.22))
    _turret_head(B, T, M, t, head)
    buttresses(B, t, 0.42, 0.5, z, n=4, T=T)
    if t >= 7: crown(B, t, z + 0.85, 0.45, T)
    return B

def b_LAB(t):
    B, T, M = new_b('LAB', t)
    z = plinth(B, 0.7, 0.12, T, segs=8)
    cyl('lab', 0.55, 0.4, T['body'], B['root'], loc=(0, 0, z), segs=24)
    sph('lab_dome', 0.52, M['glass'] if t >= 4 else T['trim'], B['root'], loc=(0, 0, z + 0.4), scale=(1, 1, 0.75), segs=28)
    sph('brain', 0.24, M['emer'] if t < 7 else M['quartz'], B['root'], loc=(0, 0, z + 0.5))
    holo = empty('holo', B['root'], (0, 0, z + 0.55)); B['anim'].append(holo)
    torus('holo_r', 0.36, 0.015, M['cyan'], holo, rot=(0.6, 0, 0), segs=32, rsegs=6)
    rbox('door', 0.12, 0.3, 0.3, T['dark'], B['root'], loc=(0.52, 0, z))
    buttresses(B, t, 0.6, 0.8, z, n=4, T=T)
    crown(B, t, z + 0.95, 0.6, T)
    return B

def b_PAD(t):
    B, T, M = new_b('PAD', t)
    z = plinth(B, 0.72, 0.1, T, segs=8)
    cyl('deck', 0.6, 0.06, T['trim'], B['root'], loc=(0, 0, z), segs=32)
    rg = empty('pad_ring', B['root'], (0, 0, z + 0.07)); B['anim'].append(rg)
    torus('glow_ring', 0.42, 0.03, T['glow2'], rg, segs=36, rsegs=6)
    for i in range(6):
        a = i / 6 * math.tau
        rbox('chev%d' % i, 0.12, 0.05, 0.02, T['glow'] if t >= 4 else M['amber'], rg, loc=(math.cos(a) * 0.3, math.sin(a) * 0.3, 0), rot=(0, 0, a), bevel=0.01)
    for i in range(4):
        a = i / 4 * math.tau + math.pi / 4
        cyl('pylon%d' % i, 0.07, 0.35 + 0.1 * (t >= 4), T['body'], B['root'], loc=(math.cos(a) * 0.62, math.sin(a) * 0.62, z), segs=12)
        sph('pyl_tip%d' % i, 0.06, T['glow2'], B['root'], loc=(math.cos(a) * 0.62, math.sin(a) * 0.62, z + 0.38 + 0.1 * (t >= 4)))
    if t >= 7: crown(B, t, z + 0.1, 0.4, T)
    return B

def b_DRONE_BAY(t):
    B, T, M = new_b('DRONE_BAY', t)
    z = plinth(B, 0.6, 0.12, T, segs=8)
    sph('bay', 0.46, T['body'], B['root'], loc=(0, 0, z), scale=(1, 1, 0.7), segs=24)
    rbox('bay_door', 0.1, 0.36, 0.26, T['dark'], B['root'], loc=(0.42, 0, z))
    cyl('bay_pad', 0.22, 0.05, T['trim'], B['root'], loc=(0, 0, z + 0.3), segs=20)
    dr = empty('drone', B['root'], (0, 0, z + 0.48)); B['anim'].append(dr)
    sph('drone_b', 0.1, T['trim'], dr, scale=(1.2, 1, 0.6))
    for i in range(4):
        a = i / 4 * math.tau + math.pi / 4
        torus('dr_rot%d' % i, 0.06, 0.012, T['glow2'], dr, loc=(math.cos(a) * 0.15, math.sin(a) * 0.15, 0.03), segs=16, rsegs=6)
    buttresses(B, t, 0.5, 0.5, z, n=4, T=T)
    crown(B, t, z + 0.6, 0.45, T)
    return B

def b_WALL(t):
    """Muralha por NÍVEL (1–10): cada nível fica visivelmente mais pesado.
    1–3 sucata rebitada + placas de base • 4–6 blindagem chanfrada + trilhos emissores duplos
    7–9 bastião de fortaleza com pilones gêmeos/triplos e nós Magitek • 10 bastião ápice dourado."""
    B, T, M = new_b('WALL', t)
    L = max(1, min(10, int(t)))
    Htop = (15 + 2.5 * (L - 1)) / 35.355 + 0.06          # topo do emissor ≈ altura da barreira no jogo
    # ---- base: placa aterrada que alarga a cada fase
    bw = 0.56 + 0.03 * L
    rbox('base', bw, bw, 0.07 + 0.01 * L, T['dark'], B['root'], bevel=0.02)
    zb = 0.07 + 0.01 * L
    if L >= 2:
        for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            cyl('bolt%d%d' % (sx, sy), 0.035, 0.03, M['steel'], B['root'], loc=(sx * bw * 0.38, sy * bw * 0.38, zb), segs=8, bevel=0.01)
    if L <= 3:
        # bloco de sucata rebitado
        hb = Htop - zb - 0.12
        rbox('block', 0.42, 0.42, hb, T['body'], B['root'], loc=(0, 0, zb), bevel=0.03)
        if L >= 2:
            for k, (dx, dy) in enumerate(((0.215, 0), (0, -0.215))):
                rbox('plate%d' % k, 0.03 if dx else 0.3, 0.3 if dx else 0.03, hb * 0.7, T['trim'], B['root'], loc=(dx, dy, zb + hb * 0.15), bevel=0.008)
        if L >= 3:
            torus('conduit', 0.25, 0.022, T['glow2'], B['root'], loc=(0, 0, zb + hb * 0.55), segs=24, rsegs=6)
        ztop = zb + hb
        cyl('cap', 0.17, 0.05, T['trim'], B['root'], loc=(0, 0, ztop), segs=12)
        sph('emitter', 0.08 + 0.01 * L, T['glow2'], B['root'], loc=(0, 0, ztop + 0.1))
    elif L <= 6:
        # blindagem chanfrada + trilhos emissores duplos
        hb = Htop - zb - 0.14
        rbox('skirt', 0.62 + 0.02 * L, 0.62 + 0.02 * L, 0.1, T['trim'], B['root'], loc=(0, 0, zb), bevel=0.03, taper=0.9)
        rbox('armor', 0.48 + 0.01 * L, 0.48 + 0.01 * L, hb - 0.1, T['body'], B['root'], loc=(0, 0, zb + 0.1), bevel=0.06, taper=0.86)
        for k, (dx, dy) in enumerate(((0.2, 0.2), (-0.2, -0.2)) if L < 6 else ((0.2, 0.2), (-0.2, -0.2), (0.2, -0.2))):
            cyl('rail%d' % k, 0.035, hb + 0.06, M['steel'], B['root'], loc=(dx, dy, zb + 0.06), segs=10)
            cyl('railg%d' % k, 0.02, hb * 0.8, T['glow2'], B['root'], loc=(dx * 1.12, dy * 1.12, zb + 0.12), segs=8, bevel=0.0)
        if L >= 5:
            for k in range(2): torus('band%d' % k, 0.3, 0.02, T['glow2'], B['root'], loc=(0, 0, zb + 0.2 + k * hb * 0.35), segs=28, rsegs=6)
        ztop = zb + hb
        cyl('cap', 0.22, 0.07, T['trim'], B['root'], loc=(0, 0, ztop - 0.02), segs=16, r2=0.17)
        sph('emitter', 0.11 + 0.008 * L, T['glow2'], B['root'], loc=(0, 0, ztop + 0.12))
    else:
        # bastião de fortaleza: torre afunilada, contrafortes e pilones gêmeos/triplos
        hb = Htop - zb - 0.12
        rbox('foot', 0.78, 0.78, 0.12, T['trim'], B['root'], loc=(0, 0, zb), bevel=0.035, taper=0.92)
        rbox('tower', 0.56, 0.56, hb - 0.12, T['body'], B['root'], loc=(0, 0, zb + 0.12), bevel=0.06, taper=0.72)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            rbox('butt%d' % k, 0.1, 0.22, hb * 0.55, T['dark'], B['root'], loc=(math.cos(a) * 0.32, math.sin(a) * 0.32, zb + 0.1), rot=(0, 0, a), bevel=0.02, taper=0.5)
        npy = 2 if L < 9 else 3
        for k in range(npy):
            a = -math.pi / 4 + (k - (npy - 1) / 2) * 1.15 + math.pi / 2
            x, y = math.cos(a) * 0.31, math.sin(a) * 0.31
            cyl('pylon%d' % k, 0.045, hb + 0.18, M['steel'] if L < 10 else M['gold'], B['root'], loc=(x, y, zb + 0.05), segs=10, r2=0.032)
            crystal('pnode%d' % k, 0.05, 0.16, T['glow'], B['root'], loc=(x, y, zb + hb + 0.2))
        if L >= 8:
            for k in range(6):
                a = k / 6 * math.tau
                sph('mnode%d' % k, 0.035, T['glow2'], B['root'], loc=(math.cos(a) * 0.3, math.sin(a) * 0.3, zb + hb * 0.45))
            torus('mring', 0.31, 0.018, T['trim'], B['root'], loc=(0, 0, zb + hb * 0.45), segs=32, rsegs=6)
        ztop = zb + hb
        cyl('capb', 0.26, 0.08, T['trim'], B['root'], loc=(0, 0, ztop - 0.03), segs=8, r2=0.2, rot=(0, 0, math.pi / 8))
        if L >= 10:
            torus('halo', 0.2, 0.02, M['goldE'], B['root'], loc=(0, 0, ztop + 0.24), segs=28, rsegs=6)
        sph('emitter', 0.13 + 0.006 * L, T['glow2'] if L < 10 else M['goldE'], B['root'], loc=(0, 0, ztop + 0.13))
        if L >= 7: crystal('wcr', 0.05, 0.2 + 0.03 * (L - 7), M['quartz'], B['root'], loc=(0, 0, ztop + 0.2))
    return B

def b_BASTION(t):
    B, T, M = new_b('BASTION', t)
    z = plinth(B, 1.4, 0.18, T, segs=8)
    cyl('court', 1.15, 0.08, T['trim'], B['root'], loc=(0, 0, z), segs=8, rot=(0, 0, math.pi / 8))
    cyl('obelisk_b', 0.36, 0.3, T['body'], B['root'], loc=(0, 0, z), segs=8, rot=(0, 0, math.pi / 8))
    rbox('obelisk', 0.36, 0.36, 1.05, T['body'], B['root'], loc=(0, 0, z + 0.3), taper=0.55)
    crystal('obelisk_tip', 0.16, 0.42, T['glow'] if t >= 7 else M['goldE'], B['root'], loc=(0, 0, z + 1.32))
    rg = empty('bast_halo', B['root'], (0, 0, z + 1.2)); B['anim'].append(rg)
    torus('bhalo', 0.42, 0.03, M['goldE'], rg, rot=(0.25, 0, 0), segs=36, rsegs=8)
    alc = []
    for i in range(3):
        a = i / 3 * math.tau - math.pi / 4
        x, y = math.cos(a) * 0.98, math.sin(a) * 0.98
        cyl('ped%d' % i, 0.26, 0.3, T['trim'], B['root'], loc=(x, y, z), segs=12)
        tube_arc('arch%d' % i, 0.34, 0.05, 0, math.pi, T['body'], B['root'], loc=(x, y, z + 0.3), rot=(0, 0, a + math.pi / 2), segs=14)
        alc.append([x / 1.4 * 1.0, y / 1.4 * 1.0, (0.3 + 0.12) * 1.0])
    B['alcoves'] = [[math.cos(i / 3 * math.tau - math.pi / 4) * 0.7, math.sin(i / 3 * math.tau - math.pi / 4) * 0.7, 0.3 + 0.06 * (t >= 4)] for i in range(3)]
    for i in range(4):
        a = i / 4 * math.tau + math.pi / 4
        cyl('brazier%d' % i, 0.1, 0.32, T['dark'], B['root'], loc=(math.cos(a) * 1.28, math.sin(a) * 1.28, z), segs=10)
        sph('flame%d' % i, 0.08, M['goldE'], B['root'], loc=(math.cos(a) * 1.28, math.sin(a) * 1.28, z + 0.36))
    if t >= 7:
        for i in range(6):
            a = i / 6 * math.tau
            crystal('bcr%d' % i, 0.07, 0.3, M['quartz'], B['root'], loc=(math.cos(a) * 1.2, math.sin(a) * 1.2, z), rot=(math.sin(a) * 0.3, -math.cos(a) * 0.3, 0))
    if t >= 10: crown(B, t, z + 1.5, 1.2, T)
    return B

def b_HANGAR(t):
    B, T, M = new_b('HANGAR', t)
    z = plinth(B, 1.42, 0.12, T, segs=4)
    # telhado arqueado: meia-casca cilíndrica ao longo de X
    cyl('vault', 0.95, 2.2, T['body'], B['root'], loc=(-1.1, 0, z - 0.25), rot=(0, math.pi / 2, 0), segs=28, bevel=0.03)
    for i in range(5):
        x = -0.9 + i * 0.45
        tube_arc('rib%d' % i, 0.97, 0.05, -0.27, math.pi + 0.27, T['trim'], B['root'], loc=(x, 0, z - 0.25), rot=(0, 0, math.pi / 2), segs=18)
    rbox('mouth', 0.1, 1.2, 0.72, T['dark'], B['root'], loc=(1.08, 0, z), bevel=0.05)
    cyl('vault_cap', 0.92, 0.06, M['glass'] if t >= 4 else T['trim'], B['root'], loc=(1.04, 0, z - 0.25), rot=(0, math.pi / 2, 0), segs=28)
    for s in (1, -1):
        cyl('tank%d' % s, 0.16, 0.42, T['glow2'] if t >= 4 else M['amber'], B['root'], loc=(0.9, s * 1.1, z), segs=16)
    bea = empty('beacon', B['root'], (0, 0, z + 0.78)); B['anim'].append(bea)
    rbox('beacon_m', 0.24, 0.06, 0.04, T['glow'], bea, bevel=0.015)
    if t >= 7:
        for i in range(4): crystal('hcr%d' % i, 0.07, 0.3, M['quartz'], B['root'], loc=(-1.0 + i * 0.6, 0.85 * (1 if i % 2 else -1), z), rot=(0.4 * (1 if i % 2 else -1), 0, 0))
    if t >= 10: crown(B, t, z + 0.85, 1.0, T)
    return B

def _dock(arch, t, glow_key, emblem):
    """Doca de herói: plataforma octogonal, arco de manutenção, braços de solda e holo-emblema."""
    B, T, M = new_b(arch, t)
    G = M[glow_key]
    z = plinth(B, 0.78, 0.12, T, segs=8)
    cyl('dock_deck', 0.62, 0.05, T['trim'], B['root'], loc=(0, 0, z), segs=32)
    torus('dock_lane', 0.5, 0.022, G, B['root'], loc=(0, 0, z + 0.055), segs=40, rsegs=6)
    # arco de manutenção atrás do herói
    piv = empty('arch_piv', B['root'], (-0.42, 0.0, z), rot=(0, 0, 0))
    tube_arc('dock_arch', 0.42, 0.05, 0.0, math.pi, T['body'], piv, rot=(math.pi / 2, 0, math.pi / 2), segs=18, rsegs=10)
    for s in (-1, 1):
        cyl('arch_leg%d' % (s > 0), 0.07, 0.12, T['dark'], B['root'], loc=(-0.42, s * 0.42, z), segs=12)
        # braços articulados de solda
        arm = empty('weld%d' % (s > 0), B['root'], (-0.2, s * 0.5, z + 0.05), rot=(0, 0, -s * 0.6))
        cyl('weld_b%d' % (s > 0), 0.035, 0.34, T['trim'], arm, rot=(0, 0.9, 0), segs=10)
        sph('weld_t%d' % (s > 0), 0.04, G, arm, loc=(0.27, 0, 0.22))
    # emblema holográfico girando no topo do arco
    rg = empty('dock_holo', B['root'], (-0.42, 0, z + 0.62)); B['anim'].append(rg)
    if emblem == 'blade':
        for i in range(3): rbox('em%d' % i, 0.04, 0.2, 0.02, G, rg, rot=(0, 0, i / 3 * math.pi), bevel=0.008)
    elif emblem == 'star':
        for i in range(4): crystal('em%d' % i, 0.03, 0.12, G, rg, rot=(math.pi / 2, 0, i / 4 * math.tau))
    else:
        torus('em_ring', 0.1, 0.018, G, rg, segs=24, rsegs=6); sph('em_core', 0.04, G, rg)
    for i in range(4):
        a = i / 4 * math.tau + math.pi / 4
        rbox('dock_pyl%d' % i, 0.1, 0.1, 0.16 + 0.06 * (t >= 4), T['body'], B['root'], loc=(math.cos(a) * 0.64, math.sin(a) * 0.64, z), bevel=0.02)
        sph('dock_lamp%d' % i, 0.04, G, B['root'], loc=(math.cos(a) * 0.64, math.sin(a) * 0.64, z + 0.2 + 0.06 * (t >= 4)))
    buttresses(B, t, 0.6, 0.45, z, n=4, T=T)
    if t >= 7: crown(B, t, z + 0.8, 0.5, T)
    return B

def b_DOCK_KAEL(t): return _dock('DOCK_KAEL', t, 'cyan', 'blade')
def b_DOCK_VALERIA(t): return _dock('DOCK_VALERIA', t, 'goldE', 'star')
def b_DOCK_LYR(t): return _dock('DOCK_LYR', t, 'emer', 'ring')

BUILD_BUILDERS = {'CORE': b_CORE, 'RIG': b_RIG, 'RECYCLER': b_RECYCLER, 'SERVER': b_SERVER, 'TANK': b_TANK, 'TURRET': b_TURRET, 'RAIL': b_RAIL,
                  'MORTAR': b_MORTAR, 'SAM': b_SAM, 'LAB': b_LAB, 'PAD': b_PAD, 'DRONE_BAY': b_DRONE_BAY, 'WALL': b_WALL, 'BASTION': b_BASTION, 'HANGAR': b_HANGAR,
                  'DOCK_KAEL': b_DOCK_KAEL, 'DOCK_VALERIA': b_DOCK_VALERIA, 'DOCK_LYR': b_DOCK_LYR}

def build_building(arch, t, detail=True):
    B = BUILD_BUILDERS[arch](t)
    if detail: B['details'] = detail_pass(B['root'], t, unit=False, mats=tier_mats(t))
    return B
