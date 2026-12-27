# k39 (1.17.6): bitmaps do cenário sem leitura de pixels (getImageData) quando o tamanho já é conhecido + teto de 3 ms/quadro
# Aplica direto em web/index.html (1.17.5). Uso: python3 tools/patch_k39.py
import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'web/index.html'
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:140], s.count(a))
    s = s.replace(a, b)

# 1) montagem rápida: caixa confiável (muralhas W3, cenário animado K, bandeiras SF) → canvas na GPU, sem getImageData nem recorte
rep("""    function nmVcBuild(ax, ay, box, fn, world, Z) {
      let b = box.slice();""",
"""    function nmVcBuild(ax, ay, box, fn, world, Z) {
      if (NMVC.fast) {   // k39
        const b = box, W = Math.ceil((b[2] - b[0]) * Z) + 4, H = Math.ceil((b[3] - b[1]) * Z) + 4;
        if (W * H > 3.2e6 || W < 1 || H < 1) return null;
        const c = document.createElement('canvas'); c.width = W; c.height = H;
        const g = c.getContext('2d');
        g.setTransform(Z, 0, 0, Z, 2 - b[0] * Z, 2 - b[1] * Z); if (world) g.translate(-ax, -ay);
        const real = ctx; NMVC.bake = true;
        try { ctx = g; fn(); } catch (err) { return null; } finally { ctx = real; NMVC.bake = false; }
        NMVC.fastN = (NMVC.fastN || 0) + 1;
        return { c, Z, ox: b[0] - 2 / Z, oy: b[1] - 2 / Z, w: W / Z, h: H / Z, px: W * H, used: 0 };
      }
      let b = box.slice();""")

# 2) quem chama decide o modo rápido pela chave; teto de tempo: depois da 1ª montagem do quadro, só monta se gastou < 3 ms
rep("""        if (NMVC.budget > 0) {
          NMVC.budget--; NMVC.builds++;
          const ne = nmVcBuild(ax, ay, box, fn, world, Z);""",
"""        if (NMVC.msFr !== NMZ.frames) { NMVC.msFr = NMZ.frames; NMVC.msF = 0; NMVC.nF = 0; }
        if (NMVC.budget > 0 && (NMVC.nF === 0 || NMVC.msF < 3)) {
          NMVC.budget--; NMVC.builds++; NMVC.nF++;
          const t39 = performance.now();
          NMVC.fast = typeof key === 'string' && (key.startsWith('W3|') || key.startsWith('SF|') || (key.charCodeAt(0) === 75 && key.charCodeAt(1) >= 48 && key.charCodeAt(1) <= 57));
          let ne; try { ne = nmVcBuild(ax, ay, box, fn, world, Z); } finally { NMVC.fast = false; }
          NMVC.msF += performance.now() - t39;""")

# 3) muralhas: montagem agora é barata → até 6 por quadro (antes 2)
rep("NMVC.budget = NMWB.n < 2 ? 20 : 0;", "NMVC.budget = NMWB.n < 6 ? 20 : 0;")

code = '''    // ---------- k39 (1.17.6): relatório da montagem de bitmaps ----------
    { const _pr39 = window.nmPerfReport; window.nmPerfReport = function () {
        const r = _pr39.apply(this, arguments);
        try { r.bitmaps_rapidos = NMVC.fastN || 0; } catch (e) { }
        return r;
      }; }
'''
rep('    function loop(now) {\n', code + '\n    function loop(now) {\n')
rep("const NM_CLIENT_VERSION = '1.17.5';", "const NM_CLIENT_VERSION = '1.17.6';")
open(p, 'w', encoding='utf-8').write(s)
print('k39 ok')
