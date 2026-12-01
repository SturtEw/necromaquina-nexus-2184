# Recorta os quadros do bake (renderizados em 2x) e empacota DOIS conjuntos de atlas:
#   OUT/std  → escala padrão (KB 2) — vai no pacote base do jogo
#   OUT/hd   → escala 2x (KB 4)     — pacote opcional "Dados Extras HD"
# uso: python3 nm_pack.py <pasta bake> <pasta saída> <old_manifest_meta.json>
import json, os, sys, glob
from PIL import Image
BAKE, OUT, OLD = sys.argv[1], sys.argv[2], sys.argv[3]
PAGE = 2048
old = json.load(open(OLD, encoding='utf-8'))

def crop(path):
    im = Image.open(path).convert('RGBA'); bb = im.getchannel('A').point(lambda a: 255 if a > 3 else 0).getbbox()
    if not bb: return None, None
    return im.crop(bb), bb

def half(im):
    w, h = im.size
    return im.resize((max(1, (w + 1) // 2), max(1, (h + 1) // 2)), Image.LANCZOS)

def scaled(f):
    def g(im):
        w, h = im.size
        return im.resize((max(1, round(w * f)), max(1, round(h * f))), Image.LANCZOS)
    return g

def pack(items, prefix, out):
    items = sorted(items, key=lambda t: -t[1].size[1])
    pages, atlas = [], {}
    x = y = sh = maxy = 0; page = Image.new('RGBA', (PAGE, PAGE), (0, 0, 0, 0)); pi = 0
    for key, im, ox, oy, extra in items:
        w, h = im.size
        if x + w > PAGE: x = 0; y += sh + 2; sh = 0
        if y + h > PAGE:
            pages.append(page.crop((0, 0, PAGE, maxy))); page = Image.new('RGBA', (PAGE, PAGE), (0, 0, 0, 0)); pi += 1; x = y = sh = maxy = 0
        page.paste(im, (x, y)); e = [pi, x, y, w, h, round(ox, 2), round(oy, 2)]
        if extra is not None: e.append(extra)
        atlas[key] = e
        x += w + 2; sh = max(sh, h); maxy = max(maxy, y + h)
    pages.append(page.crop((0, 0, PAGE, maxy)))
    files = []
    for i, p in enumerate(pages):
        fn = '%s_%d.webp' % (prefix, i); p.save(os.path.join(out, fn), 'WEBP', quality=88, method=6, alpha_quality=100); files.append(fn)
    return atlas, files

TIER_OF = lambda L: 10 if L >= 10 else 7 if L >= 7 else 4 if L >= 4 else 1
# ---------- coleta (2x) ----------
U, Bi, bmeta, umeta = [], [], {}, {}
for jf in sorted(glob.glob(os.path.join(BAKE, 'u', 'units_*.json'))):
    for uk, v in json.load(open(jf, encoding='utf-8')).items():
        o = old.get('units', {}).get(uk, {})
        umeta[uk] = {'air': v['meta']['air'], 'hover': o.get('hover', 0.0), 'aura': o.get('aura')}
        for key, f in v['frames'].items():
            im, bb = crop(os.path.join(BAKE, 'u', f['f']))
            if im is not None: U.append((key, im, bb[0] - f['ax'], bb[1] - f['ay'], f['mz'] or [0, 0]))
Bsrc = {}
for jf in sorted(glob.glob(os.path.join(BAKE, 'b', 'build_*.json'))):
    for key, v in json.load(open(jf, encoding='utf-8')).items(): Bsrc[key] = v
seen_b = set()
for key, v in Bsrc.items():
        bmeta[key] = v['meta']
        for k2, fn in [('B:' + key, v['B'])] + [('A:%s:%d' % (key, i), f) for i, f in enumerate(v['A'])] + [('H:%s:%d' % (key, i), f) for i, f in enumerate(v['H'])]:
            im, bb = crop(os.path.join(BAKE, 'b', fn))
            if im is not None: Bi.append((k2, im, bb[0] - v['ax'], bb[1] - v['ay'], None))

def build(scale, out, KB, BS=None):
    os.makedirs(out, exist_ok=True)
    s = 1.0 if scale == 1 else 0.5
    tf = (lambda im: im) if scale == 1 else half
    man = {'KB': KB, 'KU_BASE': KB, 'dirs': [-135, -90, -45, 0, 45], 'tiers': [1, 5, 9], 'clips': {'idle': 2, 'walk': 4, 'attack': 3},
           'game_units': old['game_units'], 'textures': old.get('textures', []), 'units': {}, 'buildings': {}, 'files_s': [], 'atlas_s': {}, 'hd': scale == 1}
    for uk, m in umeta.items(): man['units'][uk] = dict(m, k=KB)
    items = [(k, tf(im), ox * s, oy * s, [round(mz[0] * s, 1), round(mz[1] * s, 1)]) for k, im, ox, oy, mz in U]
    man['atlas_u'], man['files_u'] = pack(items, 'nm_u', out)
    # construções: escala própria (std 0,6 → KBB 2,4) para ficarem nítidas com o aumento de 1,2× no jogo
    bs = BS or s; btf = tf if bs == s else scaled(bs)
    if bs != s: man['KBB'] = round(KB * bs / s, 3)
    items = [(k, btf(im), ox * bs, oy * bs, None) for k, im, ox, oy, _ in Bi]
    ab, man['files_b'] = pack(items, 'nm_b', out)
    man['atlas_b'] = {}
    for arch in sorted(set(k.rsplit('_', 1)[0] for k in bmeta)):
        for L in range(1, 11):
            src = '%s_%d' % (arch, L) if '%s_%d' % (arch, L) in bmeta else '%s_%d' % (arch, TIER_OF(L))   # muralhas têm os 10 níveis
            if src not in bmeta: continue
            dst = '%s_%d' % (arch, L)
            man['buildings'][dst] = bmeta[src]
            for k, e in ab.items():
                parts = k.split(':')
                if parts[1] == src: man['atlas_b'][':'.join([parts[0], dst] + parts[2:])] = e
    json.dump(man, open(os.path.join(out, 'manifest.json'), 'w'), separators=(',', ':'))
    sz = sum(os.path.getsize(os.path.join(out, f)) for f in man['files_u'] + man['files_b'])
    print(out, 'units', len(man['atlas_u']), man['files_u'], 'build', len(man['atlas_b']), man['files_b'], 'MB', round(sz / 1e6, 2))

build(2, os.path.join(OUT, 'std'), 2.0, BS=0.6)
build(1, os.path.join(OUT, 'hd'), 4.0)
