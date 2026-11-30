# =============================================================================
# NECROMÁQUINA 1.14 — Núcleo de Comando 6×6 (novo modelo) + Torre de Interferência (4 níveis)
# Carregar DEPOIS de nm_buildings.py (sobrescreve b_CORE e registra JAMMER).
# =============================================================================
import math

BUILD_SIZE['CORE'] = 6.0
CORE_SCALE = 1.5                               # modelo desenhado para 4×4, ampliado para ocupar 6×6
BUILD_SIZE['JAMMER'] = 1.3
JAM_TIER = {1: 1, 2: 4, 3: 7, 4: 10}          # nível da torre → paleta do tier visual

# ------------------------------------------------------------- Núcleo 6×6
def _b_CORE4(t):
    """Cidadela do Núcleo: plataforma octogonal em degraus, 8 contrafortes, 4 torres anexas,
    tambor central com janelas de Éter, cúpula e orbe com anéis (animados).
    Lv1 sucata/bronze • Lv4 aço + Éter ciano • Lv7 quartzo abissal • Lv10 coroa dourada."""
    B, T, M = new_b('CORE', t)
    z = plinth(B, 1.92, 0.16, T, segs=8)
    z = plinth(B, 1.66, 0.12, T, segs=8, z=z)
    # piso de placas + 8 contrafortes inclinados
    cyl('deck', 1.5, 0.05, T['trim'], B['root'], loc=(0, 0, z), segs=8, rot=(0, 0, math.pi / 8))
    zd = z + 0.05
    for i in range(8):
        a = i / 8 * math.tau + math.pi / 8
        rbox('pylon%d' % i, 0.26, 0.2, 0.95, T['body'], B['root'], loc=(math.cos(a) * 1.28, math.sin(a) * 1.28, zd), rot=(0, 0, a), taper=0.55, bevel=0.03)
        rbox('pstrip%d' % i, 0.04, 0.05, 0.6, T['glow2'], B['root'], loc=(math.cos(a) * 1.4, math.sin(a) * 1.4, zd + 0.12), rot=(0, 0, a), bevel=0.0)
    # 4 torres anexas nas diagonais (silhueta)
    for i in range(4):
        a = i / 4 * math.tau + math.pi / 4
        x, y = math.cos(a) * 1.18, math.sin(a) * 1.18
        cyl('annex%d' % i, 0.26, 1.15, T['body'], B['root'], loc=(x, y, zd), r2=0.2, segs=12, bevel=0.03)
        cyl('acap%d' % i, 0.24, 0.08, T['trim'], B['root'], loc=(x, y, zd + 1.15), segs=12, r2=0.14)
        cyl('amast%d' % i, 0.035, 0.42, M['steel'], B['root'], loc=(x, y, zd + 1.23), segs=8)
        sph('alight%d' % i, 0.07, T['glow'], B['root'], loc=(x, y, zd + 1.68))
        torus('aband%d' % i, 0.25, 0.022, T['glow2'], B['root'], loc=(x, y, zd + 0.62), segs=20, rsegs=6)
    # tambor central
    cyl('drum', 1.02, 0.95, T['body'], B['root'], loc=(0, 0, zd), r2=0.9, segs=32, bevel=0.06)
    for i in range(12):
        a = i / 12 * math.tau
        rbox('rib%d' % i, 0.12, 0.09, 0.9, T['trim'], B['root'], loc=(math.cos(a) * 0.98, math.sin(a) * 0.98, zd), rot=(0, 0, a), taper=0.82)
        if i % 2 == 0:
            rbox('win%d' % i, 0.05, 0.16, 0.24, T['glow'], B['root'], loc=(math.cos(a + math.pi / 12) * 0.97, math.sin(a + math.pi / 12) * 0.97, zd + 0.45), rot=(0, 0, a + math.pi / 12), bevel=0.0)
    torus('drum_band', 0.97, 0.035, T['glow2'], B['root'], loc=(0, 0, zd + 0.3), segs=48, rsegs=8)
    z2 = zd + 0.95
    cyl('collar', 0.96, 0.1, T['trim'], B['root'], loc=(0, 0, z2), segs=32, r2=0.82)
    cyl('upper', 0.72, 0.42, T['body'], B['root'], loc=(0, 0, z2 + 0.1), r2=0.62, segs=28, bevel=0.05)
    sph('dome', 0.66, T['body'], B['root'], loc=(0, 0, z2 + 0.52), scale=(1, 1, 0.55), segs=32, rings=16)
    for i in range(6):
        a = i / 6 * math.tau
        rbox('dfin%d' % i, 0.06, 0.24, 0.32, T['trim'], B['root'], loc=(math.cos(a) * 0.58, math.sin(a) * 0.58, z2 + 0.5), rot=(0, 0, a), taper=0.5)
    # orbe + anéis
    orb_z = z2 + 1.22 + 0.08 * (t >= 7)
    cyl('neck', 0.22, 0.36, T['trim'], B['root'], loc=(0, 0, z2 + 0.78), segs=16, r2=0.14)
    sph('orb', 0.3, T['glow'] if t < 10 else M['goldE'], B['root'], loc=(0, 0, orb_z))
    rg = empty('orb_ring', B['root'], (0, 0, orb_z)); B['anim'].append(rg)
    torus('ring_a', 0.5, 0.032, T['glow2'] if t < 7 else M['magenta'], rg, rot=(0.5, 0, 0), segs=40, rsegs=8)
    torus('ring_b', 0.46, 0.026, M['goldE'] if t >= 4 else M['amber'], rg, rot=(-0.4, 0.5, 0), segs=40, rsegs=8)
    B['core'] = [0, 0, orb_z]
    buttresses(B, t, 1.22, 0.95, zd, n=8, T=T, start=0.0)
    coils(B, t, 1.08, zd + 0.62, n=2, T=T)
    if t >= 7: crown(B, t, orb_z + 0.2, 1.3, T)
    return B

