# k45 (1.18.5): inventário do Editor de Layout rola com o dedo.
# Antes: cada item tem touch-action:none e o pointerdown já começa o arrasto para o mapa,
# então arrastar o dedo na lista nunca rolava; só sobrava a barrinha lateral.
# Agora: depois de 8 px, movimento mais vertical que horizontal = rolar a lista (sem escolher item);
# mais horizontal = arrastar a estrutura para o mapa, como antes. Toque parado continua selecionando.
import os
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'web', 'index.html')
t = open(P, encoding='utf-8').read()

def rep(a, b):
    global t
    assert t.count(a) == 1, a[:80]
    t = t.replace(a, b)

rep("""      const was = LE.pick === k; LE.pick = k; LE.sel = null; leRender();
      LE.dragInv = { k, pid: e.pointerId, x: e.clientX, y: e.clientY, moved: false, was };""",
"""      const inv = document.getElementById('leInv'), prev = LE.pick;
      const was = LE.pick === k; LE.pick = k; LE.sel = null; leRender();
      LE.dragInv = { k, pid: e.pointerId, x: e.clientX, y: e.clientY, moved: false, was, prev, mode: null, inv, st0: inv ? inv.scrollTop : 0 };   // k45""")

rep("""      if (d && e.pointerId === d.pid) { if (Math.hypot(e.clientX - d.x, e.clientY - d.y) > 10) d.moved = true; if (d.moved) {""",
"""      if (d && e.pointerId === d.pid && d.mode !== 'drag') {   // k45: decide entre rolar a lista e arrastar para o mapa
        const dx = e.clientX - d.x, dy = e.clientY - d.y;
        if (!d.mode && Math.hypot(dx, dy) > 8) { d.mode = Math.abs(dy) > Math.abs(dx) ? 'scroll' : 'drag'; if (d.mode === 'scroll') { LE.pick = d.prev; leRender(); } }
        if (d.mode === 'scroll') { if (d.inv) d.inv.scrollTop = d.st0 - dy; e.preventDefault(); return; }
        if (!d.mode) return;
      }
      if (d && e.pointerId === d.pid) { if (Math.hypot(e.clientX - d.x, e.clientY - d.y) > 10) d.moved = true; if (d.moved) {""")

rep("""        LE.dragInv = null;
        const el = document.elementFromPoint(e.clientX, e.clientY);""",
"""        LE.dragInv = null;
        if (d.mode === 'scroll') return;   // k45: foi só rolagem da lista
        const el = document.elementFromPoint(e.clientX, e.clientY);""")

rep("""border: 1px solid #57534e; touch-action: pan-y; }
    .le-inv-h {""",
"""border: 1px solid #57534e; touch-action: pan-y; overscroll-behavior: contain; }
    .le-inv-h {""")

open(P, 'w', encoding='utf-8').write(t)
print('k45 ok')
