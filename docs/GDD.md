# GDD — NECROMÁQUINA: O EVANGELHO DA FERRUGEM (Protocol: Nexus 2184)

Jogo de estratégia de base isométrico (estilo Clash of Clans) num mundo dungeon-punk pós-Ruptura. É um único `web/index.html`, com canvas 2D e sprites 3D/2.5D pré-renderizados em `web/nm_sprites/`. Roda no navegador e no Android, numa WebView nativa.

## Loop principal
1. **Colônia:** produzir Hash (Rigs) e Bio (Recicladores), guardar recursos em Servidores e Tanques, evoluir o Núcleo (Nv. 1–10) e expandir o território (28 → 34 → 40 casas).
2. **Exército:** recrutar tropas, evoluí-las no Laboratório Neural e preparar UAPs no Hangar de Síntese Tática.
3. **Invasão:** mobilizar tropas, heróis e UAPs contra uma colônia inimiga, com 0–3 estrelas e saque.
4. **Heróis:** ficam no Bastião dos Renegados, com evolução por Quantum, modos Guarda e Standby e recuperação de vida.

## Conteúdo
| Grupo | Itens |
|---|---|
| Recursos | Rig de Mineração, Reciclador de Bio-Lodo, Servidor Mainframe, Tanque Crio-Nutriente |
| Defesas | Torreta, Railgun, Morteiro de Plasma Thor, SAM antiaéreo, Defesa Integrada do Núcleo (Nv. 10) |
| Muralhas | Pilares de Luz Sólida com campo hexagonal (seleção em lote, desconto por linha) |
| Tropas | Autômato Sucateiro, Cyber-Sniper, Heavy Siege Mech, Rato-Coletor, Thermite Breacher, Plasma Caster, VTOL Bomber, Nano-Repair Drone, TITAN-X Juggernaut |
| Heróis | Kael (Véu de Luz-Líquida), Valeria (Protocolo Sem-Medo), Lyr (Abraço da Masmorra) |
| UAPs | P.E.M., Gás Fortificante, Escadas de Escalada, Gás de Adrenalina (Scrap-Jet) |

## Sistemas técnicos
- **Boot progressivo em 5 etapas:** manifesto OTA, texturas, atlas, sintetizador e primeiro quadro. Tudo roda com pausas de quadro (`requestIdleCallback`) para não haver picos de RAM.
- **Gráficos:** predefinições Desempenho, Equilibrado e Máxima. Escala de resolução, FPS, sombras, partículas e modelos HD ou clássicos.
- **Áudio:** sintetizador chiptune de 4 canais e mais de 45 efeitos procedurais (veja `docs/AUDIO.md`).
- **Salvamento:** `localStorage`, com espelho em IndexedDB e Preferences no Android. A origem fixa da WebView preserva o progresso entre atualizações.
- **Atualizações:** veja `docs/ATUALIZACOES.md`.