# ------------------------------------------------------- Torre de Interferência
def _jam1(B, T, M):
    """Nv.1 Relé de Estática de Sucata: tripé enferrujado, bobinas de cobre, emissor âmbar-ciano."""
    for i in range(3):
        a = i / 3 * math.tau + math.pi / 6
        x, y = math.cos(a) * 0.34, math.sin(a) * 0.34
        rbox('foot%d' % i, 0.14, 0.14, 0.04, T['dark'], B['root'], loc=(x * 1.35, y * 1.35, 0), bevel=0.01)
        cyl('leg%d' % i, 0.035, 0.62, T['body'], B['root'], loc=(x * 1.32, y * 1.32, 0.02), rot=(math.sin(a) * 0.42, -math.cos(a) * 0.42, 0), segs=8)
        for k in range(4):
            torus('lcoil%d_%d' % (i, k), 0.05, 0.014, M['bronze'], B['root'], loc=(x * (1.22 - k * 0.06), y * (1.22 - k * 0.06), 0.14 + k * 0.05), rot=(math.sin(a) * 0.42, -math.cos(a) * 0.42, 0), segs=12, rsegs=5)
    rbox('deck', 0.5, 0.5, 0.12, T['body'], B['root'], loc=(0, 0, 0.56), bevel=0.03)
    rbox('deck_trim', 0.54, 0.54, 0.03, T['trim'], B['root'], loc=(0, 0, 0.66), bevel=0.01)
    for i in range(3):
        a = i / 3 * math.tau
        x, y = math.cos(a) * 0.13, math.sin(a) * 0.13
        cyl('stack%d' % i, 0.07, 0.34, T['dark'], B['root'], loc=(x, y, 0.69), segs=10)
        for k in range(5):
            torus('scoil%d_%d' % (i, k), 0.085, 0.022, M['bronze'], B['root'], loc=(x, y, 0.73 + k * 0.06), segs=14, rsegs=6)
    for k, (gx, gy) in enumerate(((0.27, -0.1), (0.27, 0.1))):
        cyl('gear%d' % k, 0.08 - 0.02 * k, 0.03, M['steel'], B['root'], loc=(gx, gy, 0.62 + 0.06 * k), rot=(0, math.pi / 2, 0), segs=12)
    cyl('mast', 0.025, 0.28, M['steel'], B['root'], loc=(0, 0, 1.0), segs=8)
    sph('emit', 0.06, M['cyan'], B['root'], loc=(0, 0, 1.31))
    sph('spark', 0.035, M['amber'], B['root'], loc=(0.05, 0.03, 1.38))
    B['core'] = [0, 0, 1.31]

