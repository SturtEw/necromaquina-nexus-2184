# =============================================================================
# NECROMÁQUINA — passe de detalhe procedural (rebites, placas, juntas, respiros, LEDs, cabos)
# Cada peça grande (cilindro/caixa) ganha greebles mesclados numa única malha por peça,
# filhos da própria peça (acompanham poses, cabeças de torre e animações).
# =============================================================================
import math
from mathutils import Matrix, Vector

def _hash(s):
    h = 2166136261
    for c in s: h = ((h ^ ord(c)) * 16777619) & 0xFFFFFFFF
    return h

def _is_glow(m):
    return m is not None and m.name.startswith(('Mat_Ether', 'Mat_Liquid', 'Mat_Abyssal', 'Mat_Bio', 'Mat_Amber', 'Mat_Magenta', 'Mat_Glass'))

class _Batch:
    """Junta várias primitivas num único bmesh (uma malha por material)."""
    def __init__(self): self.parts = {}
    def _bm(self, m):
        import bmesh
        if m.name not in self.parts: self.parts[m.name] = (m, bmesh.new())
        return self.parts[m.name][1]
    def box(self, m, c, size, rz=0.0, ry=0.0):
        import bmesh
        M = Matrix.Translation(c) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Diagonal((size[0], size[1], size[2], 1))
        bmesh.ops.create_cube(self._bm(m), size=1.0, matrix=M)
    def stud(self, m, c, r):
        import bmesh
        bmesh.ops.create_icosphere(self._bm(m), subdivisions=1, radius=r, matrix=Matrix.Translation(c) @ Matrix.Diagonal((1, 1, 0.6, 1)))
    def flush(self, parent, tag):
        out = []
        for name, (m, bm) in self.parts.items():
            if not bm.verts: bm.free(); continue
            o = _obj('d_' + tag + '_' + name[4:12], bm, m, parent, smooth=False, wn=False)
            o['nm_detail'] = 1; out.append(o)
        self.parts = {}
        return out

def _cyl_detail(o, sh, mats, tier, unit, Bt):
    r, h, r2, z0 = sh[1], sh[2], sh[3], sh[4]
    segs = int(sh[5]) if len(sh) > 5 else 20
    if r < (0.09 if unit else 0.12) or h < 0.08: return
    zb = 0.0 if z0 else -h / 2
    poly = segs <= 12
    ap = math.cos(math.pi / segs) if poly else 1.0           # apótema dos prismas (octógonos etc.)
    rad = lambda z: (r + (r2 - r) * ((z - zb) / h)) * ap
    sr = max(0.011, min(0.024, r * 0.055)) * (1.35 if unit else 1.0)
    # ângulos: no centro de cada face (prismas) ou distribuídos (cilindros)
    if poly:
        per = max(1, int(TAU * r / segs / 0.09))
        angs = [((i + 0.5) / segs) * TAU + (j - (per - 1) / 2) * (TAU / segs) * 0.62 / max(1, per) for i in range(segs) for j in range(per)]
    else:
        n = max(6, min(30, int(TAU * r / (0.075 if not unit else 0.06))))
        angs = [i / n * TAU for i in range(n)]
    rows = (0.14, 0.86) if h > 0.28 else (0.5,)
    for f in rows:
        z = zb + h * f; rr = rad(z)
        for a in angs:
            Bt.stud(mats['stud'], Vector((math.cos(a) * rr, math.sin(a) * rr, z)), sr)
    if h >= 0.3 and not unit:
        k = segs if poly else max(4, min(12, int(TAU * r / 0.32)))
        for i in range(k):
            a = (i / k) * TAU; z = zb + h * 0.5; rr = rad(z) / (ap if poly else 1.0) * (1.0 if not poly else math.cos(0))  # quinas
            Bt.box(mats['seam'], Vector((math.cos(a) * rr, math.sin(a) * rr, z)), (0.014, 0.018, h * 0.66), rz=a)
        # canos verticais com abraçadeiras
        hh = _hash(o.name)
        for j in range(1 + (r > 0.35)):
            a = ((hh % 7) / 7.0) * TAU + j * 2.3; rr = rad(zb + h * 0.5) + 0.03
            c = Vector((math.cos(a) * rr, math.sin(a) * rr, zb + h * 0.5))
            Bt.box(mats['pipe'], c, (0.04, 0.04, h * 0.9), rz=a)
            for q in (-0.3, 0.0, 0.3):
                Bt.box(mats['stud'], c + Vector((0, 0, h * q)), (0.06, 0.06, 0.02), rz=a)
        if tier >= 4 and r >= 0.22:
            for i in range(0, k, 2):
                a = (i + 0.5) / k * TAU; rr = rad(zb + h * 0.72) + 0.004
                Bt.box(mats['led'], Vector((math.cos(a) * rr, math.sin(a) * rr, zb + h * 0.72)), (0.012, 0.035, 0.035), rz=a)
    # faixa de risco (âmbar/escuro) em bases largas de prédios Lv1
    if not unit and tier < 4 and r >= 0.5 and h <= 0.3:
        k = int(TAU * r / 0.09)
        for i in range(0, k, 2):
            a = i / k * TAU; z = zb + h * 0.5
            Bt.box(mats['hazard'], Vector((math.cos(a) * (rad(z) + 0.004), math.sin(a) * (rad(z) + 0.004), z)), (0.01, 0.05, h * 0.38), rz=a)

