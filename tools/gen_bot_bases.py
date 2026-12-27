# Gera supabase/bots.sql: bases-fantasma (bots) para o ⚔️ Batalhar Online, 6 por nível de Núcleo (1–10).
# Usadas pelo nx_find_opponent quando não há jogador real na faixa de troféus e de nível do Núcleo.
# Respeita BUILD_LIMITS do jogo (quantidade por nível do Núcleo) e o tamanho de grade baseGridFor().
# Formato do layout = pvpSnapshot(): {v:1, n, L, g, t, b:[[tpl, nível, gx, gy, 0]]}; HP 0 = o jogo calcula pelo nível.
# uso: python3 tools/gen_bot_bases.py  (determinístico; rode de novo após mudar BUILD_LIMITS)
import json, math, os, random, re, uuid

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
html = open(os.path.join(REPO, 'web', 'index.html'), encoding='utf-8').read()
blk = html[html.index('const BUILD_LIMITS = {'):]
blk = blk[:blk.index('};')]
LIM = {k: json.loads(v) for k, v in re.findall(r'(\w+):\s*(\[[^\]]+\])', blk)}
SIZE = {k: float(v) for k, v in re.findall(r"\n\s+(\w+):\s*\{[^\n]*?size: ([\d.]+)", html[html.index('const BUILD_TEMPLATES = {'):html.index('const CHAPTER_LEVELS')])}
SIZE['CORE'] = 3.0
grid_for = lambda L: 40 if L >= 8 else 34 if L >= 4 else 28
NAMES = ['Sucata Errante', 'Posto Ferrugem', 'Eco de Kármenor', 'Vigia Oxidada', 'Forja Silente', 'Abrigo Cinzento', 'Torre Órfã', 'Ninho de Lata',
         'Relicário Morto', 'Bastião Vazio', 'Colônia Muda', 'Sentinela Velha']
NS = uuid.UUID('6c0d3a5e-2b1f-4b9e-9d1a-4e5f6a7b8c9d')


def make(L, k):
    rnd = random.Random(L * 100 + k)
    g = grid_for(L); c = g / 2
    occ = []   # (x, y, size)

    def free(x, y, s):
        if x - s / 2 < 0.5 or y - s / 2 < 0.5 or x + s / 2 > g - 0.5 or y + s / 2 > g - 0.5: return False
        return all(abs(x - ox) >= (s + os_) / 2 + 0.15 or abs(y - oy) >= (s + os_) / 2 + 0.15 for ox, oy, os_ in occ)

    b = []

    def put(tpl, lvl, x, y):
        s = SIZE[tpl]; x = round(x * 2) / 2; y = round(y * 2) / 2
        if not free(x, y, s): return False
        occ.append((x, y, s)); b.append([tpl, lvl, x, y, 0]); return True

    def ring(tpl, n, r0, lvl_fn, spread=0.6):
        a0 = rnd.random() * math.tau; placed = 0
        for i in range(n):
            for tries in range(60):
                a = a0 + math.tau * (i + rnd.uniform(-0.25, 0.25)) / max(1, n); r = r0 + rnd.uniform(-spread, spread) + tries * 0.12
                if put(tpl, lvl_fn(), c + math.cos(a) * r, c + math.sin(a) * r): placed += 1; break
        return placed

    lv = lambda: max(1, L - (1 if rnd.random() < 0.35 else 0))
    put('CORE', L, c, c)
    n = lambda t: LIM.get(t, [0] * 10)[L - 1]
    # depósitos no anel interno, defesas protegendo o núcleo
    for t, r in (('SERVER', 3.2), ('TANK', 3.2)): ring(t, n(t), r, lv, 0.3)
    R = 5.2 + L * 0.35 + rnd.uniform(-0.3, 0.6)
    for t, r in (('TURRET', R - 1.4), ('RAIL', R - 1.6), ('MORTAR', 2.6), ('SAM', R - 1.2)): ring(t, n(t), r, lv)
    # muralha quadrada ao redor (perímetro com passo 1), compartimentos e anel externo se sobrar muro
    walls = n('WALL'); h = math.floor(R) + 0.5; wl = lambda: max(1, min(10, L - (1 if rnd.random() < 0.5 else 0)))
    pts = []
    x = c - h
    while x <= c + h + 1e-6: pts += [(x, c - h), (x, c + h)]; x += 1
    y = c - h + 1
    while y <= c + h - 1 + 1e-6: pts += [(c - h, y), (c + h, y)]; y += 1
    gaps = set(rnd.sample(range(len(pts)), k=min(len(pts), 2 if L > 2 else 0)))   # brechas
    for i, (x, y) in enumerate(pts):
        if walls <= 0: break
        if i in gaps: continue
        if put('WALL', wl(), x, y): walls -= 1
    if walls > 0:   # cruz interna (compartimentos)
        for d in [i + 0.5 for i in range(-int(h), int(h))]:
            for x, y in ((c + d, c + (2.5 if rnd.random() < 0.5 else -2.5)), (c + (2.5 if d > 0 else -2.5), c + d)):
                if walls <= 0: break
                if put('WALL', wl(), x, y): walls -= 1
    if walls > 0:   # anel externo parcial
        h2 = h + 3; x = c - h2
        while x <= c + h2 and walls > 0:
            for y in (c - h2, c + h2):
                if walls > 0 and put('WALL', wl(), x, y): walls -= 1
            x += 1
    # fora da muralha: coletores, exército, hangar, bastião
    for t, r in (('RIG', R + 2.6), ('RECYCLER', R + 2.6), ('LAB', R + 3.4), ('PAD', R + 3.6), ('UAP_HANGAR', R + 4.2), ('BASTION', R + 4.4)):
        ring(t, n(t), r, lv, 0.8)
    name = NAMES[(L * 7 + k * 5) % len(NAMES)]
    return {'id': str(uuid.uuid5(NS, 'bot-%d-%d' % (L, k))), 'callsign': ('🤖 ' + name)[:16], 'L': L,
            'layout': {'v': 1, 'n': ('🤖 ' + name)[:16], 'L': L, 'g': g, 't': 0, 'b': b}}


bots = [make(L, k) for L in range(1, 11) for k in range(6)]
lines = ['-- Gerado por tools/gen_bot_bases.py — bases-fantasma do Batalhar Online (rode depois do schema.sql)',
         'insert into public.bot_bases (id, callsign, core_level, layout) values']
vals = []
for bt in bots:
    lay = json.dumps(bt['layout'], ensure_ascii=False, separators=(',', ':')).replace("'", "''")
    vals.append("  ('%s', '%s', %d, '%s'::jsonb)" % (bt['id'], bt['callsign'].replace("'", "''"), bt['L'], lay))
lines.append(',\n'.join(vals))
lines.append('on conflict (id) do update set callsign = excluded.callsign, core_level = excluded.core_level, layout = excluded.layout;')
open(os.path.join(REPO, 'supabase', 'bots.sql'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
for L in range(1, 11):
    row = [bt for bt in bots if bt['L'] == L][0]['layout']['b']
    cnt = {}
    for r in row: cnt[r[0]] = cnt.get(r[0], 0) + 1
    print(L, grid_for(L), cnt)