def _jam2(B, T, M):
    """Nv.2 Emissor Magitek Blindado: base octogonal rebitada, tubos, nós de Éter e anéis duplos girando."""
    z = plinth(B, 0.6, 0.14, T, segs=8)
    for i in range(4):
        a = i / 4 * math.tau + math.pi / 4
        piv = empty('pipe%d' % i, B['root'], (math.cos(a) * 0.48, math.sin(a) * 0.48, 0.05), rot=(0, 0, a))
        tube_arc('parc%d' % i, 0.16, 0.025, 0.0, math.pi * 0.9, M['olive'], piv, loc=(0, 0, 0.16), rot=(math.pi / 2, 0, 0), segs=12, rsegs=6)
    cyl('body', 0.4, 0.5, T['body'], B['root'], loc=(0, 0, z), r2=0.3, segs=8, bevel=0.03, rot=(0, 0, math.pi / 8))
    for i in range(8):
        a = i / 8 * math.tau
        sph('rivet%d' % i, 0.025, M['steel'], B['root'], loc=(math.cos(a) * 0.37, math.sin(a) * 0.37, z + 0.08))
    zb = z + 0.5
    cyl('band', 0.32, 0.18, T['trim'], B['root'], loc=(0, 0, zb), segs=8, bevel=0.02, rot=(0, 0, math.pi / 8))
    for i in range(5):
        a = i / 5 * math.tau
        sph('node%d' % i, 0.05, M['cyan'], B['root'], loc=(math.cos(a) * 0.33, math.sin(a) * 0.33, zb + 0.09))
    cyl('drum', 0.24, 0.3, T['body'], B['root'], loc=(0, 0, zb + 0.18), segs=16, r2=0.2)
    torus('ether', 0.2, 0.03, M['cyan'], B['root'], loc=(0, 0, zb + 0.32), segs=24, rsegs=6)
    rg = empty('rings', B['root'], (0, 0, zb + 0.42)); B['anim'].append(rg)
    torus('ring_a', 0.36, 0.03, M['steel'], rg, rot=(0.0, 0.0, 0), segs=36, rsegs=8)
    torus('ring_b', 0.3, 0.026, M['steel'], rg, loc=(0, 0, 0.1), rot=(0.12, 0.0, 0), segs=36, rsegs=8)
    for k in range(2):
        rbox('strut%d' % k, 0.04, 0.04, 0.22, T['trim'], rg, loc=((-1) ** k * 0.33, 0, -0.08))
    cyl('cap', 0.12, 0.12, T['trim'], B['root'], loc=(0, 0, zb + 0.48), segs=12, r2=0.08)
    sph('emit', 0.08, M['cyan'], B['root'], loc=(0, 0, zb + 0.66))
    crystal('flame', 0.05, 0.16, M['cyan'], B['root'], loc=(0, 0, zb + 0.66))
    B['core'] = [0, 0, zb + 0.66]

def _jam3(B, T, M):
    """Nv.3 Ressonador de Quartzo Abissal: contrafortes de obsidiana, torre de pedra rachada em violeta,
    giroscópios triplos e coroa de cristais com ondas concêntricas."""
    z = plinth(B, 0.66, 0.12, T, segs=8)
    for i in range(7):
        a = i / 7 * math.tau
        crystal('obs%d' % i, 0.09 + 0.02 * (i % 2), 0.55 + 0.15 * (i % 3), M['black'], B['root'], loc=(math.cos(a) * 0.5, math.sin(a) * 0.5, 0.05), rot=(math.sin(a) * 0.25, -math.cos(a) * 0.25, 0), sides=5)
    rbox('tower', 0.44, 0.44, 0.95, M['gun'], B['root'], loc=(0, 0, z), taper=0.72, bevel=0.04)
    for k in range(3):
        rbox('crack%d' % k, 0.03, 0.03, 0.5, M['quartz'], B['root'], loc=(0.2 - k * 0.12, -0.2 + k * 0.03, z + 0.15), rot=(0.2 * (k - 1), 0.1, 0), bevel=0.0)
    zg = z + 0.55
    for i in range(3):
        a = i / 3 * math.tau - math.pi / 4
        x, y = math.cos(a) * 0.26, math.sin(a) * 0.26
        g = empty('gyro%d' % i, B['root'], (x, y, zg), rot=(0, 0, a)); B['anim'].append(g)
        torus('gy%d' % i, 0.11, 0.025, M['steel'], g, rot=(0, math.pi / 2, 0), segs=24, rsegs=6)
        sph('gyc%d' % i, 0.04, M['quartz'], g)
    ztop = z + 0.95
    cyl('crownbase', 0.24, 0.1, M['gun'], B['root'], loc=(0, 0, ztop), segs=8, r2=0.28)
    for i in range(5):
        a = i / 5 * math.tau
        crystal('tooth%d' % i, 0.07, 0.3, M['black'], B['root'], loc=(math.cos(a) * 0.22, math.sin(a) * 0.22, ztop + 0.05), rot=(math.sin(a) * 0.2, -math.cos(a) * 0.2, 0), sides=4)
    crystal('qmain', 0.11, 0.48, M['quartz'], B['root'], loc=(0, 0, ztop + 0.08))
    for i in range(3):
        a = i / 3 * math.tau + 0.4
        crystal('qside%d' % i, 0.06, 0.26, M['quartz'], B['root'], loc=(math.cos(a) * 0.1, math.sin(a) * 0.1, ztop + 0.06), rot=(math.sin(a) * 0.35, -math.cos(a) * 0.35, 0))
    w = empty('waves', B['root'], (0, 0, ztop + 0.42)); B['anim'].append(w)
    for k, R in enumerate((0.3, 0.45, 0.6)):
        torus('wave%d' % k, R, 0.012, M['quartz'], w, segs=40, rsegs=4)
    B['core'] = [0, 0, ztop + 0.3]

