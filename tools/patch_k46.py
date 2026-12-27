# k46 (1.18.6): Batalhar Online com bases-fantasma (bots) — lado do cliente.
# O servidor (supabase/arena_v5.sql) devolve r.bot = true quando não há jogador real na faixa.
# Aqui: o radar mostra que o alvo é um bot e quanto vale; o relatório marca a batalha como contra bot.
import os
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'web', 'index.html')
t = open(P, encoding='utf-8').read()

def rep(a, b):
    global t
    assert t.count(a) == 1, a[:90]
    t = t.replace(a, b)

rep("""        opp.online = !!r.online; opp.ranked = true; MM.opp = opp;""",
    """        opp.online = !!r.online; opp.ranked = true; opp.bot = !!r.bot; MM.opp = opp;   // k46""")

rep("""          <span class="mm-on ${o.online ? 'on' : ''}">${o.online ? '🟢 ONLINE — vai receber o alerta e pode assistir ao vivo' : '⚫ Offline — a defesa roda sozinha'}</span></div></div>`;""",
    """          ${o.bot ? '<span class="mm-on bot">🤖 Base-fantasma (nenhum jogador do seu nível na faixa) • vitória +4 a +8 🏆, derrota −3 🏆</span>'
                  : `<span class="mm-on ${o.online ? 'on' : ''}">${o.online ? '🟢 ONLINE — vai receber o alerta e pode assistir ao vivo' : '⚫ Offline — a defesa roda sozinha'}</span>`}</div></div>`;""")

rep("""<small>${MM.msg ? pvpEsc(MM.msg) : `Colônias ativas e offline com ±${MM.range} 🏆 e sem Escudo Planetário.`}</small>""",
    """<small>${MM.msg ? pvpEsc(MM.msg) : `Colônias com Núcleo do seu nível (±1), ±${MM.range} 🏆 e sem Escudo Planetário. Se não houver ninguém, entra uma base-fantasma 🤖.`}</small>""")

rep("""        opp.battleId = r.id; opp.defOnline = !!r.online;""",
    """        opp.battleId = r.id; opp.defOnline = !!r.online; opp.bot = !!(r.bot || opp.bot);""")

rep("""        if (box) box.innerHTML = `<div class="cp-sum-h">⚔️ BATALHA RANQUEADA</div><div class="rk-delta""",
    """        if (box) box.innerHTML = `<div class="cp-sum-h">⚔️ BATALHA RANQUEADA${opp.bot ? ' • 🤖 base-fantasma' : ''}</div><div class="rk-delta""")

rep("""        pushLog(stars ? 'Valeria' : 'Brix', `Batalha ranqueada contra ${opp.n}: ${stars}★""",
    """        pushLog(stars ? 'Valeria' : 'Brix', `Batalha ranqueada contra ${opp.n}${opp.bot ? ' (bot)' : ''}: ${stars}★""")

# helperBanner durante a invasão
rep("""<span class="text-rose-300 font-bold">⚔️ BATALHA RANQUEADA</span> • ${pvpEsc(opp.n)} (🏆 ${opp.t}) • ${opp.defOnline""",
    """<span class="text-rose-300 font-bold">⚔️ BATALHA RANQUEADA</span> • ${pvpEsc(opp.n)} (🏆 ${opp.t}) • ${opp.bot ? '🤖 base-fantasma • troféus reduzidos' : opp.defOnline""")

# estilo do selo de bot
rep(""".le-inv-h {""", """.mm-on.bot { color: #c4b5fd; }
    .le-inv-h {""")

open(P, 'w', encoding='utf-8').write(t)
print('k46 ok')
