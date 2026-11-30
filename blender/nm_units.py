# =============================================================================
# NECROMÁQUINA — 12 tropas/heróis estilizados (rig rígido + poses idle/walk/attack)
# Todas olham para +X (no jogo: ângulo 0 = +x do grid). Origem = ponto no chão.
# Tiers do jogo: 1 (Nv.1–3), 5 (Nv.4–6), 9 (Nv.7–10)
# =============================================================================
import math
from mathutils import Vector

def _tier(t): return 0 if t < 4 else 1 if t < 7 else 2

def limb(name, parent, L, r, m, loc=(0, 0, 0), r2=None, joint=None):
    """Membro: pivô no topo (empty) com segmento cilíndrico pendurado para baixo + junta esférica."""
    piv = empty(name, parent, loc)
    cyl(name + '_m', r, L, m, piv, loc=(0, 0, -L), r2=r2 if r2 is not None else r * 0.85, segs=14, bevel=0.015)
    sph(name + '_j', r * 1.08, joint or m, piv, segs=14, rings=8)
    return piv

def biped(U, M, body_m, trim_m, glow_m, H=1.0, wide=1.0, legs_m=None, arm_r=0.07):
    """Esqueleto bípede estilizado (proporções chibi: ombros largos, pernas curtas)."""
    root = U['root']; lm = legs_m or body_m
    hip = empty('hip', root, (0, 0, 0.5 * H)); U['hip'] = hip
    torso = empty('torso', hip, (0, 0, 0.0)); U['torso'] = torso
    for s, y in (('L', 0.13 * wide), ('R', -0.13 * wide)):
        th = limb('leg' + s, hip, 0.24 * H, 0.075 * wide, lm, (0, y, -0.02), joint=trim_m)
        kn = empty('knee' + s, th, (0, 0, -0.24 * H))
        cyl('shin' + s, 0.07 * wide, 0.22 * H, lm, kn, loc=(0, 0, -0.22 * H), r2=0.06 * wide, segs=14, bevel=0.015)
        rbox('foot' + s, 0.2 * wide, 0.12 * wide, 0.07, trim_m, kn, loc=(0.04, 0, -0.27 * H), bevel=0.03)
        U['leg' + s] = th; U['knee' + s] = kn
    for s, y in (('L', 0.27 * wide), ('R', -0.27 * wide)):
        sh = empty('arm' + s, torso, (0, y, 0.36 * H))
        sph('pauldron' + s, 0.12 * wide, trim_m, sh, loc=(0, 0, 0.02), scale=(1, 1, 0.8), segs=16, rings=10)
        up = limb('upper' + s, sh, 0.2 * H, arm_r * wide, body_m, (0, 0, -0.02))
        el = empty('elbow' + s, up, (0, 0, -0.2 * H)); U['arm' + s] = sh; U['elbow' + s] = el
        cyl('fore' + s, arm_r * 0.95 * wide, 0.18 * H, body_m, el, loc=(0, 0, -0.18 * H), r2=arm_r * 1.1 * wide, segs=14, bevel=0.015)
        sph('hand' + s, arm_r * 1.15 * wide, trim_m, el, loc=(0, 0, -0.2 * H), segs=12, rings=8)
    return hip, torso

def new_unit(uid, t):
    M = MATS_B
    U = {'uid': uid, 'tier': t, 'air': False, 'kind': 'biped'}
    U['root'] = empty(uid + '_root', None, (0, 0, 0))
    U['muzzle'] = None
    return U, M

