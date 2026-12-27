# k43 (1.18.2): zoom rápido — o chão esticado (sem re-assar) só é usado se cobrir a tela inteira.
# Ao afastar, a imagem esticada ficava menor que a tela: bordas com "arrasto" e decorações sumindo até o zoom parar.
import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'web/index.html'
s = open(p, encoding='utf-8').read()
a = """        if (ok && now - NMK.zMove < 160) {
          const d = RENDER_DPR, s = camZoom / z0;
          ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
          ctx.drawImage(NMB.c, -s * (NMB.pad + d * NMB.bx) + d * camX, -s * (NMB.pad + d * NMB.by) + d * camY, NMB.c.width * s, NMB.c.height * s);"""
b = """        const d43 = RENDER_DPR, s43 = camZoom / (z0 || 1), x43 = -s43 * (NMB.pad + d43 * NMB.bx) + d43 * camX, y43 = -s43 * (NMB.pad + d43 * NMB.by) + d43 * camY;
        const cover = ok && x43 <= 0 && y43 <= 0 && x43 + NMB.c.width * s43 >= canvas.width && y43 + NMB.c.height * s43 >= canvas.height;   // k43
        if (ok && cover && now - NMK.zMove < 160) {
          const d = RENDER_DPR, s = camZoom / z0;
          ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
          ctx.drawImage(NMB.c, x43, y43, NMB.c.width * s, NMB.c.height * s);"""
assert s.count(a) == 1
s = s.replace(a, b)
open(p, 'w', encoding='utf-8').write(s); print('k43 ok')
