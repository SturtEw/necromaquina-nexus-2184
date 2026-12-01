# =============================================================================
# NECROMÁQUINA 1.15 — Torre de Transmissão do Enclave (6 níveis, pegada 3×3)
# Carregar DEPOIS de nm_buildings.py e nm_v14.py (registra ENCLAVE).
# =============================================================================
import math

BUILD_SIZE['ENCLAVE'] = 3.0
ENC_TIER = {1: 1, 2: 3, 3: 5, 4: 7, 5: 9, 6: 10}   # nível da torre → paleta do tier visual


def _dish(B, name, parent, loc, yaw, tilt, R, mat, horn, out=0.42):
    """Antena parabólica num braço para fora da torre: suporte + concha funda + aro + corneta brilhante."""
    piv = empty(name, parent, loc, rot=(0, 0, yaw))
    rbox(name + '_boom', out + 0.06, 0.07, 0.07, MATS_B['steel'], piv, loc=(out / 2, 0, -0.035), bevel=0.01)
    cyl(name + '_joint', 0.07, 0.1, MATS_B['dark'], piv, loc=(out, 0, -0.05), segs=10)
    arm = empty(name + '_tilt', piv, (out, 0, 0), rot=(0, tilt, 0))
    cyl(name + '_shell', R * 0.2, R * 0.45, mat, arm, loc=(0, 0, 0), r2=R, segs=28, bevel=0.0)
    cyl(name + '_face', R * 0.86, R * 0.02, MATS_B['dark'], arm, loc=(0, 0, R * 0.4), segs=28, bevel=0.0)
    torus(name + '_rim', R, R * 0.07, MATS_B['steel'], arm, loc=(0, 0, R * 0.45), segs=28, rsegs=5)
    for k in range(3):
        a = k / 3 * math.tau
        cyl(name + '_rib%d' % k, R * 0.025, R * 0.75, MATS_B['steel'], arm, loc=(math.cos(a) * R * 0.85, math.sin(a) * R * 0.85, R * 0.45),
            rot=(-math.sin(a) * 1.0, math.cos(a) * 1.0, 0), segs=6)
    sph(name + '_horn', R * 0.13, horn, arm, loc=(0, 0, R * 0.95))
    return piv


def _bunker(B, T, M, r, h, plate_mat, n=8, z=0.0):
    """Base blindada octogonal com placas e rebites."""
    cyl('bunker', r, h, T['body'], B['root'], loc=(0, 0, z), r2=r * 0.86, segs=8, bevel=0.04, rot=(0, 0, math.pi / 8))
    for i in range(n):
        a = i / n * math.tau
        rbox('bplate%d' % i, r * 0.62, 0.06, h * 0.7, plate_mat, B['root'], loc=(math.cos(a) * r * 0.93, math.sin(a) * r * 0.93, z + h * 0.1),
             rot=(0, 0, a + math.pi / 2), taper=0.9, bevel=0.015)
        sph('brivet%d' % i, 0.035, M['steel'], B['root'], loc=(math.cos(a) * r * 0.97, math.sin(a) * r * 0.97, z + h * 0.88))
    return z + h


def _beacon(B, M, z, col, col2, R=0.12):
    sph('beacon', R, col, B['root'], loc=(0, 0, z))
    torus('beacon_ring', R * 1.6, R * 0.18, col2, B['root'], loc=(0, 0, z - R * 0.3), segs=24, rsegs=5)
    B['core'] = [0, 0, z]


