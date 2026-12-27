# Multijogador — ⚔️ Batalhar Online (1.4.0)

O botão **⚔️ BATALHA** abre a Central de Batalha com três abas:

| Aba | Troféus | O que é |
|---|---|---|
| 📖 Campanha: O Abismo de Kármenor | ❌ | 12 fases PvE com história (recursos, XP e recompensa de 1º clear) |
| ⚔️ **Batalhar Online** | ✅ **único modo ranqueado** | Partida contra a base real de outro jogador |
| 🤖 Postos da IA • treino | ❌ | Invasão aleatória contra a IA (recursos e XP) |

O antigo código de amigo (`NXB1-…`) saiu da interface; agora o Batalhar Online encontra o oponente sozinho.

## Como funciona uma partida ranqueada
1. **Batalhar Online** abre o radar *Procurando Oponente…*. Ele busca colônias (online ou offline) com **±150 troféus** e **sem Escudo Planetário**. Se não houver ninguém, a faixa dobra automaticamente (até ±1000).
2. **⏭ Próximo Alvo** troca o oponente por uma taxa pequena de Hash Credits (25 + 25 × nível do Núcleo). **✕ Cancelar Busca** fecha o radar.
3. Ao **⚔️ Atacar**, o servidor trava a base do defensor por 4 minutos (ninguém mais ataca ao mesmo tempo) e derruba o escudo de quem ataca.
4. Durante a invasão, o aparelho do atacante envia um quadro ao vivo a cada 0,5 s: vida das estruturas, posição das tropas, UAPs e tempo.
5. Se o defensor estiver **online**, em até 6 s aparece o alerta vermelho **[ ⚠️ ALERTA DE INVASÃO: SUA BASE ESTÁ SOB ATAQUE! ]** com **[ 👁️ VER ATAQUE AO VIVO ]**. O modo espectador é só leitura: dá para mover a câmera, mas não interferir.
6. No fim, o **servidor** calcula os troféus:
   - **Vitória (1–3★):** +8 por estrela, ajustado pela diferença de troféus (mínimo 6, máximo 40). O defensor perde o mesmo valor.
   - **Derrota (0★):** −6 a −20 para o atacante; o defensor ganha até +12.
   - **Escudo do defensor:** 8 h (3★ ou ≥ 90%) ou 4 h (1–2★).
7. Os dois veem o resultado: o atacante no relatório da invasão; o defensor no relatório do espectador ou no registro **🛡️ Defesas da sua base**.

A base que os outros atacam é o **layout Em Uso** (Centro de Edição de Layouts).

## Busca por nível e bases-fantasma (1.18.6)
- A busca só considera colônias com **Núcleo ±1** do seu e troféus na faixa atual (a faixa começa em ±150 e dobra até ±1000).
- Sem ninguém na faixa e com faixa **≥ ±300**, o servidor devolve uma **base-fantasma** (`public.bot_bases`) do mesmo nível do Núcleo: 6 por nível, geradas por `tools/gen_bot_bases.py` respeitando `BUILD_LIMITS`.
- Contra bot: vitória +4/+6/+8 🏆 (1/2/3★), derrota −3 🏆; sem escudo, trava ou alerta. A tabela `bot_bases` não é legível pelo cliente; só as funções a usam.
- Para atualizar o servidor: rode `supabase/arena_v5.sql` e depois `supabase/bots.sql` no SQL Editor (os dois são idempotentes).

## Ligar o servidor (uma vez, cerca de 10 minutos)
1. Crie um projeto gratuito em **supabase.com** (região *South America (São Paulo)*).
2. Em **Authentication → Sign In / Providers**, ligue **Allow anonymous sign-ins**.
3. Em **SQL Editor → New query**, cole **todo** o [`supabase/schema.sql`](../supabase/schema.sql) e clique em **Run**. O arquivo é idempotente: pode rodar de novo a cada versão.
4. Em **Project Settings → API**, copie a **Project URL** e a chave **anon / public**. Nunca use a chave `service_role` no jogo.
5. No `version.json` do GitHub, adicione:
   ```json
   "pvp": { "supabaseUrl": "https://SEU-PROJETO.supabase.co", "anonKey": "eyJ...SUA-CHAVE-ANON" }
   ```
6. Faça o commit. Na próxima abertura, todos os jogadores com a 1.4.0 ou mais nova veem o Batalhar Online conectado, sem reinstalar.

## Segurança e limites
- Troféus, escudo e trava de ataque só mudam pelas funções do servidor (`nx_publish`, `nx_presence`, `nx_find_opponent`, `nx_start_battle`, `nx_finish_battle`). O cliente não tem permissão de escrever nessas colunas.
- O resultado da batalha ainda é simulado no aparelho de quem ataca. O servidor limita estrelas (0–3), destruição (0–100%), troféus por partida e 30 ataques por hora.
- Batalhas abandonadas (app fechado no meio) fecham sozinhas depois de 2 minutos sem quadros.
- A transmissão ao vivo usa uma linha por batalha (sem histórico de quadros), menos de 16 KB.