# ----------------------------------------------------------------- tropas
def u_SCOUT(t):
    U, M = new_unit('SCOUT', t); k = _tier(t)
    body = M['rust'] if k == 0 else M['gun']
    hip, torso = biped(U, M, body, M['bronze'] if k < 2 else M['steel'], M['cyan'], H=1.0)
    rbox('chest', 0.34, 0.46, 0.4, body, torso, loc=(0, 0, 0.02), taper=0.9)
    rbox('belly', 0.26, 0.34, 0.14, M['dark'], torso, loc=(0, 0, -0.08))
    cyl('pack', 0.13, 0.36, M['bronze'], torso, loc=(-0.2, 0, 0.04), rot=(0, 0, 0))
    head = empty('head', torso, (0.02, 0, 0.47)); U['head'] = head
    rbox('helm', 0.3, 0.3, 0.26, body, head, loc=(0, 0, 0), bevel=0.06)
    rbox('visor', 0.06, 0.24, 0.07, M['cyan'], head, loc=(0.15, 0, 0.1), bevel=0.02)
    cyl('antenna', 0.012, 0.22, M['steel'], head, loc=(-0.08, 0.1, 0.24), bevel=0)
    sph('antip', 0.03, M['cyan'], head, loc=(-0.08, 0.1, 0.46))
    # serra de corrente (braço direito)
    w = empty('weapon', U['elbowR'], (0.02, 0, -0.22)); U['weapon'] = w
    rbox('saw_body', 0.16, 0.1, 0.12, M['dark'], w, loc=(0.06, 0, -0.04))
    rbox('saw_blade', 0.5, 0.035, 0.11, M['cyan'] if k else M['steel'], w, loc=(0.38, 0, -0.035), bevel=0.04)
    U['muzzle'] = empty('muzzle', w, (0.62, 0, 0.02))
    if k >= 1:
        for s, y in (('L', 0.27), ('R', -0.27)):
            rbox('plate' + s, 0.2, 0.08, 0.16, M['steel'], torso, loc=(0, y, 0.3), bevel=0.03)
    if k == 2:
        torus('coil', 0.16, 0.03, M['cyan'], torso, loc=(-0.2, 0, 0.36), rot=(0, math.pi / 2, 0))
        for i in range(3): crystal('pcr%d' % i, 0.04, 0.16, M['cyan'], torso, loc=(-0.26, -0.06 + i * 0.06, 0.42), rot=(0, -0.4, 0))
    U['hgt'] = 1.15
    return U

def u_SNIPER(t):
    U, M = new_unit('SNIPER', t); k = _tier(t)
    hip, torso = biped(U, M, M['cloth'], M['dark'], M['cyan'], H=1.05, wide=0.85)
    cyl('cloak', 0.34, 0.62, M['cloth'], torso, loc=(-0.02, 0, -0.34), r2=0.2, segs=18, bevel=0.02)
    rbox('vest', 0.3, 0.36, 0.34, M['gun'], torso, loc=(0, 0, 0.04), taper=0.88)
    head = empty('head', torso, (0.02, 0, 0.46)); U['head'] = head
    sph('hood', 0.19, M['cloth'], head, loc=(-0.02, 0, 0.06), scale=(1.05, 1, 1.15))
    cone('hoodtip', 0.14, 0.22, M['cloth'], head, loc=(-0.1, 0, 0.14), rot=(0, -1.1, 0))
    sph('mask', 0.12, M['dark'], head, loc=(0.06, 0, 0.04), scale=(0.7, 1, 1))
    rbox('eyes', 0.03, 0.14, 0.035, M['cyan'], head, loc=(0.14, 0, 0.07), bevel=0.012)
    w = empty('weapon', U['elbowR'], (0.04, 0.06, -0.2)); U['weapon'] = w
    rbox('stock', 0.26, 0.07, 0.11, M['dark'], w, loc=(-0.05, 0, 0))
    cyl('barrel', 0.035, 0.82 + 0.1 * k, M['gun'], w, loc=(0.06, 0, 0.03), rot=(0, math.pi / 2, 0), bevel=0.01)
    for i in range(3 + k): torus('rcoil%d' % i, 0.06, 0.016, M['cyan'], w, loc=(0.3 + i * 0.12, 0, 0.03), rot=(0, math.pi / 2, 0), segs=16, rsegs=6)
    rbox('scope', 0.18, 0.05, 0.05, M['steel'], w, loc=(0.12, 0, 0.12))
    U['muzzle'] = empty('muzzle', w, (0.94 + 0.1 * k, 0, 0.03))
    if k == 2:
        torus('mantle', 0.3, 0.035, M['cyan'], torso, loc=(0, 0, 0.3))
    U['hgt'] = 1.15
    return U