def _box_detail(o, sh, mats, tier, unit, Bt, key):
    _, sx, sy, sz, taper, z0 = sh
    if min(sx, sy) < (0.12 if unit else 0.14) or sz < 0.09: return
    zb = 0.0 if z0 else -sz / 2
    zm = zb + sz * 0.5; tk = 1 + (taper - 1) * 0.5
    hx, hy = sx / 2 * tk, sy / 2 * tk
    sr = max(0.010, min(0.022, min(sx, sy) * 0.05)) * (1.3 if unit else 1.0)
    for ax, half, other, rz in ((0, hx, hy, 0.0), (1, hy, hx, math.pi / 2)):
        for sg in (1, -1):
            nrm = Vector((sg, 0, 0)) if ax == 0 else Vector((0, sg, 0))
            tang = Vector((0, 1, 0)) if ax == 0 else Vector((1, 0, 0))
            c = nrm * (half + 0.004) + Vector((0, 0, zm))
            pw, ph = other * 2 * 0.72, sz * 0.66
            # placa sobreposta (leve relevo) + 4 rebites
            for fz in (-1, 1):   # moldura do painel (frisos escuros)
                Bt.box(mats['seam'], c + Vector((0, 0, fz * ph / 2)), (0.012, pw, 0.016), rz=rz)
            for fu in (-1, 1):
                Bt.box(mats['seam'], c + tang * (fu * pw / 2), (0.012, 0.016, ph), rz=rz)
            for u in (-1, 1):
                for v in (-1, 1):
                    Bt.stud(mats['stud'], c + nrm * 0.006 + tang * (u * pw * 0.44) + Vector((0, 0, v * ph * 0.42)), sr)
            # respiros horizontais em faces altas
            if sz >= 0.26 and not unit and (_hash(key + str(ax) + str(sg)) % 3 == 0):
                for j in range(4):
                    Bt.box(mats['seam'], c + nrm * 0.008 + Vector((0, 0, -ph * 0.25 + j * ph * 0.14)), (0.012, pw * 0.55, 0.018), rz=rz)
            # filete luminoso (tier 4+)
            if tier >= 4 and (unit or sz >= 0.2):
                Bt.box(mats['led'], c + nrm * 0.008 + Vector((0, 0, ph * 0.52)), (0.01, pw * 0.8, 0.014), rz=rz)
    # topo: tampa de inspeção / respiro
    if not unit and sx * sy >= 0.08:
        hh = _hash(key)
        cz = zb + sz + 0.005
        if hh % 2: Bt.box(mats['seam'], Vector((sx * 0.12 * taper, -sy * 0.1 * taper, cz + 0.02)), (sx * 0.3 * taper, sy * 0.3 * taper, 0.04))
        else:
            for j in range(3): Bt.box(mats['seam'], Vector((-sx * 0.15 * taper + j * 0.05, 0, cz + 0.012)), (0.025, sy * 0.4 * taper, 0.024))

def detail_pass(root, tier, unit=False, mats=None):
    M = MATS_B
    T = mats or {}
    k = 0 if tier < 4 else 1 if tier < 7 else 2
    base = dict(stud=T.get('trim') or (M['bronze'] if k == 0 else M['steel']),
                seam=M['black'], plate=None, pipe=M['dark'] if k else M['bronze'],
                led=M['amber'] if k == 0 else M['cyan'] if k == 1 else M['quartz'] if tier < 10 else M['goldE'],
                hazard=M['amber'])
    objs = [o for o in _descendants(root) if o.type == 'MESH' and 'nm_shape' in o and not o.get('nm_detail')]
    made = 0
    for o in objs:
        m = o.active_material
        if _is_glow(m) or m is None: continue
        mats = dict(base); mats['plate'] = m
        Bt = _Batch()
        sh = list(o['nm_shape'])
        if sh[0] < 0.5: _cyl_detail(o, sh, mats, tier, unit, Bt)
        else: _box_detail(o, sh, mats, tier, unit, Bt, o.name)
        made += len(Bt.flush(o, o.name[:10]))
    return made

def _descendants(o):
    out = [o]
    for c in o.children: out += _descendants(c)
    return out