def _jam4(B, T, M):
    """Nv.4 Pináculo de Estase do Deus-Máquina: base blindada em degraus com placas douradas, colunas,
    halo no meio, taça com núcleo de Luz-Líquida e dois anéis de titânio dourado flutuando."""
    z = plinth(B, 0.7, 0.12, T, segs=8)
    z = plinth(B, 0.6, 0.1, T, segs=8, z=z)
    for i in range(8):
        a = i / 8 * math.tau + math.pi / 8
        rbox('plate%d' % i, 0.22, 0.08, 0.34, M['gold'], B['root'], loc=(math.cos(a) * 0.56, math.sin(a) * 0.56, 0.02), rot=(0, 0, a + math.pi / 2), taper=0.7, bevel=0.02)
    cyl('body', 0.44, 0.9, M['gun'], B['root'], loc=(0, 0, z), r2=0.26, segs=8, rot=(0, 0, math.pi / 8), bevel=0.03)
    for i in range(6):
        a = i / 6 * math.tau
        cyl('col%d' % i, 0.04, 0.9, M['gold'], B['root'], loc=(math.cos(a) * 0.36, math.sin(a) * 0.36, z), rot=(math.sin(a) * 0.11, -math.cos(a) * 0.11, 0), segs=8)
    zm = z + 0.5
    torus('mid_halo', 0.42, 0.025, M['goldE'], B['root'], loc=(0, 0, zm), segs=40, rsegs=6)
    sph('mid_node', 0.05, M['goldE'], B['root'], loc=(0.3, -0.22, zm - 0.02))
    zt = z + 0.9
    cyl('cup', 0.24, 0.2, M['gold'], B['root'], loc=(0, 0, zt), r2=0.34, segs=12, bevel=0.02)
    for i in range(6):
        a = i / 6 * math.tau
        rbox('claw%d' % i, 0.07, 0.05, 0.2, M['gold'], B['root'], loc=(math.cos(a) * 0.3, math.sin(a) * 0.3, zt + 0.16), rot=(math.sin(a) * -0.3, math.cos(a) * 0.3, a), taper=0.5)
    sph('core', 0.17, M['magenta'], B['root'], loc=(0, 0, zt + 0.32))
    sph('core_in', 0.1, M['cyan'], B['root'], loc=(0, 0, zt + 0.32))
    rg = empty('halo_rings', B['root'], (0, 0, zt + 0.5)); B['anim'].append(rg)
    torus('gring_a', 0.42, 0.035, M['gold'], rg, rot=(0.55, 0.0, 0), segs=48, rsegs=8)
    torus('gring_b', 0.38, 0.03, M['goldE'], rg, rot=(-0.45, 0.4, 0), segs=48, rsegs=8)
    B['core'] = [0, 0, zt + 0.32]

def b_JAMMER(t):
    L = max(1, min(4, int(t)))
    B, _, M = new_b('JAMMER', t)
    T = tier_mats(JAM_TIER[L])
    (_jam1, _jam2, _jam3, _jam4)[L - 1](B, T, M)
    return B

def b_CORE(t):
    B = _b_CORE4(t)
    B['root'].scale = (CORE_SCALE, CORE_SCALE, CORE_SCALE)
    B['core'] = [c * CORE_SCALE for c in B['core']]
    return B

BUILD_BUILDERS['CORE'] = b_CORE
BUILD_BUILDERS['JAMMER'] = b_JAMMER

# guarda o build_building original de nm_buildings (recarregar este arquivo não empilha wrappers)
_bb_orig = globals().get('_bb_orig') or build_building
def build_building(arch, t, detail=True):
    if arch != 'JAMMER': return _bb_orig(arch, t, detail)
    B = BUILD_BUILDERS[arch](t)
    tt = JAM_TIER[max(1, min(4, int(t)))]
    if detail: B['details'] = detail_pass(B['root'], tt, unit=False, mats=tier_mats(tt))
    return B