def u_MECH(t):
    U, M = new_unit('MECH', t); k = _tier(t)
    body = M['gun'] if k < 2 else M['steel']
    hip, torso = biped(U, M, body, M['rust'], M['amber'], H=0.95, wide=1.35, arm_r=0.1)
    sph('hull', 0.4, body, torso, loc=(0, 0, 0.16), scale=(1.0, 1.15, 0.95), segs=24, rings=14)
    sph('core', 0.13, M['amber'], torso, loc=(0.33, 0, 0.18), scale=(0.5, 1, 1))
    torus('corering', 0.14, 0.03, M['rust'], torso, loc=(0.34, 0, 0.18), rot=(0, math.pi / 2, 0))
    for s, y in (('L', 0.18), ('R', -0.18)):
        cyl('stack' + s, 0.06, 0.24, M['rust'], torso, loc=(-0.2, y, 0.44), segs=12)
    head = empty('head', torso, (0.18, 0, 0.5)); U['head'] = head
    rbox('cab', 0.22, 0.26, 0.14, body, head, bevel=0.05)
    rbox('slit', 0.04, 0.18, 0.04, M['amber'], head, loc=(0.11, 0, 0.06), bevel=0.012)
    for s in ('L', 'R'):
        sph('fist' + s, 0.15, M['rust'], U['elbow' + s], loc=(0.02, 0, -0.26), scale=(1.1, 1, 1))
    U['weapon'] = U['elbowR']
    U['muzzle'] = empty('muzzle', U['elbowR'], (0.18, 0, -0.26))
    if k >= 1:
        for s, y in (('L', 0.42), ('R', -0.42)): rbox('arm_pl' + s, 0.26, 0.1, 0.22, M['steel'], torso, loc=(0, y, 0.34))
    if k == 2:
        rbox('furnace', 0.16, 0.36, 0.3, M['amber'], torso, loc=(-0.34, 0, 0.2), bevel=0.04)
        for i in range(4): rbox('grill%d' % i, 0.02, 0.32, 0.03, M['dark'], torso, loc=(-0.42, 0, 0.1 + i * 0.07), bevel=0.01)
    U['hgt'] = 1.3
    return U

def u_LEECH(t):
    U, M = new_unit('LEECH', t); k = _tier(t); U['kind'] = 'spider'
    root = U['root']
    hip = empty('hip', root, (0, 0, 0.34)); U['hip'] = hip
    torso = empty('torso', hip); U['torso'] = torso
    sph('abdomen', 0.26, M['bronze'] if k < 2 else M['gold'], torso, loc=(-0.12, 0, 0.04), scale=(1.25, 1, 0.75))
    sph('thorax', 0.17, M['dark'], torso, loc=(0.16, 0, 0.02), scale=(1.1, 1, 0.8))
    sph('eye', 0.06, M['amber'], torso, loc=(0.31, 0, 0.04))
    cyl('jar', 0.11 + 0.02 * k, 0.24 + 0.04 * k, M['amber'], torso, loc=(-0.14, 0, 0.16), segs=18, bevel=0.02)
    cyl('jarcap', 0.13 + 0.02 * k, 0.05, M['bronze'], torso, loc=(-0.14, 0, 0.4 + 0.04 * k), segs=18)
    cone('fang', 0.035, 0.12, M['steel'], torso, loc=(0.36, 0, -0.04), rot=(0, 2.0, 0))
    U['legs'] = []
    for i in range(6):
        s = 1 if i < 3 else -1; xi = (i % 3 - 1) * 0.16
        base = empty('lb%d' % i, torso, (xi, 0.12 * s, 0))
        up = empty('lu%d' % i, base, rot=(-s * 0.9, 0, 0))
        cyl('lseg%d' % i, 0.03, 0.3, M['dark'], up, rot=(0, 0, 0), segs=10, bevel=0.01)
        kn = empty('lk%d' % i, up, (0, 0, 0.3), rot=(s * 2.1, 0, 0))
        cyl('lseg2%d' % i, 0.025, 0.4, M['bronze'], kn, segs=10, r2=0.01, bevel=0.0)
        U['legs'].append(base)
    if k == 2:
        for i in range(5): crystal('spk%d' % i, 0.04, 0.16, M['gold'], torso, loc=(-0.3 + i * 0.08, 0.14 * (1 if i % 2 else -1), 0.12), rot=(0.5 * (1 if i % 2 else -1), 0, 0))
    U['muzzle'] = empty('muzzle', torso, (0.38, 0, 0.0))
    U['hgt'] = 0.75
    return U

