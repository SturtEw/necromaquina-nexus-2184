# Lyr v3 (Blender, corpo contínuo com esqueleto): troca só os quadros HERO_LYR nos dois atlas.
#   - HD: copia packs/sprites_hd_v5 → v6, acrescenta uma página nm_u_N.webp com a Lyr e repõe as chaves U:HERO_LYR:*
#   - padrão: acrescenta web/nm_sprites/nm_u_N.webp (escala 0,5) e atualiza o manifesto embutido no index.html
#   - packs/index.json: sprites_hd ver 6
# uso: python3 tools/patch_lyr_v3.py <pasta com units_HERO_LYR.json e PNGs>
import json, os, sys, shutil
from PIL import Image

BAKE = sys.argv[1]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = os.path.join(REPO, 'web', 'index.html')
PAGE = 2048
UNIT = 'HERO_LYR'


def crop(path):
    im = Image.open(path).convert('RGBA')
    bb = im.getchannel('A').point(lambda a: 255 if a > 3 else 0).getbbox()
    return (im.crop(bb), bb) if bb else (None, None)


def collect():
    data = json.load(open(os.path.join(BAKE, 'units_%s.json' % UNIT), encoding='utf-8'))
    items = []
    for uk, v in data.items():
        for key, f in v['frames'].items():
            im, bb = crop(os.path.join(BAKE, f['f']))
            assert im is not None, f['f']
            items.append((key, im, bb[0] - f['ax'], bb[1] - f['ay'], f['mz'] or [0, 0]))
    return items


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


def apply(man, page, atlas, out_dir):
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


items = collect()
print('quadros', len(items))

# ---------- HD (pacote v6) ----------
src, dst = os.path.join(REPO, 'packs', 'sprites_hd_v5'), os.path.join(REPO, 'packs', 'sprites_hd_v6')
if os.path.exists(dst): shutil.rmtree(dst)
shutil.copytree(src, dst)
man = json.load(open(os.path.join(dst, 'manifest.json'), encoding='utf-8'))
page, atlas = pack_page(items, 1, len(man['files_u']))
fn = apply(man, page, atlas, dst)
json.dump(man, open(os.path.join(dst, 'manifest.json'), 'w'), separators=(',', ':'))
print('HD', fn, page.size)

idx = json.load(open(os.path.join(REPO, 'packs', 'index.json'), encoding='utf-8'))
for p in idx['packs']:
    if p['id'] == 'sprites_hd':
        p['ver'] = 6; p['base'] = 'packs/sprites_hd_v6/'
        names = ['manifest.json'] + man['files_b'] + man['files_u'] + man.get('files_s', [])
        p['files'] = [{'p': n, 'b': os.path.getsize(os.path.join(dst, n)), 't': 'application/json' if n.endswith('.json') else 'image/webp'} for n in names]
        if 'bytes' in p: p['bytes'] = sum(f['b'] for f in p['files'])
json.dump(idx, open(os.path.join(REPO, 'packs', 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------- padrão (embutido no index.html) ----------
html = open(HTML, encoding='utf-8').read()
tag = 'window.NM_SPRITE_MANIFEST = '
i = html.index(tag) + len(tag)
man_s, end = json.JSONDecoder().raw_decode(html[i:])
page, atlas = pack_page(items, 0.5, len(man_s['files_u']))
fn = apply(man_s, page, atlas, os.path.join(REPO, 'web', 'nm_sprites'))
html = html[:i] + json.dumps(man_s, separators=(',', ':'), ensure_ascii=False) + html[i + end:]
open(HTML, 'w', encoding='utf-8').write(html)
print('padrão', fn, page.size)
