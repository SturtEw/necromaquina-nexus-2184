# k40 (1.17.7): menos lixo por quadro (coleta de lixo do JS causava picos "sem causa conhecida")
#  - índice das muralhas só é refeito quando alguma muralha muda (antes: todo quadro)
#  - luz das muralhas (W3): chave, peças e função de desenho guardadas por muralha (antes: recriadas todo quadro)
# Aplica direto em web/index.html (1.17.6). Uso: python3 tools/patch_k40.py
import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'web/index.html'
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:140], s.count(a))
    s = s.replace(a, b)

# 1) índice das muralhas com versão + refeito só quando muda
rep("    function buildWallIndex() { wallIndex = new Map();",
    "    var NMWI = { ver: 0, h: 0, n: -1, arr: null };   // k40\n"
    "    function nmWallIndexMaybe() {\n"
    "      const B = state.buildings; let h = B.length | 0, n = 0;\n"
    "      for (let i = 0; i < B.length; i++) { const b = B[i]; if (b.category === 'WALL' && b.hp > 0) { n++; h = (Math.imul(h, 31) + ((b.gx * 2) | 0) * 977 + ((b.gy * 2) | 0)) | 0; } }\n"
    "      if (h !== NMWI.h || n !== NMWI.n || B !== NMWI.arr) { NMWI.h = h; NMWI.n = n; NMWI.arr = B; buildWallIndex(); }\n"
    "    }\n"
    "    function buildWallIndex() { NMWI.ver++; wallIndex = new Map();")
rep("      drawLightSweep();\n      buildWallIndex();\n      drawCastShadows();",
    "      drawLightSweep();\n      nmWallIndexMaybe();\n      drawCastShadows();")

# 2) luz das muralhas com cache por muralha
a = s.index("        const nb = [];\n        for (const [dx, dy] of [[1, 0], [0, 1]]) { const n = wallIndex.get(wallKey(b.gx + dx, b.gy + dy)); if (n) { if (n.hp < n.maxHp) return _fx28.apply(this, arguments); nb.push(n); } }")
z = s.index("        NMWC.n++;\n      }; }", a) + len("        NMWC.n++;\n      }; }")
old = s[a:z]
assert "const key = 'W3|' + hh" in old and old.count("nmVcDraw(") == 1
new = """        const L = info.L, H = info.bm.h * NM_SZ * info.scl, hc = Math.max(18, H * 0.92), hh = Math.round(hc - 4);
        let C = b.__w3, ok3 = !!C && C.ver === NMWI.ver && C.w === width && C.h === height && C.lv === b.level && C.L === L && C.hh === hh;
        if (ok3) for (let i = 0; i < C.nb.length; i++) if (C.nb[i].level !== C.nbl[i]) { ok3 = false; break; }
        if (!ok3) {
          const nb = [];
          for (const [dx, dy] of [[1, 0], [0, 1]]) { const n = wallIndex.get(wallKey(b.gx + dx, b.gy + dy)); if (n) nb.push(n); }
          const A0 = gp(b.gx, b.gy, 4), top = gp(b.gx, b.gy, H + 2), seed = b.gx * 7 + b.gy * 3;
          const parts = nb.map(n => {
            const B0 = gp(n.gx, n.gy, 4), lv = Math.min(b.level || 1, n.level || 1), ti = lv >= 10 ? 3 : lv >= 7 ? 2 : lv >= 4 ? 1 : 0;
            return { dx: Math.round(B0[0] - A0[0]), dy: Math.round(B0[1] - A0[1]), lv, ti, col: ['0,214,240', '0,240,255', '192,132,252', '255,200,80'][ti] };
          });
          const gx = Math.round(top[0] - A0[0]), gy = Math.round(top[1] - A0[1]), gcol = L >= 7 ? '#FF9500' : '#00F0FF';
          let x0 = Math.min(gx - 12, 0) - 12, y0 = Math.min(gy - 12, -hh - 14), x1 = Math.max(gx + 12, 0) + 12, y1 = 12;
          for (const q of parts) { x0 = Math.min(x0, q.dx - 12); x1 = Math.max(x1, q.dx + 12); y1 = Math.max(y1, q.dy + 12); }
          C = b.__w3 = { ver: NMWI.ver, w: width, h: height, lv: b.level, L, hh, nb, nbl: nb.map(n => n.level), A0, seed, parts, gx, gy, gcol, box: [x0, y0, x1, y1],
            pre: 'W3|' + hh + '|' + gx + ',' + gy + '|' + gcol + '|', post: '|' + parts.map(q => q.dx + ',' + q.dy + ',' + q.lv).join('/'), keys: [], fns: [] };
        }
        for (let i = 0; i < C.nb.length; i++) { const n = C.nb[i]; if (n.hp < n.maxHp) return _fx28.apply(this, arguments); }
        const F = NMK24.F, fi = ((Math.floor(performance.now() / 1000 * 1.8 * F / 3.3) + (C.seed % F)) % F + F) % F;
        const key = C.keys[fi] || (C.keys[fi] = C.pre + fi + C.post);
        const fn = C.fns[fi] || (C.fns[fi] = nmW3Fn(C, fi, F));
        ctx.save(); ctx.globalCompositeOperation = 'lighter'; if (NMZ.fxA < 0.98) ctx.globalAlpha *= NMZ.fxA;
        if (NMK24.fr !== NMZ.frames) { NMK24.fr = NMZ.frames; NMK24.bud = 6; }
        const saved = NMVC.budget; NMVC.budget = NMK24.bud;
        const ok = nmVcDraw(key, C.A0[0], C.A0[1], C.box, fn, false);
        NMK24.bud = NMVC.budget; NMVC.budget = saved; ctx.restore();
        // 1.16.2: sem a imagem pronta, a muralha fica sem a luz por um instante (o desenho vetorial travava o quadro).
        if (!ok) { NMWC.miss++; return; }
        NMWC.n++;
      }; }
    function nmW3Fn(C, fi, F) {   // k40: desenho de uma fase da luz da muralha, criado 1x por fase
      const ph = fi / F * Math.PI * 2, sv = (fi + 0.5) / F;
      return () => {
        for (const q of C.parts) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = Math.min(1, 0.62 + q.lv * 0.045); nmHlbPanel2(q.dx, q.dy, C.hh, q.col, ph, q.ti, sv); ctx.restore(); }
        ctx.save(); ctx.globalCompositeOperation = 'lighter'; gglow(C.gx, C.gy, 11, C.gcol, 0.45); ctx.restore();
      };
    }"""
pre_line = "        const L = info.L, H = info.bm.h * NM_SZ * info.scl, hc = Math.max(18, H * 0.92), tt = performance.now() / 1000;\n"
s = s[:a] + new + s[z:]
assert pre_line in old   # a linha antiga ficava dentro do bloco substituído

code = '''    // ---------- k40 (1.17.7): relatório de lixo por quadro ----------
    { const _pr40 = window.nmPerfReport; window.nmPerfReport = function () {
        const r = _pr40.apply(this, arguments);
        try { r.indice_muralhas = NMWI.ver; if (performance.memory) r.heap_mb = +(performance.memory.usedJSHeapSize / 1048576).toFixed(1); } catch (e) { }
        return r;
      }; }
'''
rep('    function loop(now) {\n', code + '\n    function loop(now) {\n')
rep("const NM_CLIENT_VERSION = '1.17.6';", "const NM_CLIENT_VERSION = '1.17.7';")
open(p, 'w', encoding='utf-8').write(s)
print('k40 ok')
