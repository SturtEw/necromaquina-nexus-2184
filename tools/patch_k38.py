# k38 (1.17.5): chão re-assado sem travar — cenário parado é montado aos poucos (4 ms/quadro) e só com a câmera parada.
# Aplica direto em web/index.html (1.17.4). Uso: python3 tools/patch_k38.py
import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'web/index.html'
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:140], s.count(a))
    s = s.replace(a, b)

# 1) câmera parada = zoom parado E sem arrastar há 300 ms; não força re-assar o chão só para pôr o cenário
rep("      if (!need && zoomStill && !NMB.propsBaked && statics.length) need = true;   // câmera parou: assa o cenário\n",
    "      if (camX !== NMB.lcx || camY !== NMB.lcy) { NMB.lcx = camX; NMB.lcy = camY; NMB.panAt = now; }\n"
    "      const camStill = zoomStill && now - (NMB.panAt || 0) > 300;   // k38\n")

# 2) dentro do re-assar: só o chão; o cenário vai em fatias (abaixo)
old_bake = """        if (zoomStill && statics.length) {
          const real = ctx;
          try {
            const lg = nmBakeLayer(); ctx = lg; lg.setTransform(Z, 0, 0, Z, d * camX + pad, d * camY + pad);
            const ex = 520 * camZoom + 60 + e;
            for (const p of statics) { const w = gridToScreen(p.x ?? p.cx, p.y ?? p.cy), sx = w.x * camZoom + camX, sy = w.y * camZoom + camY; if (sx < -ex || sy < -ex || sx > width + ex || sy > height + ex) continue; drawSceneProp(p); }
            nmBakeLayerFlush(g); NMB.propsBaked = true;
          } catch (err) { NMB.propsBaked = false; }
          finally { ctx = real; g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; }
        }
      }
      ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
      nmBlitGround();"""
new_bake = """        NMB.pj = null;
      }
      // k38: cenário parado montado aos poucos (no máx. 4 ms por quadro); até terminar, segue desenhado ao vivo
      if (!NMB.propsBaked && camStill && statics.length && NMB.key) {
        const g = NMB.c.getContext('2d'), Z = d * camZoom, e = NMB.pad / d;
        if (!NMB.pj || NMB.pj.key !== NMB.key) {
          const ex = 520 * camZoom + 60 + e, L = [];
          for (const p of statics) { const w = gridToScreen(p.x ?? p.cx, p.y ?? p.cy), sx = w.x * camZoom + NMB.bx, sy = w.y * camZoom + NMB.by; if (sx < -ex || sy < -ex || sx > width + ex || sy > height + ex) continue; L.push(p); }
          NMB.pj = { key: NMB.key, L, i: 0 }; nmBakeLayer();
        }
        const pj = NMB.pj, real = ctx, t0 = performance.now(), lg = NMK.lg;
        try {
          ctx = lg; lg.globalAlpha = 1; lg.globalCompositeOperation = 'source-over';
          lg.setTransform(Z, 0, 0, Z, d * NMB.bx + NMB.pad, d * NMB.by + NMB.pad);
          while (pj.i < pj.L.length) { drawSceneProp(pj.L[pj.i++]); if (performance.now() - t0 > 4) break; }
        } catch (err) { pj.i = pj.L.length; }
        finally { ctx = real; }
        NMB.slices = (NMB.slices || 0) + 1;
        if (pj.i >= pj.L.length) { nmBakeLayerFlush(g); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; NMB.propsBaked = true; NMB.pj = null; }
      }
      ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
      nmBlitGround();"""
rep(old_bake, new_bake)

# 3) diagnóstico de picos: quadros > 40 ms e o que aconteceu neles
code = '''    // ---------- k38 (1.17.5): diagnóstico de picos (quadros > 40 ms) ----------
    var NMPK = { n: 0, bake: 0, vc: 0, sa: 0, va: 0, fatia: 0, nada: 0, last: 0, s: null };
    (function nmPkLoop(t) {
      try {
        const c = { b: NMB.bakes, v: NMVC.builds, sa: window.NMSA ? NMSA.builds : 0, va: window.NMVA ? NMVA.builds : 0, f: NMB.slices || 0 };
        if (NMPK.s && NMPK.last && t - NMPK.last > 40 && document.visibilityState === 'visible') {
          NMPK.n++; let any = 0;
          if (c.b !== NMPK.s.b) { NMPK.bake++; any = 1; }
          if (c.v !== NMPK.s.v) { NMPK.vc++; any = 1; }
          if (c.sa !== NMPK.s.sa) { NMPK.sa++; any = 1; }
          if (c.va !== NMPK.s.va) { NMPK.va++; any = 1; }
          if (c.f !== NMPK.s.f) { NMPK.fatia++; any = 1; }
          if (!any) NMPK.nada++;
        }
        NMPK.s = c; NMPK.last = t;
      } catch (e) { }
      requestAnimationFrame(nmPkLoop);
    })(0);
    { const _pr38 = window.nmPerfReport; window.nmPerfReport = function () {
        const r = _pr38.apply(this, arguments);
        try { r.picos = `${NMPK.n} quadros >40 ms • chão ${NMPK.bake} • bitmaps ${NMPK.vc} • atlas cena ${NMPK.sa} • atlas vetorial ${NMPK.va} • fatia cenário ${NMPK.fatia} • sem causa conhecida ${NMPK.nada}`; } catch (e) { }
        return r;
      }; }
'''
rep('    function loop(now) {\n', code + '\n    function loop(now) {\n')
rep("const NM_CLIENT_VERSION = '1.17.4';", "const NM_CLIENT_VERSION = '1.17.5';")
open(p, 'w', encoding='utf-8').write(s)
print('k38 ok')
