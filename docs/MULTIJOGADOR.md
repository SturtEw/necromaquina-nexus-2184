# Multijogador

O jogo tem dois modos multijogador. Os dois ficam no botão **⚔️ BATALHA**, na Central de Batalha.

## 1. 🤝 Desafio de Amigo (já funciona, sem servidor)
- Cada jogador abre *Desafio de Amigo* e toca em **Copiar código**. O código (`NXB1-…`, menos de 1 KB) descreve só a base: posições e níveis das estruturas.
- Envie o código por WhatsApp, Discord etc. Quem recebe cola o código e toca em **Atacar base**. A batalha acontece contra a base real do amigo.
- Todo código recebido é validado antes de ser usado: estruturas conhecidas, limites de nível, tamanho e posição, e exatamente um Núcleo.

## 2. 🌐 Arena Online (precisa de um servidor gratuito no Supabase)
É multijogador assíncrono, como no Clash of Clans:
- Ao abrir o jogo, cada jogador publica a própria base.
- A Arena encontra bases de jogadores reais com Núcleo de nível parecido.
- Depois do ataque, o defensor vê no registro quem atacou, com estrelas e % de destruição, e ganha ou perde troféus na próxima vez que abrir o jogo.
- Recursos não são roubados de verdade: o saque vem do servidor do próprio atacante, e ninguém perde a vila.

### Como ligar (uma vez, cerca de 10 minutos)
1. Crie uma conta e um projeto gratuito em **supabase.com** (região *South America (São Paulo)*).
2. Em **Authentication → Sign In / Providers**, ligue **Allow anonymous sign-ins**. Os jogadores entram sem e-mail nem senha.
3. Em **SQL Editor → New query**, cole o conteúdo de [`supabase/schema.sql`](../supabase/schema.sql) e clique em **Run**.
4. Em **Project Settings → API**, copie a **Project URL** e a chave **anon / public**. A anon é pública por design: a segurança vem das regras de RLS do `schema.sql`. **Nunca** use a chave `service_role` no jogo.
5. No GitHub, edite o `version.json` e adicione:
   ```json
   "pvp": { "supabaseUrl": "https://SEU-PROJETO.supabase.co", "anonKey": "eyJ...SUA-CHAVE-ANON" }
   ```
6. Faça o commit. Na próxima abertura, todos os jogadores com a versão 1.2.0 ou mais nova passam a ver a Arena conectada, sem reinstalar nada.

### Limites (honestos)
- O jogo calcula a batalha no aparelho de quem ataca. Um jogador experiente poderia falsificar um resultado, mas o servidor limita estrelas (0–3), destruição (0–100%), variação de troféus (±50) e ataques (30 por hora).
- O plano gratuito do Supabase suporta milhares de jogadores nesse modelo, porque cada base tem menos de 32 KB.