def u_BREACHER(t):
    U, M = new_unit('BREACHER', t); k = _tier(t)
    hip, torso = biped(U, M, M['red'], M['dark'], M['amber'], H=0.95, wide=1.2)
    sph('belly', 0.3, M['red'], torso, loc=(0, 0, 0.14), scale=(1, 1.1, 1))
    rbox('tanks', 0.2, 0.44, 0.38, M['rust'], torso, loc=(-0.26, 0, 0.0))
    for s, y in (('L', 0.12), ('R', -0.12)): cyl('canister' + s, 0.08, 0.4, M['amber'], torso, loc=(-0.34, y, 0.02), segs=14)
    head = empty('head', torso, (0.06, 0, 0.42)); U['head'] = head
    sph('helm', 0.17, M['rust'], head, scale=(1, 1, 0.9))
    for s, y in (('L', 0.06), ('R', -0.06)): sph('goggle' + s, 0.045, M['amber'], head, loc=(0.14, y, 0.02))
    w = empty('weapon', U['elbowR'], (0.04, 0, -0.22)); U['weapon'] = w
    cyl('cannon', 0.09, 0.42, M['dark'], w, loc=(0, 0, 0), rot=(0, math.pi / 2, 0), segs=16)
    for i in range(3): torus('cring%d' % i, 0.1, 0.02, M['rust'], w, loc=(0.1 + i * 0.12, 0, 0), rot=(0, math.pi / 2, 0), segs=16, rsegs=6)
    sph('nozzle', 0.07, M['amber'], w, loc=(0.44, 0, 0))
    U['muzzle'] = empty('muzzle', w, (0.48, 0, 0))
    if k == 2:
        for i in range(3): cone('flame%d' % i, 0.06, 0.2, M['amber'], torso, loc=(-0.34, -0.12 + i * 0.12, 0.42))
    U['hgt'] = 1.15
    return U

def u_CASTER(t):
    U, M = new_unit('CASTER', t); k = _tier(t)
    hip, torso = biped(U, M, M['cloth_v'], M['violet'], M['quartz'], H=1.05, wide=0.85)
    cyl('robe', 0.36, 0.7, M['cloth_v'], torso, loc=(0, 0, -0.42), r2=0.18, segs=20, bevel=0.02)
    for i in range(3): rbox('chev%d' % i, 0.02, 0.16, 0.04, M['magenta'], torso, loc=(0.16, 0, 0.12 - i * 0.08), rot=(0.0, 0, 0), bevel=0.01)
    head = empty('head', torso, (0.0, 0, 0.44)); U['head'] = head
    sph('hood', 0.2, M['cloth_v'], head, loc=(-0.02, 0, 0.05), scale=(1.05, 1, 1.2))
    cone('hoodtip', 0.13, 0.26, M['cloth_v'], head, loc=(-0.1, 0, 0.16), rot=(0, -1.0, 0))
    sph('face', 0.1, M['black'], head, loc=(0.1, 0, 0.03))
    for s, y in (('L', 0.035), ('R', -0.035)): sph('eye' + s, 0.022, M['magenta'], head, loc=(0.17, y, 0.05))
    st = empty('staff', U['elbowL'], (0.02, 0, -0.2))
    cyl('staffpole', 0.022, 1.1, M['dark'], st, loc=(0, 0, -0.45), segs=10, bevel=0)
    crystal('stafftip', 0.05, 0.2, M['quartz'], st, loc=(0, 0, 0.62))
    orb = empty('orb', U['elbowR'], (0.16, 0, -0.2)); U['weapon'] = orb
    sph('orbcore', 0.09 + 0.02 * k, M['magenta'], orb)
    torus('orbring', 0.14 + 0.02 * k, 0.012, M['quartz'], orb, rot=(0.6, 0.4, 0), segs=20, rsegs=6)
    U['orbs'] = []
    for i in range(k + 1):
        o = empty('fl%d' % i, torso, (0, 0, 0.6)); sph('flo%d' % i, 0.05, M['quartz'], o, loc=(0.32, 0, 0)); U['orbs'].append(o)
    U['muzzle'] = empty('muzzle', orb, (0.08, 0, 0))
    U['hgt'] = 1.2
    return U

def u_VTOL(t):
    U, M = new_unit('VTOL', t); k = _tier(t); U['air'] = True; U['kind'] = 'air'
    root = U['root']
    hip = empty('hip', root, (0, 0, 0.75)); U['hip'] = hip
    body = empty('torso', hip); U['torso'] = body
    sph('fuselage', 0.36, M['gun'], body, scale=(1.5, 0.75, 0.55), segs=24, rings=14)
    sph('canopy', 0.18, M['glass'], body, loc=(0.32, 0, 0.12), scale=(1.3, 0.8, 0.6))
    crystal('topcr', 0.1 + 0.02 * k, 0.32 + 0.08 * k, M['quartz'], body, loc=(-0.05, 0, 0.12))
    cyl('engine', 0.1, 0.28, M['steel'], body, loc=(-0.6, 0, 0), rot=(0, math.pi / 2, 0), segs=16)
    sph('exhaust', 0.08, M['magenta'], body, loc=(-0.62, 0, 0))
    U['rotors'] = []
    for i, (x, y) in enumerate(((0.32, 0.56), (0.32, -0.56), (-0.36, 0.56), (-0.36, -0.56))):
        arm = rbox('arm%d' % i, 0.12, abs(y), 0.06, M['dark'], body, loc=(x * 0.6, y / 2, 0.02), bevel=0.02)
        torus('duct%d' % i, 0.22, 0.04, M['steel'], body, loc=(x, y, 0.04), segs=24, rsegs=8)
        rot = empty('rotor%d' % i, body, (x, y, 0.06))
        for b in range(3): rbox('blade%d_%d' % (i, b), 0.36, 0.06, 0.012, M['dark'], rot, rot=(0, 0, b * math.tau / 3), bevel=0.005)
        sph('hub%d' % i, 0.04, M['magenta'], rot)
        U['rotors'].append(rot)
    cyl('gun', 0.035, 0.3, M['dark'], body, loc=(0.4, 0, -0.16), rot=(0, math.pi / 2, 0), segs=10)
    U['muzzle'] = empty('muzzle', body, (0.72, 0, -0.16))
    if k == 2:
        for s in (1, -1): crystal('wingcr%d' % s, 0.06, 0.26, M['quartz'], body, loc=(0, s * 0.3, 0.1), rot=(s * 0.8, 0, 0))
    U['hgt'] = 1.0
    return U

