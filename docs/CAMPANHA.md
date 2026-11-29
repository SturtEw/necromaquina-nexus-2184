# 📖 Campanha: O Abismo de Kármenor

Campanha PvE com história, na aba **📖 CAMPANHA: O ABISMO DE KÁRMENOR** da Central de Batalha (botão BATALHA).

## Regras
- **Sem custo de busca** e **sem troféus em jogo**: perder ou vencer não mexe no ranking.
- **O escudo da base fica intacto** (as invasões comuns tiram 3 h do escudo; a campanha não).
- As fases abrem em sequência: é preciso pelo menos 1★ na fase anterior.
- **Recompensa de 1º clear**: Hash, Nutrientes, Quantum e Nanites, entregues uma única vez (respeitando a capacidade dos armazéns).
- **Replay**: o saque normal da invasão cai pela metade e não dá Nanites, para não virar fazenda.
- Estrelas: 50% de destruição, Núcleo derrubado e 100%, iguais às invasões comuns. O melhor resultado fica salvo.
- O progresso fica em `state.campaign` (`stars`, `claimed`, `perks`) dentro do save normal da vila.

## Atos e fases

| Fase | Ato | Núcleo rec. | Nome | Destaque |
|---|---|---|---|---|
| 01 | I | 1 | Gueto dos Limpadores de Dutos | Tutorial: 1 torre, Tanque de Extração de Almas |
| 02 | I | 1 | Posto de Triagem dos Coletores | Fogo cruzado de 2 torres |
| 03 | I | 2 | Barricada dos Inquisidores | Primeiro anel de muralha com brechas |
| 04 | II | 3 | Oficina Clandestina do Brix | Libera o **Desmanche de UAP** (+1 UAP grátis em toda invasão) |
| 05 | II | 4 | Pátio das Gárgulas de Ferro | Muralha dupla; kit: 2 Escadas + 1 P.E.M. |
| 06 | II | 4 | Santuário de Quartzo — Andar 89 | Resgate de Lyr (+1.500 Quantum para a Doca III); SAMs |
| 07 | III | 5 | Refinaria de Luz-Líquida | 3 Morteiros Thor |
| 08 | III | 6 | Arquivos da Ruptura | Compartimentos e Torres-Trilho |
| 09 | III | 7 | Cidadela de Forja | Anel duplo; kit: 2 Gás Fortificante + 1 Adrenalina |
| 10 | IV | 8 | Muralha dos Tecno-Pontífices | Três anéis concêntricos |
| 11 | IV | 9 | Núcleo Incandescente da Masmorra | 4 Morteiros + 2 SAMs, Núcleo reforçado |
| 12 | IV | 10 | Ignição do Deus-Máquina | **Chefe final**: Reator (5× HP) com Defesa Integrada, 4 minutos |

Os **kits de UAP** são emprestados só para aquela fase: funcionam mesmo sem Hangar e não gastam a carga do seu Hangar.

## Transmissão de Rádio
Antes de cada fase, um diálogo curto com retratos (tirados dos próprios modelos 2.5D de Kael, Valeria e Lyr; Brix e o Tecno-Pontífice usam emblemas). Toque no texto para completar a frase, ou use ⏭ Pular. A última tela traz o briefing: objetivo, Núcleo recomendado, kit e aviso de replay.

## Onde está no código
- `CAMP_STAGES`: dados de cada fase (layout, recompensa, kit, falas).
- `campLayout(L, fn)`: construtor de layouts no grid 18×18 (`add`, `wall`, `hline`, `vline`, `ring`, `core`).
- Ganchos: `startTacticalRaid` (monta a base da fase), `finishTacticalRaid` (estrelas e recompensas), `onRaidFinished` (sem troféus e sem escudo), `consumeUap` (kit primeiro).