# ---------------------------------------------------------------- Nv.1
def _enc1(B, T, M):
    """Relé de Sucata Reconstruído: bunker de ferro e cobre, mastro de treliça, uma antena, sinal âmbar-ciano."""
    z = plinth(B, 1.32, 0.14, T, segs=8)
    z = _bunker(B, T, M, 1.05, 0.55, M['bronze'], z=z)
    for i in range(10):
        a = i / 10 * math.tau + 0.2
        rbox('scrap%d' % i, 0.22, 0.14, 0.1 + 0.05 * (i % 3), (M['rust'], M['dark'], M['bronze'])[i % 3], B['root'],
             loc=(math.cos(a) * 1.22, math.sin(a) * 1.22, 0.14), rot=(0, 0, a + 0.3 * (i % 2)), bevel=0.02)
    rbox('hatch', 0.34, 0.06, 0.32, M['steel'], B['root'], loc=(0.62, -0.62, 0.2), rot=(0, 0, math.pi / 4), bevel=0.02)
    for i in range(4):
        a = i / 4 * math.tau + math.pi / 4
        cyl('mleg%d' % i, 0.035, 1.25, M['rust'], B['root'], loc=(math.cos(a) * 0.26, math.sin(a) * 0.26, z), rot=(-math.sin(a) * 0.17, math.cos(a) * 0.17, 0), segs=6)
    for k in range(4):
        torus('mbrace%d' % k, 0.24 - k * 0.045, 0.018, M['bronze'], B['root'], loc=(0, 0, z + 0.22 + k * 0.27), segs=4, rsegs=4, rot=(0, 0, math.pi / 4))
    for k in range(3):
        torus('ccoil%d' % k, 0.16, 0.03, M['bronze'], B['root'], loc=(0, 0, z + 0.1 + k * 0.07), segs=18, rsegs=6)
    zt = z + 1.22
    _dish(B, 'dish', B['root'], (0, 0, zt - 0.3), -math.pi * 0.06, 0.9, 0.4, M['bronze'], M['amber'], out=0.32)
    cyl('mtop', 0.03, 0.42, M['steel'], B['root'], loc=(0, 0, zt), segs=8)
    _beacon(B, M, zt + 0.46, M['amber'], M['cyan'], R=0.1)


# ---------------------------------------------------------------- Nv.2
def _enc2(B, T, M):
    """Torre de Transmissão Blindada: placas de chumbo-aço, duas antenas, bobinas de Éter ciano."""
    z = plinth(B, 1.36, 0.16, T, segs=8)
    z = _bunker(B, T, M, 1.1, 0.6, M['steel'], z=z)
    for i in range(4):
        a = i / 4 * math.tau + math.pi / 4
        rbox('pylon%d' % i, 0.2, 0.2, 0.5, M['dark'], B['root'], loc=(math.cos(a) * 0.98, math.sin(a) * 0.98, 0.16), taper=0.7, bevel=0.03)
        sph('plamp%d' % i, 0.05, M['cyan'], B['root'], loc=(math.cos(a) * 0.98, math.sin(a) * 0.98, 0.7))
    rbox('tower', 0.58, 0.58, 1.3, M['gun'], B['root'], loc=(0, 0, z), taper=0.62, bevel=0.04)
    for k in range(3):
        rbox('lead%d' % k, 0.62 - k * 0.09, 0.62 - k * 0.09, 0.08, M['steel'], B['root'], loc=(0, 0, z + 0.25 + k * 0.38), bevel=0.02)
    for k in range(3):
        torus('ecoil%d' % k, 0.34 - k * 0.04, 0.035, M['cyan'], B['root'], loc=(0, 0, z + 0.14 + k * 0.4), segs=28, rsegs=6)
    zt = z + 1.3
    _dish(B, 'dishA', B['root'], (0, 0, zt - 0.55), -math.pi * 0.06, 1.0, 0.4, M['steel'], M['cyan'], out=0.5)
    _dish(B, 'dishB', B['root'], (0, 0, zt - 0.15), -math.pi * 0.56, 0.75, 0.34, M['steel'], M['amber'], out=0.42)
    cyl('mast', 0.04, 0.55, M['steel'], B['root'], loc=(0, 0, zt), segs=8)
    _beacon(B, M, zt + 0.6, M['cyan'], M['amber'], R=0.12)