def u_HEALER(t):
    U, M = new_unit('HEALER', t); k = _tier(t); U['air'] = True; U['kind'] = 'air'
    root = U['root']
    hip = empty('hip', root, (0, 0, 0.7)); U['hip'] = hip
    body = empty('torso', hip); U['torso'] = body
    sph('shell', 0.24, M['olive'] if k < 2 else M['teal'], body, scale=(1, 1, 0.85), segs=24, rings=14)
    sph('eye', 0.09, M['emer'], body, loc=(0.2, 0, 0.0), scale=(0.5, 1, 1))
    torus('halo', 0.16, 0.02, M['gold'], body, loc=(0, 0, 0.32), segs=24, rsegs=6)
    U['rotors'] = []
    for i in range(4):
        a = i * math.tau / 4 + math.tau / 8; x, y = math.cos(a) * 0.34, math.sin(a) * 0.34
        rbox('arm%d' % i, 0.26, 0.05, 0.04, M['dark'], body, loc=(x / 2, y / 2, 0.02), rot=(0, 0, a), bevel=0.015)
        torus('duct%d' % i, 0.13, 0.025, M['steel'], body, loc=(x, y, 0.04), segs=20, rsegs=6)
        rot = empty('rotor%d' % i, body, (x, y, 0.05))
        for b in range(2): rbox('blade%d_%d' % (i, b), 0.22, 0.04, 0.01, M['dark'], rot, rot=(0, 0, b * math.pi / 2), bevel=0.004)
        U['rotors'].append(rot)
    beam = empty('beam', body, (0.2, 0, -0.12)); cone('emit', 0.06, 0.1, M['emer'], beam, rot=(0, math.pi, 0))
    if k >= 1:
        for s in (1, -1):
            arm = empty('claw%d' % s, body, (0.05, s * 0.18, -0.1), rot=(s * 0.5, 0.6, 0))
            cyl('clawseg%d' % s, 0.025, 0.26, M['dark'], arm, rot=(0, math.pi, 0), segs=8)
            sph('clawtip%d' % s, 0.04, M['emer'], arm, loc=(0, 0, -0.26))
    U['muzzle'] = empty('muzzle', body, (0.24, 0, -0.18))
    U['hgt'] = 0.95
    return U

