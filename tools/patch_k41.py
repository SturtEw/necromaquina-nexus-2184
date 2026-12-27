# k41 (1.18.0): Renderizador WebGL experimental (etapa 1) — insere tools/k41_webgl.js e os ganchos na passada principal.
# Aplica direto em web/index.html (1.17.7). Uso: python3 tools/patch_k41.py
import sys, os
p = sys.argv[1] if len(sys.argv) > 1 else 'web/index.html'
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:140], s.count(a))
    s = s.replace(a, b)
rep("      const renderList = nmRenderList(padTroops);\n",
    "      const nmGA = typeof nmGBegin === 'function' && nmGBegin();   // k41: imagens da passada principal → WebGL\n      const renderList = nmRenderList(padTroops);\n")
rep("      }\n\n      if (gameMode === 'RAID') { activeZones.forEach(drawUapZoneTop);",
    "      }\n      if (nmGA) nmGEnd();\n\n      if (gameMode === 'RAID') { activeZones.forEach(drawUapZoneTop);")
rep("""        <div class="gfx-row"><span>Taxa de Quadros</span>${seg('fps', [[30, '30'], [60, '60'], [90, '90'], [120, '120 FPS']])}</div>""",
    """        <div class="gfx-row"><span>Taxa de Quadros</span>${seg('fps', [[30, '30'], [60, '60'], [90, '90'], [120, '120 FPS']])}</div>
        <div class="gfx-row"><span>Renderizador</span><div class="gfx-seg"><button type="button" class="${window.NMG && NMG.on ? '' : 'on'}" onclick="nmGlToggle(false)">Canvas 2D</button><button type="button" class="${window.NMG && NMG.on ? 'on' : ''}" onclick="nmGlToggle(true)">WebGL (experimental)</button></div></div>""")
rep("const keys = ['atlas', 'vatlas', 'cena2',", "const keys = ['gl', 'atlas', 'vatlas', 'cena2',")
code = open(os.path.join(os.path.dirname(__file__), 'k41_webgl.js'), encoding='utf-8').read()
rep('    function loop(now) {\n', code + '\n    function loop(now) {\n')
rep("const NM_CLIENT_VERSION = '1.17.7';", "const NM_CLIENT_VERSION = '1.18.0';")
open(p, 'w', encoding='utf-8').write(s)
print('k41 ok')
