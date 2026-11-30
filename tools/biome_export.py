import asyncio, sys, json, base64, os
sys.path.insert(0, '/tmp/k11')
from playwright.async_api import async_playwright
from t12 import player
OUT = '/home/claude/biomes'
THEMES = sys.argv[1].split(',') if len(sys.argv) > 1 else ['classic', 'terracotta_steel', 'twilight_quartz', 'amber_oasis']
GRIDS = [(28, 1), (34, 4), (40, 8), (18, 'raid')]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for th in THEMES:
            d = os.path.join(OUT, 'biome_' + th + '_v1'); os.makedirs(d, exist_ok=True)
            meta = {'theme': th, 'ver': 1, 'grids': {}}
            for G, lvl in GRIDS:
                setup = "state.theme='%s'; const n=state.buildings.find(b=>b.category==='CORE'); n.level=%d; alignBaseGrid(); saveState();" % (th, 8 if lvl == 'raid' else lvl)
                A = await player(b, 'B', setup, 1280, 720, False)
                E = A.evaluate; await A.wait_for_timeout(2500)
                if lvl == 'raid':
                    await E("startTacticalRaid()"); await A.wait_for_timeout(1500)
                    await E(f"NM_RAID_THEME='{th}'; NM_TEX_THEME=null; terrainTex=null; desertTile=null; desertPattern=null; nmDecorList.k=''; NMB.sig='';")
                    await A.wait_for_timeout(800)
                r = await E("nmBiomeExport().then(x=>({theme:x.theme,G:x.G,near:x.near,far:x.far}))")
                assert r['theme'] == th and r['G'] == G, (r['theme'], r['G'], th, G)
                gm = {}
                for part in ('near', 'far'):
                    tiles = []
                    for i, t in enumerate(r[part]['tiles']):
                        fn = f'g{G}_{part[0]}_{i}.webp'
                        open(os.path.join(d, fn), 'wb').write(base64.b64decode(t['url'].split(',', 1)[1]))
                        tiles.append([fn, round(t['x'], 2), round(t['y'], 2), round(t['w'], 2), round(t['h'], 2)])
                    gm[part] = {'S': r[part]['S'], 'tiles': tiles}
                meta['grids'][str(G)] = gm
                print(th, G, len(gm['near']['tiles']), len(gm['far']['tiles']), 'errs', A.errs[:2], flush=True)
                await A.context.close()
            json.dump(meta, open(os.path.join(d, 'meta.json'), 'w'), separators=(',', ':'))
            print(th, 'MB', round(sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d)) / 1e6, 2), flush=True)
        await b.close()
asyncio.run(main())