def u_TITAN_X(t):
    U, M = new_unit('TITAN_X', t); k = _tier(t); U['kind'] = 'quad'
    root = U['root']
    hip = empty('hip', root, (0, 0, 0.62)); U['hip'] = hip
    body = empty('torso', hip); U['torso'] = body
    rbox('chassis', 0.95, 0.72, 0.42, M['gun'], body, loc=(0, 0, -0.05), bevel=0.12)
    rbox('deck', 0.7, 0.56, 0.12, M['dark'], body, loc=(-0.04, 0, 0.36), bevel=0.05)
    for i in range(3 + k): crystal('cr%d' % i, 0.1 + 0.02 * (i == 0), 0.45 + 0.15 * (i == 0) + 0.1 * k, M['quartz'], body, loc=(-0.06 + (i - 1) * 0.12 * (i > 0), (0.12 if i % 2 else -0.12) * (i > 0), 0.46), rot=((0.25 if i % 2 else -0.25) * (i > 0), 0, 0))
    rbox('face', 0.16, 0.4, 0.2, M['steel'], body, loc=(0.48, 0, 0.0), bevel=0.05)
    rbox('visor', 0.05, 0.3, 0.06, M['cyan'], body, loc=(0.56, 0, 0.06), bevel=0.02)
    U['legs'] = []
    for i, (x, y) in enumerate(((0.32, 0.36), (0.32, -0.36), (-0.32, 0.36), (-0.32, -0.36))):
        piv = empty('leg%d' % i, body, (x, y, -0.12))
        sph('hipj%d' % i, 0.13, M['dark'], piv)
        cyl('thigh%d' % i, 0.09, 0.34, M['gun'], piv, loc=(0, 0, -0.34), r2=0.07, segs=14)
        rbox('foot%d' % i, 0.24, 0.2, 0.08, M['dark'], piv, loc=(0.03, 0, -0.42), bevel=0.04)
        U['legs'].append(piv)
    cyl('cannon', 0.07, 0.4, M['dark'], body, loc=(0.4, 0.2, 0.2), rot=(0, math.pi / 2, 0), segs=14)
    U['muzzle'] = empty('muzzle', body, (0.82, 0.2, 0.2))
    U['hgt'] = 1.3
    return U

# ----------------------------------------------------------------- heróis
def u_HERO_KAEL(t):
    """Kael "O Catalisador": capuz rasgado, reator de Éter no peito, cutelo térmico."""
    U, M = new_unit('HERO_KAEL', t); k = _tier(t)
    hip, torso = biped(U, M, M['cloth'], M['leather'], M['cyan'], H=1.15, wide=1.0)
    rbox('torso_m', 0.3, 0.44, 0.42, M['olive'], torso, loc=(0, 0, 0.02), taper=0.92)
    sph('reactor', 0.1, M['cyan'], torso, loc=(0.15, 0, 0.24), scale=(0.5, 1, 1))
    for i in range(4):
        a = i * math.tau / 4 + 0.6
        rbox('vein%d' % i, 0.02, 0.16, 0.025, M['goldE'], torso, loc=(0.16, math.cos(a) * 0.1, 0.24 + math.sin(a) * 0.1), rot=(a, 0, 0), bevel=0.008)
    cyl('cape', 0.36, 0.78, M['cloth'], torso, loc=(-0.08, 0, -0.42), r2=0.26, segs=18, bevel=0.02)
    head = empty('head', torso, (0.02, 0, 0.5)); U['head'] = head
    sph('face', 0.13, M['skin'], head, loc=(0.03, 0, 0.0))
    sph('hood', 0.19, M['cloth'], head, loc=(-0.03, 0, 0.05), scale=(1.05, 1, 1.15))
    rbox('belt', 0.32, 0.46, 0.06, M['leather'], torso, loc=(0, 0, -0.1), bevel=0.02)
    w = empty('weapon', U['elbowR'], (0.04, 0, -0.24)); U['weapon'] = w
    cyl('grip', 0.03, 0.16, M['leather'], w, loc=(0, 0, -0.08), segs=10)
    rbox('cleaver', 0.08, 0.16, 0.72, M['steel'], w, loc=(0.02, 0, 0.08), bevel=0.03)
    rbox('edge', 0.03, 0.17, 0.66, M['cyan'], w, loc=(0.07, 0, 0.1), bevel=0.01)
    U['muzzle'] = empty('muzzle', w, (0.06, 0, 0.6))
    if k >= 1: torus('collar', 0.2, 0.035, M['cyan'], torso, loc=(0, 0, 0.42))
    if k == 2:
        for s in (1, -1): crystal('shard%d' % s, 0.05, 0.22, M['cyan'], torso, loc=(-0.1, s * 0.22, 0.46), rot=(s * 0.5, -0.3, 0))
    U['hgt'] = 1.45
    return U