# ---------------------------------------------------------------- Nv.3
def _enc3(B, T, M):
    """Matriz Holográfica Magitek: espira alta, anéis holográficos girando, três antenas."""
    z = plinth(B, 1.38, 0.16, T, segs=8)
    z = _bunker(B, T, M, 1.12, 0.5, M['teal'], z=z)
    buttresses(B, 4, 1.0, 0.9, z, n=4, T=T)
    cyl('spire', 0.42, 1.9, M['gun'], B['root'], loc=(0, 0, z), r2=0.16, segs=8, rot=(0, 0, math.pi / 8), bevel=0.03)
    for k in range(4):
        cyl('sband%d' % k, 0.4 - k * 0.07, 0.07, M['steel'], B['root'], loc=(0, 0, z + 0.3 + k * 0.4), segs=8, rot=(0, 0, math.pi / 8))
    hg = empty('holo', B['root'], (0, 0, z + 1.1)); B['anim'].append(hg)
    torus('holoA', 0.72, 0.022, M['cyan'], hg, rot=(0.35, 0, 0), segs=48, rsegs=5)
    torus('holoB', 0.6, 0.018, M['glass'], hg, loc=(0, 0, 0.22), rot=(-0.3, 0.25, 0), segs=48, rsegs=5)
    for i in range(6):
        a = i / 6 * math.tau
        sph('holoN%d' % i, 0.04, M['cyan'], hg, loc=(math.cos(a) * 0.72, math.sin(a) * 0.72 * math.cos(0.35), math.sin(a) * 0.72 * math.sin(0.35)))
    for i in range(3):
        a = i / 3 * math.tau + math.pi / 2
        x, y = math.cos(a) * 0.62, math.sin(a) * 0.62
        cyl('ant%d' % i, 0.03, 1.2, M['steel'], B['root'], loc=(x, y, z), segs=6)
        sph('antL%d' % i, 0.05, M['cyan'], B['root'], loc=(x, y, z + 1.22))
    _dish(B, 'dish', B['root'], (0, 0, z + 0.75), -math.pi * 0.06, 1.0, 0.42, M['teal'], M['cyan'], out=0.55)
    zt = z + 1.9
    _beacon(B, M, zt + 0.12, M['cyan'], M['glass'], R=0.13)


# ---------------------------------------------------------------- Nv.4
def _enc4(B, T, M):
    """Ressonador de Quartzo Abissal: titânio escuro, cristais violeta, ondas roxo-ciano."""
    z = plinth(B, 1.4, 0.16, T, segs=8)
    z = _bunker(B, T, M, 1.12, 0.52, M['dark'], z=z)
    for i in range(8):
        a = i / 8 * math.tau + 0.2
        crystal('qring%d' % i, 0.1 + 0.02 * (i % 2), 0.45 + 0.18 * (i % 3), M['quartz'], B['root'],
                loc=(math.cos(a) * 1.06, math.sin(a) * 1.06, 0.16), rot=(math.sin(a) * 0.3, -math.cos(a) * 0.3, 0), sides=5)
    buttresses(B, 7, 0.95, 1.0, z, n=4, T=T)
    rbox('tower', 0.7, 0.7, 2.0, M['gun'], B['root'], loc=(0, 0, z), taper=0.4, bevel=0.04)
    for k in range(3):
        rbox('vseam%d' % k, 0.03, 0.03, 1.2, M['quartz'], B['root'], loc=(0.3 - k * 0.3, -0.33 + k * 0.02, z + 0.2), rot=(0.12 * (k - 1), 0.08, 0), bevel=0.0)
    _dish(B, 'dishA', B['root'], (0, 0, z + 0.9), -math.pi * 0.06, 1.0, 0.44, M['violet'], M['quartz'], out=0.62)
    _dish(B, 'dishB', B['root'], (0, 0, z + 1.35), -math.pi * 0.56, 0.8, 0.34, M['violet'], M['cyan'], out=0.5)
    zt = z + 2.0
    crystal('qmain', 0.16, 0.7, M['quartz'], B['root'], loc=(0, 0, zt - 0.05))
    for i in range(3):
        a = i / 3 * math.tau + 0.5
        crystal('qside%d' % i, 0.08, 0.36, M['quartz'], B['root'], loc=(math.cos(a) * 0.14, math.sin(a) * 0.14, zt - 0.05), rot=(math.sin(a) * 0.4, -math.cos(a) * 0.4, 0))
    w = empty('waves', B['root'], (0, 0, zt + 0.2)); B['anim'].append(w)
    for k, (R, mat) in enumerate(((0.5, M['quartz']), (0.75, M['cyan']), (1.0, M['quartz']))):
        torus('wave%d' % k, R, 0.016, mat, w, loc=(0, 0, -0.08 * k), rot=(0.1 * k, 0, 0), segs=48, rsegs=4)
    B['core'] = [0, 0, zt + 0.25]


