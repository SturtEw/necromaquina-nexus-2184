# Áudio — trilha 8-bit e efeitos sonoros

Tudo é sintetizado em tempo real com a Web Audio API, sem nenhum arquivo de áudio.

## Mixagem
`Música` e `Efeitos` → `Master` → compressor → saída. O volume de cada barramento é ajustado separadamente em **⚙️ Gráficos, Áudio & Desempenho**, e o botão **🎵** do HUD liga ou desliga só a música. A escolha fica salva no aparelho.

## Trilha (4 canais, emulação de console retrô)
| Canal | Papel |
|---|---|
| Pulso 1 (duty 25%) | melodia: arpejos em Ré menor / menor harmônica (Lá maior com Dó♯) |
| Pulso 2 (duty 12,5% / 50%) | golpes industriais sincopados (terça + quinta) e power chords |
| Triângulo | baixo profundo uma oitava abaixo (e bumbo na batalha) |
| Ruído LFSR (15 bits, modo longo e curto) | chimbal, caixa e "bigorna" industrial |

- **Colônia (108 BPM):** 16 compassos, Dm–Bb–Gm–A–Dm–Bb–F–Gm–E°–A. Sombria, com eco da melodia.
- **Batalha (148 BPM):** 16 compassos, Dm–C–Bb–A… Arpejo em semicolcheias alternado com um gancho heroico, baixo em colcheias e viradas de caixa.
- A troca entre os temas é automática ao entrar e sair de uma invasão, com crossfade de cerca de 1 s.

## Efeitos (afinação aleatória de ±8% e limite de vozes simultâneas)
- **Interface:** micro-clique metálico em todo botão, deslize pneumático ao abrir e fechar janelas, arpejo de moedas e de fluido na coleta, brilho cristalino nas compras com Nanites.
- **Editor e construção:** clique magnético na grade, zumbido em casa inválida, carrilhão ascendente ao encadear muralhas, chiado pneumático ao recolher ou aplicar um layout, acorde ao salvar o layout, solda e chave inglesa dos drones, fanfarra ao terminar uma melhoria.
- **Combate:** cápsula de queda ao mobilizar, e uma assinatura de arma para cada tropa e herói (zap de plasma, estalo eletromagnético, autocanhão duplo, zumbido de sifão, corte de Éter, ronco de espada-serra, sino de cristal). Cada defesa tem o seu disparo (torreta, railgun, morteiro com explosão atrasada, míssil SAM, raio do Núcleo).
- **Explosões e destruição:** sub-grave com estilhaços de ruído filtrado. Ao destruir uma estrutura: gemido metálico, vidro estilhaçando, curto-circuito e escombros. Muralhas de luz se partem com um som próprio.
- **UAPs:** rasante do Scrap-Jet, impacto do canister, descarga e desligamento do P.E.M., chiado dos gases e chocalho metálico das escadas.
- **Fim de invasão:** vinheta de vitória ou derrota.