def u_HERO_VALERIA(t):
    """Valeria "Braço-de-Forja": rabo de cavalo, braço mecânico de bronze e espada-serra."""
    U, M = new_unit('HERO_VALERIA', t); k = _tier(t)
    hip, torso = biped(U, M, M['leather'], M['bronze'], M['cyan'], H=1.15, wide=1.0)
    rbox('torso_m', 0.28, 0.42, 0.42, M['olive'], torso, loc=(0, 0, 0.02), taper=0.9)
    rbox('belt', 0.3, 0.44, 0.07, M['leather'], torso, loc=(0, 0, -0.1), bevel=0.02)
    head = empty('head', torso, (0.02, 0, 0.5)); U['head'] = head
    sph('face', 0.14, M['skin'], head)
    sph('hair', 0.15, M['leather'], head, loc=(-0.04, 0, 0.04), scale=(1, 1, 0.9))
    tail = empty('tail', head, (-0.14, 0, 0.06), rot=(0, 0.9, 0)); U['tail'] = tail
    cyl('ponytail', 0.05, 0.32, M['leather'], tail, rot=(0, math.pi, 0), r2=0.02, segs=10)
    # braço direito de bronze, gigante
    for nm in ('upperR_m', 'foreR'):
        o = bpy.data.objects.get(nm)
    sph('mecha_sh', 0.2, M['bronze'], U['armR'], loc=(0, -0.04, 0.02), scale=(1, 1, 0.85))
    cyl('mecha_up', 0.11, 0.24, M['bronze'], U['armR'], loc=(0, 0, -0.26), segs=16)
    sph('mecha_fist', 0.13, M['bronze'], U['elbowR'], loc=(0, 0, -0.22))
    torus('mecha_ring', 0.12, 0.025, M['cyan'], U['elbowR'], loc=(0, 0, -0.08), segs=18, rsegs=6)
    w = empty('weapon', U['elbowR'], (0.06, 0, -0.24)); U['weapon'] = w
    rbox('sword', 0.1, 0.05, 0.95, M['steel'], w, loc=(0.03, 0, 0.0), rot=(0, 1.35, 0), bevel=0.02)
    for i in range(8): cone('tooth%d' % i, 0.025, 0.06, M['cyan'], w, loc=(0.12 + i * 0.1, 0, 0.1 - i * 0.022), rot=(0, 0.2, 0), segs=6)
    U['muzzle'] = empty('muzzle', w, (0.9, 0, -0.1))
    if k >= 1: rbox('pauld_gold', 0.2, 0.12, 0.1, M['gold'], torso, loc=(0, 0.28, 0.42))
    if k == 2: torus('halo', 0.14, 0.018, M['goldE'], head, loc=(0, 0, 0.26), segs=24, rsegs=6)
    U['hgt'] = 1.45
    return U

def u_HERO_LYR(t):
    """Lyr, Cria da Masmorra: corpo de quartzo, coroa flutuante e anéis orbitais."""
    U, M = new_unit('HERO_LYR', t); k = _tier(t)
    crystal_body = M['quartz']
    hip, torso = biped(U, M, M['violet'], M['quartz'], M['magenta'], H=1.1, wide=0.85)
    sph('torso_m', 0.2, M['violet'], torso, loc=(0, 0, 0.16), scale=(0.9, 1, 1.3))
    for i in range(5):
        a = i * 0.6 - 1.2
        crystal('bodycr%d' % i, 0.04, 0.18, crystal_body, torso, loc=(-0.08, math.sin(a) * 0.14, 0.1 + math.cos(a) * 0.12), rot=(a, -0.5, 0))
    head = empty('head', torso, (0.02, 0, 0.46)); U['head'] = head
    sph('face', 0.14, M['violet'], head)
    for s, y in (('L', 0.05), ('R', -0.05)): sph('eye' + s, 0.025, M['magenta'], head, loc=(0.12, y, 0.02))
    crown = empty('crown', head, (0, 0, 0.26)); U['crown'] = crown
    for i in range(5 + 2 * k):
        a = i / (5 + 2 * k) * math.tau
        crystal('crown%d' % i, 0.035, 0.18 + 0.06 * (i % 2), crystal_body, crown, loc=(math.cos(a) * 0.12, math.sin(a) * 0.12, 0), rot=(math.sin(a) * 0.35, -math.cos(a) * 0.35, 0))
    U['rings'] = []
    for i in range(1 + k):
        rg = empty('orbit%d' % i, torso, (0, 0, 0.1), rot=(0.4 + i * 0.5, 0.2, 0))
        torus('ring%d' % i, 0.42 + i * 0.06, 0.016, M['magenta'], rg, segs=36, rsegs=6)
        U['rings'].append(rg)
    U['weapon'] = U['elbowR']
    U['muzzle'] = empty('muzzle', U['elbowR'], (0.1, 0, -0.22))
    U['hgt'] = 1.5
    return U

UNIT_BUILDERS = {'SCOUT': u_SCOUT, 'SNIPER': u_SNIPER, 'MECH': u_MECH, 'LEECH': u_LEECH, 'BREACHER': u_BREACHER, 'CASTER': u_CASTER,
                 'VTOL': u_VTOL, 'HEALER': u_HEALER, 'TITAN_X': u_TITAN_X, 'HERO_KAEL': u_HERO_KAEL, 'HERO_VALERIA': u_HERO_VALERIA, 'HERO_LYR': u_HERO_LYR}