# ---------------------------------------------------------------- Nv.5
def _enc5(B, T, M):
    """Bastião de Transmissão do Abismo: fortaleza de obsidiana, ressonadores flutuantes, escotilhas de cápsulas."""
    z = plinth(B, 1.44, 0.18, T, segs=8)
    cyl('fort', 1.2, 0.7, M['black'], B['root'], loc=(0, 0, z), r2=1.08, segs=8, bevel=0.04, rot=(0, 0, math.pi / 8))
    for i in range(8):
        a = i / 8 * math.tau + math.pi / 8
        rbox('merlon%d' % i, 0.32, 0.18, 0.18, M['black'], B['root'], loc=(math.cos(a) * 1.04, math.sin(a) * 1.04, z + 0.7), rot=(0, 0, a + math.pi / 2), bevel=0.02)
        rbox('vtrim%d' % i, 0.06, 0.06, 0.6, M['violet'], B['root'], loc=(math.cos(a - math.pi / 8) * 1.13, math.sin(a - math.pi / 8) * 1.13, z + 0.05))
    zd = z + 0.7
    for i, (x, y) in enumerate(((0.62, 0.0), (-0.62, 0.0), (0.0, 0.62), (0.0, -0.62))):
        cyl('hatch%d' % i, 0.2, 0.06, M['gun'], B['root'], loc=(x, y, zd), segs=12)
        torus('hring%d' % i, 0.2, 0.025, M['amber'], B['root'], loc=(x, y, zd + 0.06), segs=20, rsegs=5)
        rbox('hbar%d' % i, 0.3, 0.05, 0.03, M['steel'], B['root'], loc=(x, y, zd + 0.06), rot=(0, 0, math.pi / 4))
    cyl('keep', 0.48, 2.0, M['gun'], B['root'], loc=(0, 0, zd), r2=0.2, segs=8, rot=(0, 0, math.pi / 8), bevel=0.03)
    for k in range(3):
        torus('kcoil%d' % k, 0.44 - k * 0.08, 0.035, M['quartz'], B['root'], loc=(0, 0, zd + 0.3 + k * 0.5), segs=28, rsegs=6)
    _dish(B, 'dish', B['root'], (0, 0, zd + 0.95), -math.pi * 0.56, 1.0, 0.46, M['violet'], M['quartz'], out=0.6)
    fr = empty('float', B['root'], (0, 0, zd + 1.45)); B['anim'].append(fr)
    for i in range(4):
        a = i / 4 * math.tau
        crystal('fcr%d' % i, 0.1, 0.38, M['quartz'], fr, loc=(math.cos(a) * 0.82, math.sin(a) * 0.82, -0.19))
        torus('fcrR%d' % i, 0.14, 0.015, M['cyan'], fr, loc=(math.cos(a) * 0.82, math.sin(a) * 0.82, 0.0), segs=16, rsegs=4)
    zt = zd + 2.0
    crystal('top', 0.14, 0.55, M['quartz'], B['root'], loc=(0, 0, zt - 0.05))
    _beacon(B, M, zt + 0.62, M['magenta'], M['quartz'], R=0.11)


