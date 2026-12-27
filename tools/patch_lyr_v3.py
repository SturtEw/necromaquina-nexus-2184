# Heróis refeitos no Blender: troca só os quadros U:<HERO>:* nos dois atlas (1.18.4 Lyr; 1.18.5 Kael e Valeria).
#   - HD: copia packs/sprites_hd_v5 → v6, acrescenta uma página nm_u_N.webp com a Lyr e repõe as chaves U:HERO_LYR:*
#   - padrão: acrescenta web/nm_sprites/nm_u_N.webp (escala 0,5) e atualiza o manifesto embutido no index.html
#   - packs/index.json: sprites_hd ver 6
# uso: python3 tools/patch_lyr_v3.py <ver_origem> <ver_destino> <pasta com units_<HERO>.json e PNGs> [mais pastas...]
#   1.18.4: python3 tools/patch_lyr_v3.py 5 6 bake_lyr
#   1.18.5: python3 tools/patch_lyr_v3.py 6 7 bake_kael bake_valeria   (uma página nova por herói)
import json, os, sys, shutil
from PIL import Image

V_SRC, V_DST = int(sys.argv[1]), int(sys.argv[2])
BAKES = sys.argv[3:]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = os.path.join(REPO, 'web', 'index.html')
PAGE = 2048


def crop(path):
    im = Image.open(path).convert('RGBA')
    bb = im.getchannel('A').point(lambda a: 255 if a > 3 else 0).getbbox()
    return (im.crop(bb), bb) if bb else (None, None)


def collect(BAKE):
    import glob
    js = glob.glob(os.path.join(BAKE, 'units_*.json')); assert len(js) == 1, js
    UNIT = os.path.basename(js[0])[6:-5]
    data = json.load(open(js[0], encoding='utf-8'))
    items = []
    for uk, v in data.items():
        for key, f in v['frames'].items():
            im, bb = crop(os.path.join(BAKE, f['f']))
            assert im is not None, f['f']
            items.append((key, im, bb[0] - f['ax'], bb[1] - f['ay'], f['mz'] or [0, 0]))
    return UNIT, items


def pack_page(items, s, page_idx):
    """Empacota tudo numa página só (assert). Devolve (imagem, {chave: entrada})."""
    tf = (lambda im: im) if s == 1 else (lambda im: im.resize((max(1, (im.size[0] + 1) // 2), max(1, (im.size[1] + 1) // 2)), Image.LANCZOS))
    rows = sorted(((k, tf(im), ox * s, oy * s, [round(mz[0] * s, 1), round(mz[1] * s, 1)]) for k, im, ox, oy, mz in items), key=lambda t: -t[1].size[1])
    page = Image.new('RGBA', (PAGE, PAGE), (0, 0, 0, 0))
    x = y = sh = maxy = 0
    atlas = {}
    for key, im, ox, oy, mz in rows:
        w, h = im.size
        if x + w > PAGE: x = 0; y += sh + 2; sh = 0
        assert y + h <= PAGE, 'Lyr não coube numa página'
        page.paste(im, (x, y))
        atlas[key] = [page_idx, x, y, w, h, round(ox, 2), round(oy, 2), mz]
        x += w + 2; sh = max(sh, h); maxy = max(maxy, y + h)
    return page.crop((0, 0, PAGE, maxy)), atlas


def apply(man, page, atlas, out_dir, UNIT):
    idx = len(man['files_u'])
    fn = 'nm_u_%d.webp' % idx
    assert all(e[0] == idx for e in atlas.values())
    page.save(os.path.join(out_dir, fn), 'WEBP', quality=88, method=6, alpha_quality=100)
    man['files_u'].append(fn)
    old = [k for k in man['atlas_u'] if k.split(':')[1] == UNIT]
    assert set(old) == set(atlas), (len(old), len(atlas))
    man['atlas_u'].update(atlas)
    for t in man['tiers']:
        man['units']['%s_%d' % (UNIT, t)]['hover'] = 0.0      # pés no chão no modelo novo
    return fn


sets = [collect(b) for b in BAKES]
print('quadros', [(u, len(it)) for u, it in sets])

# ---------- HD (pacote novo) ----------
src, dst = os.path.join(REPO, 'packs', 'sprites_hd_v%d' % V_SRC), os.path.join(REPO, 'packs', 'sprites_hd_v%d' % V_DST)
if os.path.exists(dst): shutil.rmtree(dst)
shutil.copytree(src, dst)
man = json.load(open(os.path.join(dst, 'manifest.json'), encoding='utf-8'))
for UNIT, items in sets:
    page, atlas = pack_page(items, 1, len(man['files_u']))
    print('HD', UNIT, apply(man, page, atlas, dst, UNIT), page.size)
json.dump(man, open(os.path.join(dst, 'manifest.json'), 'w'), separators=(',', ':'))

idx = json.load(open(os.path.join(REPO, 'packs', 'index.json'), encoding='utf-8'))
for p in idx['packs']:
    if p['id'] == 'sprites_hd':
        p['ver'] = V_DST; p['base'] = 'packs/sprites_hd_v%d/' % V_DST
        names = ['manifest.json'] + man['files_b'] + man['files_u'] + man.get('files_s', [])
        p['files'] = [{'p': n, 'b': os.path.getsize(os.path.join(dst, n)), 't': 'application/json' if n.endswith('.json') else 'image/webp'} for n in names]
        if 'bytes' in p: p['bytes'] = sum(f['b'] for f in p['files'])
json.dump(idx, open(os.path.join(REPO, 'packs', 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------- padrão (embutido no index.html) ----------
html = open(HTML, encoding='utf-8').read()
tag = 'window.NM_SPRITE_MANIFEST = '
i = html.index(tag) + len(tag)
man_s, end = json.JSONDecoder().raw_decode(html[i:])
for UNIT, items in sets:
    page, atlas = pack_page(items, 0.5, len(man_s['files_u']))
    print('padrão', UNIT, apply(man_s, page, atlas, os.path.join(REPO, 'web', 'nm_sprites'), UNIT), page.size)
html = html[:i] + json.dumps(man_s, separators=(',', ':'), ensure_ascii=False) + html[i + end:]
open(HTML, 'w', encoding='utf-8').write(html)