# ----------------------------------------------------------------- poses
def _set_rot(o, x=None, y=None, z=None):
    if not o: return
    r = o.rotation_euler
    if x is not None: r.x = x
    if y is not None: r.y = y
    if z is not None: r.z = z

def pose(U, clip, i, n):
    """Aplica a pose do quadro i/n do clipe ('idle' | 'walk' | 'attack')."""
    ph = i / max(1, n) * math.tau
    kind = U['kind']
    hip = U.get('hip')
    base_h = {'biped': None}.get(kind)
    if U.get('_hip0') is None and hip: U['_hip0'] = tuple(hip.location)
    if hip: hip.location = U['_hip0']
    for nm in ('legL', 'legR', 'kneeL', 'kneeR', 'armL', 'armR', 'elbowL', 'elbowR', 'head'):
        _set_rot(U.get(nm), 0, 0, 0)
    if U.get('weapon') and U.get('_w0') is None: U['_w0'] = tuple(U['weapon'].rotation_euler)
    if U.get('weapon'): U['weapon'].rotation_euler = U['_w0']
    if kind == 'biped':
        _set_rot(U.get('elbowL'), y=-0.5); _set_rot(U.get('elbowR'), y=-0.7)
        if clip == 'walk':
            s = math.sin(ph)
            _set_rot(U['legL'], y=s * 0.55); _set_rot(U['legR'], y=-s * 0.55)
            _set_rot(U['kneeL'], y=max(0, -s) * 0.6 * -1 + 0.0); _set_rot(U['kneeR'], y=max(0, s) * 0.6 * -1)
            _set_rot(U['armL'], y=-s * 0.45); _set_rot(U['armR'], y=s * 0.3)
            hip.location.z = U['_hip0'][2] + abs(math.cos(ph)) * 0.035
        elif clip == 'idle':
            hip.location.z = U['_hip0'][2] + math.sin(ph) * 0.012
            _set_rot(U.get('head'), y=math.sin(ph) * 0.06)
            _set_rot(U['armL'], y=0.08 + math.sin(ph) * 0.05)
        elif clip == 'attack':
            k = [0.2, 1.0, 0.45][min(2, i)]
            _set_rot(U['armR'], y=-1.25 * k); _set_rot(U['elbowR'], y=-0.25 - 0.4 * (1 - k))
            _set_rot(U['armL'], y=0.3 * k)
            hip.location.x = U['_hip0'][0] + 0.03 * k
    elif kind in ('spider', 'quad'):
        legs = U.get('legs', [])
        for j, L in enumerate(legs):
            off = ph + (j % 2) * math.pi + (j // 2) * 0.7
            if clip == 'walk':
                if kind == 'quad': _set_rot(L, y=math.sin(off) * 0.4)
                else: _set_rot(L, z=math.sin(off) * 0.35, x=0)
            elif clip == 'attack' and kind == 'quad' and j < 2:
                _set_rot(L, y=-0.35 * [0.3, 1, 0.5][min(2, i)])
        if clip == 'walk': hip.location.z = U['_hip0'][2] + abs(math.sin(ph)) * 0.03
        elif clip == 'idle': hip.location.z = U['_hip0'][2] + math.sin(ph) * 0.01
        elif clip == 'attack': hip.location.x = U['_hip0'][0] + [0.02, 0.06, 0.03][min(2, i)]
    elif kind == 'air':
        for j, r in enumerate(U.get('rotors', [])): r.rotation_euler.z = ph * (3 if clip != 'idle' else 2) + j
        hip.location.z = U['_hip0'][2] + math.sin(ph) * 0.03
        tilt = 0.12 if clip == 'walk' else -0.08 if clip == 'attack' else 0
        hip.rotation_euler.y = tilt
    for o in U.get('orbs', []) or []:
        o.rotation_euler.z = ph
    for j, r in enumerate(U.get('rings', []) or []):
        r.rotation_euler.z = ph * (1 if j % 2 else -1)
    if U.get('crown'): U['crown'].rotation_euler.z = ph * 0.5; U['crown'].location.z = 0.26 + math.sin(ph) * 0.02

def build_unit(uid, tier, detail=True):
    collection('NM_UNITS')
    U = UNIT_BUILDERS[uid](tier)
    if detail: U['details'] = detail_pass(U['root'], tier, unit=True)
    U['objs'] = [o for o in bpy.data.collections['NM_UNITS'].all_objects if o.parent is not None or o == U['root']]
    return U