# ---------------------------------------------------------------- Nv.6
def _enc6(B, T, M):
    """Cidadela Nexus do Deus-Máquina: titânio dourado e obsidiana, anéis magnéticos flutuantes,
    estandartes holográficos, núcleo de Luz-Líquida e plataforma de pouso reforçada."""
    z = plinth(B, 1.46, 0.14, T, segs=8)
    z = plinth(B, 1.3, 0.12, T, segs=8, z=z)
    pad = (0.86, -0.86)
    cyl('pad', 0.42, 0.08, M['dark'], B['root'], loc=(pad[0], pad[1], z), segs=8)
    torus('padR', 0.36, 0.025, M['goldE'], B['root'], loc=(pad[0], pad[1], z + 0.08), segs=24, rsegs=5)
    for i in range(4):
        a = i / 4 * math.tau + math.pi / 4
        sph('padL%d' % i, 0.035, M['cyan'], B['root'], loc=(pad[0] + math.cos(a) * 0.36, pad[1] + math.sin(a) * 0.36, z + 0.1))
    cyl('fort', 1.05, 0.75, M['black'], B['root'], loc=(0, 0, z), r2=0.9, segs=8, bevel=0.04, rot=(0, 0, math.pi / 8))
    for i in range(8):
        a = i / 8 * math.tau
        rbox('gplate%d' % i, 0.42, 0.07, 0.6, M['gold'], B['root'], loc=(math.cos(a) * 0.98, math.sin(a) * 0.98, z + 0.06), rot=(0, 0, a + math.pi / 2), taper=0.75, bevel=0.02)
    zd = z + 0.75
    for i, a in enumerate((math.pi * 0.25, math.pi * 1.25)):
        x, y = math.cos(a) * 0.95, math.sin(a) * 0.95
        cyl('bpole%d' % i, 0.03, 1.3, M['gold'], B['root'], loc=(x, y, zd - 0.1), segs=8)
        rbox('banner%d' % i, 0.36, 0.02, 0.62, M['glass'], B['root'], loc=(x + math.cos(a + math.pi / 2) * 0.2, y + math.sin(a + math.pi / 2) * 0.2, zd + 0.45), rot=(0, 0, a + math.pi / 2), bevel=0.0)
        rbox('bsigil%d' % i, 0.14, 0.025, 0.14, M['cyan'], B['root'], loc=(x + math.cos(a + math.pi / 2) * 0.2, y + math.sin(a + math.pi / 2) * 0.2, zd + 0.68), rot=(0, 0, a + math.pi / 2), bevel=0.0)
    cyl('spire', 0.5, 2.2, M['gun'], B['root'], loc=(0, 0, zd), r2=0.2, segs=8, rot=(0, 0, math.pi / 8), bevel=0.03)
    for i in range(8):
        a = i / 8 * math.tau
        cyl('gcol%d' % i, 0.035, 2.0, M['gold'], B['root'], loc=(math.cos(a) * 0.42, math.sin(a) * 0.42, zd), rot=(-math.sin(a) * 0.1, math.cos(a) * 0.1, 0), segs=6)
    _dish(B, 'dishA', B['root'], (0, 0, zd + 0.85), -math.pi * 0.05, 1.0, 0.48, M['gold'], M['cyan'], out=0.66)
    _dish(B, 'dishB', B['root'], (0, 0, zd + 1.3), -math.pi * 0.55, 0.8, 0.36, M['gold'], M['goldE'], out=0.55)
    zt = zd + 2.2
    cyl('cup', 0.26, 0.22, M['gold'], B['root'], loc=(0, 0, zt - 0.1), r2=0.38, segs=12, bevel=0.02)
    sph('core', 0.2, M['cyan'], B['root'], loc=(0, 0, zt + 0.26))
    sph('core_in', 0.12, M['goldE'], B['root'], loc=(0, 0, zt + 0.26))
    rg = empty('mag', B['root'], (0, 0, zt + 0.3)); B['anim'].append(rg)
    torus('magA', 0.62, 0.04, M['gold'], rg, rot=(0.5, 0, 0), segs=56, rsegs=8)
    torus('magB', 0.52, 0.032, M['goldE'], rg, rot=(-0.45, 0.4, 0), segs=56, rsegs=8)
    torus('magC', 0.9, 0.02, M['cyan'], rg, loc=(0, 0, -0.5), rot=(0.08, 0, 0), segs=64, rsegs=5)
    B['core'] = [0, 0, zt + 0.26]


def b_ENCLAVE(t):
    L = max(1, min(6, int(t)))
    B, _, M = new_b('ENCLAVE', t)
    T = tier_mats(ENC_TIER[L])
    (_enc1, _enc2, _enc3, _enc4, _enc5, _enc6)[L - 1](B, T, M)
    return B

BUILD_BUILDERS['ENCLAVE'] = b_ENCLAVE

# guarda o build_building anterior (v14) — recarregar não empilha wrappers
_bb_v14 = globals().get('_bb_v14') or build_building
def build_building(arch, t, detail=True):
    if arch != 'ENCLAVE': return _bb_v14(arch, t, detail)
    B = BUILD_BUILDERS[arch](t)
    tt = ENC_TIER[max(1, min(6, int(t)))]
    if detail: B['details'] = detail_pass(B['root'], tt, unit=False, mats=tier_mats(tt))
    return B
