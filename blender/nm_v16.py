# =============================================================================
# NECROMÁQUINA 1.16 — últimos modelos que ainda dependiam do desenho clássico
#   ENCLAVE0 : Torre do Enclave danificada (Nv. 0, antes de reconstruir)  — pegada 3×3
#   DEBRIS   : destroços do mapa — tier 1 = Ruptura (pedra + cristal violeta),
#              tier 2 = Sucata de Inquisidores (blindagem vermelha retorcida)    — pegada ~1,4
# Carregar DEPOIS de nm_buildings.py, nm_v14.py e nm_v15.py.
# =============================================================================
import math, random

BUILD_SIZE['ENCLAVE0'] = 3.0
BUILD_SIZE['DEBRIS'] = 1.4


def b_ENCLAVE0(t):
    """Relé de sucata em curto: bunker rachado, mastro tombado, antena caída no chão, faísca âmbar."""
    B, _, M = new_b('ENCLAVE0', 1)
    T = tier_mats(1)
    z = plinth(B, 1.3, 0.12, T, segs=8)
    cyl('bunker', 1.02, 0.42, M['rust'], B['root'], loc=(0, 0, z), r2=0.9, segs=8, bevel=0.04, rot=(0, 0, math.pi / 8))
    for i in range(8):
        if i in (2, 5): continue                                   # placas arrancadas
        a = i / 8 * math.tau
        rbox('bplate%d' % i, 0.6, 0.06, 0.3 - 0.08 * (i % 2), M['bronze'] if i % 3 else M['dark'], B['root'],
             loc=(math.cos(a) * 0.95, math.sin(a) * 0.95, z + 0.04), rot=(0.12 * (i % 2), 0, a + math.pi / 2), taper=0.9, bevel=0.015)
    zt = z + 0.42
    for i in range(4):                                             # tocos do mastro de treliça
        a = i / 4 * math.tau + math.pi / 4
        cyl('stub%d' % i, 0.035, 0.32 + 0.12 * (i % 2), M['rust'], B['root'], loc=(math.cos(a) * 0.26, math.sin(a) * 0.26, zt), segs=6)
    mast = empty('mast', B['root'], (0.15, 0.1, zt + 0.25), rot=(0, 1.15, 0.35))   # mastro tombado
    for i in range(3):
        a = i / 3 * math.tau
        cyl('mleg%d' % i, 0.03, 1.05, M['rust'], mast, loc=(math.cos(a) * 0.12, math.sin(a) * 0.12, 0), segs=6)
    for k in range(3):
        torus('mbr%d' % k, 0.13, 0.016, M['bronze'], mast, loc=(0, 0, 0.25 + k * 0.3), segs=3, rsegs=4)
    dish = empty('dish', B['root'], (-0.65, 0.75, 0.2), rot=(2.3, 0.3, 0.6))      # antena caída
    cyl('dish_shell', 0.08, 0.15, M['steel'], dish, r2=0.42, segs=24)
    torus('dish_rim', 0.42, 0.03, M['dark'], dish, loc=(0, 0, 0.15), segs=24, rsegs=4)
    for i in range(9):
        a = i / 9 * math.tau + 0.4
        rbox('scrap%d' % i, 0.2, 0.12, 0.08 + 0.05 * (i % 3), (M['rust'], M['dark'], M['bronze'])[i % 3], B['root'],
             loc=(math.cos(a) * 1.18, math.sin(a) * 1.18, 0.12), rot=(0.2 * (i % 2), 0.1, a + 0.4), bevel=0.02)
    cyl('cable', 0.022, 0.9, M['black'], B['root'], loc=(0.2, 0.0, zt + 0.05), rot=(0.4, 1.25, -0.5), segs=6)
    torus('coil', 0.17, 0.035, M['bronze'], B['root'], loc=(0, 0, zt + 0.05), segs=16, rsegs=6)
    sph('spark', 0.07, M['amber'], B['root'], loc=(0.05, 0.02, zt + 0.42))
    B['core'] = [0.05, 0.02, zt + 0.42]
    return B


def b_DEBRIS(t):
    """t=1 Ruptura (pedra escura rachada + cristais violeta); t=2 Sucata de Inquisidores (blindagem vermelha)."""
    rift = int(t) <= 1
    B, _, M = new_b('DEBRIS', 1 if rift else 2)
    rnd = random.Random(7 if rift else 11)
    if rift:
        for i in range(7):
            a = rnd.random() * math.tau; r = 0.12 + rnd.random() * 0.42; w = 0.2 + rnd.random() * 0.22
            rbox('slab%d' % i, w, w * (0.7 + rnd.random() * 0.5), 0.12 + rnd.random() * 0.22, (M['dark'], M['black'], M['gun'])[i % 3], B['root'],
                 loc=(math.cos(a) * r, math.sin(a) * r, 0), rot=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.random() * 3), taper=0.75, bevel=0.03)
        for i in range(5):
            a = i / 5 * math.tau + 0.3
            crystal('cr%d' % i, 0.05 + 0.02 * (i % 2), 0.22 + 0.14 * (i % 3), M['quartz'] if i % 2 else M['violet'], B['root'],
                    loc=(math.cos(a) * 0.2, math.sin(a) * 0.2, 0.05), rot=(math.sin(a) * 0.5, -math.cos(a) * 0.5, 0), sides=5)
        sph('glow', 0.06, M['magenta'], B['root'], loc=(0, 0, 0.12))
    else:
        hull = empty('hull', B['root'], (0, 0, 0.12), rot=(0.25, -0.35, 0.5))
        rbox('hullA', 0.62, 0.42, 0.26, M['red'], hull, taper=0.8, bevel=0.04)
        rbox('hullB', 0.42, 0.3, 0.16, M['dark'], hull, loc=(0.05, 0, 0.26), taper=0.7, bevel=0.03)
        cyl('barrel', 0.05, 0.5, M['gun'], hull, loc=(0.25, 0, 0.3), rot=(0, 1.4, 0), segs=8)
        for i in range(6):
            a = rnd.random() * math.tau; r = 0.35 + rnd.random() * 0.25
            rbox('plate%d' % i, 0.22, 0.05, 0.18, (M['red'], M['rust'], M['steel'])[i % 3], B['root'],
                 loc=(math.cos(a) * r, math.sin(a) * r, 0.03), rot=(rnd.uniform(0.4, 1.2), rnd.uniform(-0.4, 0.4), rnd.random() * 3), bevel=0.01)
        sph('eye', 0.05, M['red'], B['root'], loc=(0.18, -0.1, 0.4))
    B['core'] = [0, 0, 0.2]
    return B


BUILD_BUILDERS['ENCLAVE0'] = b_ENCLAVE0
BUILD_BUILDERS['DEBRIS'] = b_DEBRIS

_bb_v15 = globals().get('_bb_v15') or build_building
def build_building(arch, t, detail=True):
    if arch not in ('ENCLAVE0', 'DEBRIS'): return _bb_v15(arch, t, detail)
    B = BUILD_BUILDERS[arch](t)
    if detail and arch == 'ENCLAVE0': B['details'] = detail_pass(B['root'], 1, unit=False, mats=tier_mats(1))
    return B
