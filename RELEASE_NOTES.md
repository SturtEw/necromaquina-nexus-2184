## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.18.6

### ⚔️ Batalhar Online: oponentes do seu nível
- A busca agora só encontra colônias com **Núcleo do seu nível (±1)** e troféus na faixa (a mesma patente). Antes contava só os troféus.

### 🤖 Bases-fantasma quando não há ninguém
- Se ninguém do seu nível estiver disponível, a partir da faixa de ±300 🏆 o radar traz uma **base-fantasma** gerada no servidor, com o **mesmo nível do seu Núcleo**. São 6 bases diferentes por nível, com a quantidade de estruturas e muralhas que aquele nível permite.
- O radar avisa que o alvo é um bot. A partida conta para o ranking, mas vale menos: **vitória +4 / +6 / +8 🏆** (1/2/3★) e **derrota −3 🏆**. Ninguém perde troféus, escudo ou alerta do outro lado.
- Jogador real continua tendo prioridade: o bot só aparece quando a busca não acha ninguém na faixa.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.18.5

### ⚔️ Kael e Valeria com os modelos novos
- Os dois agora usam os modelos refeitos no Blender (os mesmos da vitrine), com os pés no chão, nas 5 direções e nos 3 níveis de herói, parados, andando e atacando.
- As cores saem com a mesma curva da Lyr nova, sem desbotar.
- O pacote **Modelos HD** passa para a **versão 7**, com os três heróis novos em alta resolução. Atualize no quadro **Dados Extras HD**, nas configurações do perfil.

### 📦 Editor de Layout: inventário com rolagem pelo dedo
- Antes, encostar numa construção da lista já começava a arrastá-la para o mapa, então não dava para rolar a lista com o dedo; sobrava só a barrinha lateral.
- Agora o jogo olha a direção do gesto: **para cima ou para baixo rola a lista**, **para o lado leva a estrutura ao mapa**, e um toque parado escolhe a estrutura como antes.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.18.4

### 💎 Lyr refeita
- Modelo novo no Blender, seguindo a folha de referência: corpo de cristal **contínuo** (sem as juntas em bola), braços e pernas mais finos e quadril um pouco mais largo.
- Os braços e as pernas se dobram com o corpo junto nas animações de andar e atacar, sem abrir costuras.
- Cristais em violeta vivo com brilho interno, que contrastam com o corpo lilás-escuro e continuam legíveis no zoom do jogo.
- Olhos maiores, orelhas mais longas, rosado nas bochechas e fragmentos flutuantes em losango.
- Os pés ficam no chão (antes ela flutuava um pouco).

### 📦 Pacote Modelos HD
- O pacote passa para a **versão 6**, com a Lyr nova em alta resolução. Quem já tem o pacote verá a atualização no quadro **Dados Extras HD**, nas configurações do perfil.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.18.3

### ⚡ WebGL é o padrão
- Teste da 1.18.2 com WebGL: **60–61 FPS em todas as chaves** do teste automático, inclusive com sprites HD e DPR 2,64. O quadro sai em 1 lote para a placa de vídeo.
- O WebGL passa a ser o renderizador padrão. Para voltar: **Configurações › Gráficos › Renderizador › Canvas 2D** (a escolha fica salva).

### 🌵 Decorações sem sumir ao arrastar
- As decorações paradas eram "assadas" na imagem do chão, que só cobre a tela mais uma margem. Ao arrastar rápido, as que entravam pela borda sumiam até o chão ser refeito. No WebGL, algumas também deixavam de aparecer depois de assadas.
- Com WebGL, elas passam a ser desenhadas **ao vivo** a cada quadro, a partir do atlas, no mesmo lote único. Custa pouco na placa de vídeo e acaba com o sumiço.
- No Canvas 2D continua como antes (assadas no chão).

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.18.2

### 🧪 WebGL etapa 2: o quadro inteiro em 1 lote
- Teste da 1.18.1: o WebGL segurou **61 FPS em todas as chaves** do teste automático, mesmo com 28% mais pixels, enquanto o Canvas 2D caía para 45–50. Os picos caíram de 314 para 171.
- Mesmo assim, cada quadro ia em ~350 lotes para a GPU, com 205 texturas.
- **Atlas único na GPU** para imagens de até 256 px (brilhos, pontos, bitmaps avulsos): vira uma textura só.
- **Até 8 texturas por lote**: cada vértice diz de qual textura lê, então prédios, muralhas, cenário e brilhos cabem no mesmo lote.
- **Brilho aditivo sem trocar a mistura**: com alfa pré-multiplicado, o brilho soma cor sem cobrir o que está embaixo. Isso também corrige um leve escurecimento que o modo aditivo antigo causava na camada.
- Teste de bancada: **224 → 1 lote por quadro**, imagem igual à do Canvas 2D.

### 🔍 Zoom rápido sem bordas arrastadas
- Durante o zoom, o jogo estica a imagem pronta do chão (com as decorações paradas) para não refazê-la a cada quadro. Ao afastar rápido, essa imagem ficava menor que a tela: as bordas mostravam um "arrasto" e as decorações de fora sumiam até o zoom parar.
- Agora a imagem esticada só é usada quando cobre a tela inteira. Fora disso o chão é refeito na hora (desde a 1.17.5 isso custa poucos ms).

- Próxima etapa do WebGL: passar o chão e as sombras para a GPU juntos, eliminando a camada 2D de baixo.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.18.1

### 🧪 WebGL experimental: correção da queda para 13 FPS
- Relatório da 1.18.0 com WebGL ligado: **13 FPS**, quadro de 88 ms, mas o JavaScript gastava só 11,8 ms. Ou seja, a placa de vídeo estava esperando.
- Causa: cada um dos 354 lotes por quadro reenviava o buffer de vértices, e o driver do celular parava a GPU a cada envio.
- Agora os vértices do quadro inteiro vão **numa única vez**, e cada lote é desenhado a partir de um trecho desse buffer.
- Uma textura já usada no quadro não é mais reenviada no meio dele (no máximo 2 envios por quadro).
- O padrão continua **Canvas 2D**.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.18.0

### 🧪 Renderizador WebGL experimental — etapa 1
- Primeira etapa da migração para WebGL: **todas as imagens da passada principal** (prédios, muralhas, unidades, cenário pronto, brilhos) vão para a placa de vídeo em lote, na mesma ordem de profundidade.
- Camadas, de baixo para cima: Canvas 2D (fundo, chão, sombras) → WebGL (imagens) → Canvas 2D de cima (linhas, formas, barras de vida, seleção).
- Desligado por padrão. Para ligar: **Configurações › Gráficos › Renderizador › WebGL (experimental)**.
- Limitação conhecida: o que ainda é desenho vetorial dentro da passada (alguns traços de unidades e do cenário) aparece por cima das imagens.
- O teste automático mede as duas formas: a chave `gl` liga o WebGL. O relatório ganhou o campo `webgl` (imagens e lotes por quadro, texturas, envios).
- Próximas etapas: juntar brilhos e efeitos num atlas único (menos lotes), passar o chão e as muralhas para a GPU e depois os traços vetoriais.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.17.7

### ♻️ Menos lixo de memória por quadro
- Relatório da 1.17.6: **59 FPS**, p95 34 ms, muralhas sem imagem pronta caíram para 21%. Dos picos restantes, 188 eram "sem causa conhecida".
- Medição da memória alocada por quadro: o jogo criava ~945 KB de objetos temporários por quadro, o que força a coleta de lixo do JavaScript várias vezes por segundo.
- O índice das muralhas era refeito a cada quadro: agora só quando alguma muralha muda.
- A luz de cada muralha recriava chave de texto, listas e função de desenho a cada quadro: agora fica guardada por muralha e fase.
- Resultado no teste de bancada: **945 → 655 KB por quadro** (-31%).
- Relatório ganhou `heap_mb` e `indice_muralhas`.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.17.6

### 🧱 Imagens do cenário sem travar
- Relatório da 1.17.5: p95 caiu de 65 para **37 ms** e a montagem do chão de 113 para **5 ms**. Dos 179 picos, 89 vinham de bitmaps sendo refeitos, e as muralhas ficavam sem a imagem pronta em 9.000 de 19.500 quadros.
- Causa: cada imagem pronta era desenhada na CPU e depois lida pixel a pixel (`getImageData`) para cortar as bordas. Com DPR 2,64 isso custa dezenas de milissegundos nas peças grandes.
- Muralhas, peças animadas do cenário e bandeiras já têm o tamanho conhecido, então passam a ser montadas **direto na placa de vídeo**, sem leitura de pixels. Até 6 muralhas por quadro (antes 2).
- As demais imagens respeitam um teto de **~3 ms** de montagem por quadro.
- Teste de bancada: muralhas sem a imagem pronta caíram de **57% para 17%** dos quadros e as montagens de 579 para 327.
- Relatório ganhou `bitmaps_rapidos`.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.17.5

### 🧊 Câmera sem travadas
- Relatório da 1.17.4: o teste automático deu **60 FPS** na base pesada e `resolucao_trocas` 0, mas ainda havia picos (p95 65 ms) e `ultimo_bake_ms` de **113 ms** em 9 montagens do chão.
- Causa: ao arrastar a câmera ~150 px, o chão era refeito e, junto, todo o cenário parado era redesenhado no mesmo quadro.
- Agora o chão é refeito na hora e o cenário parado é montado **aos poucos** (no máximo 4 ms por quadro) e **só com a câmera parada**. Até terminar, ele continua desenhado normalmente.
- Novo campo `picos` no relatório: quantos quadros passaram de 40 ms e o que aconteceu neles (chão, bitmaps, atlas, fatia do cenário ou sem causa conhecida).

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.17.4

### 🧊 Menos engasgos
- Relatório da 1.17.3: JavaScript caiu para **12,9 ms** por quadro, mas ainda havia picos de 66 ms (p95).
- Teste de GPU no POCO F7 (Adreno 825): o Canvas 2D pinta **64+ telas cheias** e **6.500 sprites** a 60 FPS. O jogo usa muito menos que isso, então a placa de vídeo não é o limite.
- Causa dos picos: quando a resolução automática mudava, todas as imagens prontas do cenário (~90) e os atlas eram refeitos de uma vez. E a resolução ficava em gangorra: baixava, subia 8 s depois, baixava de novo.
- Agora a imagem já pronta em resolução maior é reaproveitada (só é refeita ao ficar borrada, no zoom). Depois de baixar, a resolução só sobe de novo após 60 s estável.
- O relatório mostra `cache_remontagens` (total de imagens refeitas) e `resolucao_trocas`.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.17.3

### 🏜️ Cenário em imagem pronta
- Relatório da 1.17.2: o JavaScript sozinho levava **18,4 ms** por quadro, acima dos 16,7 ms de 60 FPS. O atlas vetorial não mudou o FPS (`vatlas` 42 contra 41).
- A medição mostrou que `drawSceneProp` ainda desenhava ~290 linhas e preenchimentos por quadro.
- Turbinas, gasodutos, canos, fogueiras, letreiros neon, naves caídas e placas com neon passam a ser **imagem pronta** (cache + atlas vetorial). Só a parte animada é desenhada a cada quadro: fumaça, chama, farol e o traço de neon.
- Bandeirinhas das estacas: **8 quadros prontos** em vez de polígono vetorial.
- Base pesada de teste: stroke+fill por quadro de **~195 → ~58**.
- Teste A/B ganhou a chave `cena2` (desliga essa otimização). O relatório mostra `cenario_bitmap`.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.17.2

### 🧩 Atlas vetorial do cenário
- O teste A/B da 1.17.1 mostrou que o cenário em volta da base pesa: escondendo as peças, o FPS subia de 43 para 59.
- Placas, estacas e as imagens prontas das muralhas eram cada uma uma textura pequena separada. A GPU trocava de textura dezenas de vezes por quadro.
- Agora essas imagens são empacotadas numa **única textura** (até 2048×2048), refeita no máximo a cada 1,5 s quando aparece peça nova.
- Base pesada de teste: **128 → 38** texturas usadas por quadro.
- Peças do cenário que ficam atrás da base passam a ser desenhadas junto com o chão, uma vez só.
- Teste A/B ganhou a chave `vatlas` (desliga o atlas vetorial). O relatório mostra `atlas_vetorial`.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.17.1

### 🖥️ Taxa de Quadros sem perder qualidade
- Relatório da 1.17.0 no POCO F7: com **120** escolhido, a tela continuou em **60 Hz**. O HyperOS ignorou o pedido de modo de tela.
- Ao mesmo tempo a resolução caiu para DPR 1,05 e canvas 896×414, por dois motivos:
  - **Preset:** escolher a taxa mudava o preset de *Qualidade Máxima* para *Personalizado*, que tem teto de resolução 2× menor. Agora a Taxa de Quadros não mexe no preset. Saves que ficaram em *Personalizado* com os mesmos valores de um preset voltam para ele.
  - **Resolução automática:** ela tentava caber em 8,3 ms por quadro (120 FPS) com a tela a 60 Hz. Agora usa a **taxa efetiva**, a menor entre a escolhida e a que a tela entrega. O relatório mostra, por exemplo, `120 (efetivo 60)`.
- **Android 15+:** além do modo de tela, o app pede a taxa direto na view do jogo (`setRequestedFrameRate`), API mais nova que o HyperOS costuma respeitar.
- Se mesmo assim ficar em 60 Hz, o limite vem do sistema. No HyperOS, procure em Configurações › Tela › Taxa de atualização, em Personalizado ou por app.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.17.0

### 🖥️ Taxa de Quadros até 120
- **Configurações › Gráficos › Taxa de Quadros** agora tem **30, 60, 90 e 120**.
- O WebView entrega 60 quadros/s por padrão, mesmo em telas de 90/120 Hz. Agora o app pede ao Android o modo de tela correspondente, mantendo a mesma resolução e a taxa mais próxima sem passar dela.
- A escolha fica salva para a próxima abertura.
- Nas taxas altas, a resolução dinâmica usa o orçamento menor (11,1 ms a 90, 8,3 ms a 120) e pode baixar a resolução se o quadro não couber.
- 90/120 FPS esquentam mais o aparelho e gastam mais bateria.

### 📊 Relatório
- `tela_hz`: taxa real da tela agora, modos disponíveis e o que foi pedido.
- `fps_alvo`: taxa escolhida.
- `folga_ms`: quanto do quadro sobra depois do JavaScript. Se der negativo, o JS sozinho já passa do tempo do quadro.

### ⚠️ Instalação
- Esta versão muda o app Android: é preciso **instalar o APK novo**. A atualização rápida só do jogo não traz a ponte da taxa de tela.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.16.3

### 🧩 Atlas de cena corrigido para o pacote HD
- Teste da 1.16.2 no POCO F7 com HD: o atlas de cena só tinha **39 sprites** (2048×1896) e foi remontado **41 vezes**, com 102.605 desenhos fora dele.
- Os sprites HD têm o dobro do tamanho e não cabiam todos. A cada 1,5 s o jogo tentava de novo, sem sucesso, e isso travava a navegação.
- Agora cada sprite entra no atlas **no tamanho em que aparece na tela**, em degraus de 1/8. Os sprites HD são desenhados a ~40–60% do tamanho original.
- Se ainda não couber em 2048², a qualidade cai um pouco (×0,82 por tentativa) em vez de remontar em ciclo.
- Ao dar zoom e o sprite pedir bem mais detalhe, a imagem é refeita, no máximo uma vez a cada 1,5 s.
- Medido aqui com o pacote HD e uma base de ~250 prédios:
  - **182 sprites** em 2048×1450 (~11 MB);
  - 5 montagens no começo, depois estável nos zooms 0,5, 0,8 e 1,6.
- O relatório mostra a qualidade usada em `atlas_cena`.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.16.2

### 🎯 Causa da lentidão: memória de textura
- Teste automático da 1.16.1 com o pacote HD: **3 FPS** (no pacote padrão eram 11).
- Esconder só os sprites dos prédios levou a 16 FPS. Resolução, efeitos e número de muralhas quase não mudaram nada.
- Medido no notebook com uma base de ~250 prédios: o jogo usava **~71 MB de imagens a cada quadro**:
  - páginas de atlas 2048² inteiras: 15,3 + 6,5 MB;
  - bioma: 13,5 MB;
  - três camadas de chão: 3 × 7,6 MB;
  - outras.
- Com o HD passava de 100 MB. No WebView do Android isso estoura a cota de texturas do canvas e tudo é reenviado à placa de vídeo a cada quadro.

### 🧩 Atlas de cena (como fazem os jogos de base para celular)
- A base usa só ~100 sprites (~1 megapixel). Eles são copiados para **uma imagem pequena** montada na hora: ~4 MB no pacote padrão, até 16 MB no HD.
- As páginas grandes deixam de ser usadas a cada quadro.
- Sprite novo (tropa que entrou, prédio evoluído) usa o caminho antigo por até 1,5 s, até a próxima montagem.
- Nova chave no painel A/B e no teste automático: **atlas de cena**.
- O relatório mostra `atlas_cena`.

### 🟫 Chão em uma camada só
- Condutos de energia, sombras e anéis de nível viram **uma** imagem de ~3 MB, antes eram três de 7,6 MB.

### 🧱 Muralhas sem espiral de lentidão
- Sem a imagem pronta, a muralha caía no desenho vetorial antigo, que custa ~2 ms por muralha.
- Com centenas de muralhas o quadro passava de 300 ms, quase nada era montado, e a lentidão se alimentava.
- Agora a muralha fica sem a luz por um instante até a imagem ficar pronta.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.16.1

### ⏱ Teste automático mais fino
- A 1.16.0 no POCO F7 mostrou que esconder **todos os prédios** leva o jogo de 11 para **46 FPS**, enquanto esconder **só as muralhas** fica em 13 FPS. Então o custo está nos ~50 prédios que não são muralha.
- Novas chaves no teste e no painel A/B:
  - prédios **sem o sprite** (só as sobreposições);
  - **sem selos de coleta** (HASH/BIO) e **barras de obra**;
  - esconder **defesas**;
  - esconder **coletores e armazéns**;
  - esconder **Núcleo, Enclave e demais prédios grandes**.
- O campo `ops` passa a contar também os textos desenhados por quadro.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.16.0

### 🧱 Só modelos HD
- A opção **Modelos 3D/2.5D: Clássico** saiu das configurações. Quem estava no Clássico passa para o HD.
- Os últimos itens que dependiam do desenho clássico ganharam modelo do Blender:
  - **Destroços:** a Ruptura (pedra escura com cristais violeta) e a Sucata de Inquisidores (blindagem vermelha retorcida);
  - **Torre do Enclave danificada (Nv. 0):** bunker rachado, mastro tombado e antena caída.
- Nos primeiros segundos, enquanto os sprites carregam, prédios e tropas aparecem como silhuetas simples.

### 🧹 Revisão de código
- Cerca de 75 KB removidos do jogo (1,43 MB → 1,36 MB):
  - **Desenho clássico:** prédios, tropas, Hangar, Bastião e a Torre do Enclave vetorial.
  - **25 funções originais:** foram substituídas por versões novas e nunca mais rodavam. Cada uma foi conferida com um rastreador em testes de base, invasão, menus, muralhas e Torre de Interferência.
  - **Mantidas:** 4 funções da lista inicial, porque rodam durante a abertura do jogo (`getStorageCaps`, `nmDprCap`, `nmQualitySync`, `tone`).
- **Duplicações:** nenhuma função declarada duas vezes.
- **Travamentos:** nenhum laço infinito encontrado.
- **Barra de recursos:** a barra, atualizada 5×/s, só reescreve o estilo quando o valor muda.

### ⏱ Teste automático corrigido
- O painel de Configurações cobre o jogo inteiro. Com ele aberto, o celular para de desenhar a cena e o FPS sobe para 45–60.
- Na 1.15.2 o teste começou com o painel aberto e a queda para 10 FPS veio quando ele fechou, não do bioma.
- Agora o teste fecha o painel sozinho e mostra o progresso num selo pequeno no alto da tela.
- O relatório ganha `ops`: operações de desenho por quadro (desenhos de imagem, preenchimentos, traços).

### ↩️ Bioma
- A desativação da imagem única do bioma (1.15.3) foi desfeita, porque a causa era outra.
- A chave continua no painel A/B e entra no teste automático.

### 📦 Dados Extras HD v5
- O pacote foi refeito com destroços e Torre do Enclave danificada. A v4 fica desativada até você atualizar em Perfil › Configurações › Dados Extras HD.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.15.3

### ⚡ Correção de desempenho: bioma
- O teste automático da 1.15.2 no POCO F7 achou a causa da lentidão:
  - **45 FPS** enquanto a paisagem é desenhada direto dos blocos;
  - **10 FPS** assim que ela vira imagem única (OffscreenCanvas → `transferToImageBitmap`), e fica assim até o fim do teste.
- No WebView do Android essa imagem fica na memória comum, não na placa de vídeo, e é reenviada a cada quadro (~15 MB).
- A imagem única do bioma agora fica **desligada**, e a paisagem é desenhada direto dos blocos.
- A chave "Paisagem em imagem única" do painel A/B ainda permite religar para comparar.
- O teste automático não mexe mais nessa chave.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.15.2

### 🧱 Muralhas
- A imagem única de cada muralha (1.15.1) disputava o limite de 4 ms por quadro do cache com o resto do jogo. No celular quase nunca sobrava tempo (`muralhas_falha` alto) e o jogo voltava ao desenho antigo.
- Agora até 2 muralhas por quadro são montadas fora desse limite, e todas ficam prontas em poucos segundos.

### ⏱ Teste automático de desempenho
- Fica em Perfil › Configurações › Diagnóstico › **TESTE AUTOMÁTICO (~90 s)**.
- O jogo desliga um item por vez e mede o FPS de cada caso:
  - todos os prédios, só as muralhas, barreiras, efeitos, brilhos, sombras;
  - chão, bioma, cenário, atmosfera, fumaça e demais itens;
  - as otimizações da 1.15.1;
  - resolução 1x.
- O resultado entra no relatório, no campo `teste_auto`.
- 4 novas chaves de teste no painel A/B: esconder todos os prédios, só as muralhas, o chão e o cenário.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.15.1

### ⚡ Desempenho em bases grandes
Com ~300 prédios, a maioria muralhas, o jogo fazia perto de 1.800 operações de desenho por quadro. Muitas eram caminhos anti-serrilhados (linhas e círculos), que custam caro no celular. Esta versão corta perto de 40% delas sem mudar o visual.

- **Chão em cache:** três coisas fixas passam a ficar em imagens prontas, refeitas só quando um prédio é construído, movido ou destruído:
  - condutos de energia (antes, 5 traços por prédio a cada quadro);
  - sombras projetadas dos prédios e sombras de contato das muralhas;
  - anéis de nível no chão.

  O pulso de energia dos condutos continua animado, agora com 1 traço por cor.
- **Muralhas:** barreira(s) de Luz-Líquida e luz do topo saem numa única imagem aditiva por muralha, antes eram até 3 desenhos separados. Muralhas danificadas seguem no desenho antigo.
- **Partículas:** fumaça, bolhas das câmaras, fauna e luzes pequenas viram sprites prontos em vez de círculos desenhados. A fumaça do cenário fica limitada a ~70 partículas por quadro.
- **Cenário:** postes caídos passam a ser bitmap; só a luz piscando sumiu.

### 🧪 Diagnóstico
- O painel A/B (Perfil › Configurações › Diagnóstico) ganhou 3 chaves para comparar no aparelho: **chão em cache**, **muralha em imagem única** e **partículas como sprite**.
- O relatório agora mostra `chao_cache`, `muralhas_img` e `muralhas_falha`.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.15.0

### 💠 Núcleo de Comando 3×3
- O Núcleo passa de 6×6 para **3×3 casas** e mantém o modelo de cidadela da 1.14.
- Bases salvas se ajustam sozinhas ao abrir o jogo. Bases da IA, da campanha e da Arena também.

### 🏗 Construções maiores e mais nítidas
- Todos os prédios aparecem **cerca de 20% maiores**. Os muros mantêm o tamanho e deixam de esconder as construções.
- O atlas padrão de construções foi refeito em resolução maior (0,6× do render 2x, antes 0,5×), para o aumento não borrar.

### 📡 Torre de Transmissão do Enclave: 6 níveis
- Modelo novo do Blender para cada nível, a partir da vitrine. A torre danificada (antes de reconstruir) mantém o visual de sucata em curto.

| Nível | Visual | Reforços | UAP doado | Exige Núcleo | Custo |
|---|---|---|---|---|---|
| 1 | Relé de Sucata Reconstruído | 15 espaços | — | Nv. 4 | reconstrução |
| 2 | Torre de Transmissão Blindada | 20 | 1 vaga | Nv. 5 | 9.000 Hash |
| 3 | Matriz Holográfica Magitek | 25 | 1 vaga | Nv. 6 | 22.000 Hash |
| 4 | Ressonador de Quartzo Abissal | 30 | 2 vagas | Nv. 7 | 45.000 Hash |
| 5 | Bastião de Transmissão do Abismo | 35 | 2 vagas | Nv. 8 | 85.000 Hash |
| 6 | Cidadela Nexus do Deus-Máquina | 40 | 2 vagas | Nv. 9 | 150.000 Hash |

- **Nível máximo:** 6. Torres acima do Nv. 6 em saves antigos ficam no Nv. 6.
- **UAPs doados:**
  - O pedido de reforços também abre vagas de UAP.
  - Os aliados doam um UAP equipado pelo botão **[ + Doar UAP ]**.
  - Na próxima invasão, os UAPs doados somam aos seus e são gastos primeiro.
- **Servidor:** a doação de UAP e os pedidos acima de 30 espaços exigem `supabase/enclaves_v15.sql`. Sem ele, o resto funciona como antes.

### 💬 Chat do clã
- As mensagens pré-definidas foram removidas, deixando mais espaço para a conversa.

### 🔧 Correções
- O botão "Máximo" mostra o nível máximo real de cada construção: Nv. 6 na Torre do Enclave e Nv. 4 na Torre de Interferência.

### 📦 Dados Extras HD v4
- O pacote foi refeito com a nova Torre do Enclave. A v3 fica desativada até você atualizar em Perfil › Configurações › Dados Extras HD.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.14.0

### 👑 Núcleo de Comando 6×6
- O Núcleo passa a ocupar **6×6 casas**, contra 2×2 no desenho antigo e 4×4 de área de jogo.
- **Novo modelo no Blender:** cidadela com plataforma octogonal em degraus, 8 contrafortes, 4 torres anexas com faróis, tambor com janelas de Éter, cúpula e orbe com anéis girando.
- **Paleta por nível:**
  - Nv. 1–3: sucata e bronze;
  - Nv. 4–6: aço e Éter;
  - Nv. 7–9: quartzo abissal;
  - Nv. 10: coroa dourada.
- **Bases existentes:** os prédios que ficarem embaixo do novo Núcleo são movidos para a casa livre mais próxima, uma única vez, com aviso na tela. Bases da IA e da campanha recebem o mesmo ajuste.

### 🌀 Nova defesa: Torre de Interferência
- Cria um campo eletromagnético que **deixa lentas as tropas inimigas** dentro do raio.
- O efeito não acumula: se várias torres alcançam a mesma tropa, vale a mais forte. Um PEM desliga o campo.

| Nível | Visual | Lentidão | Raio | Extra | Exige Núcleo |
|---|---|---|---|---|---|
| 1 | Relé de Estática de Sucata | −15% | 4 casas | — | Nv. 6 |
| 2 | Emissor Magitek Blindado | −25% | 4,5 casas | — | Nv. 7 |
| 3 | Ressonador de Quartzo Abissal | −35% | 5 casas | — | Nv. 8 |
| 4 | Pináculo de Estase do Deus-Máquina | −45% | 5,5 casas | cadência inimiga −25% | Nv. 9 |

- **Limite:** 1 torre a partir do Núcleo Nv. 6 e 2 a partir do Nv. 8.
- **Custo:** 6.000 / 15.000 / 34.000 / 70.000 Hash.
- **Visual:** cada nível tem modelo próprio, feito a partir da vitrine. No chão, o campo de ação aparece com borda tracejada e ondas concêntricas.
- **Bases inimigas:** bases da IA e da campanha com Núcleo Nv. 6 ou mais ganham uma torre.

### 📦 Dados Extras HD v3
- O pacote HD foi refeito com o novo Núcleo e a Torre de Interferência.
- A versão 2 continua instalada, mas fica desativada até você atualizar em Perfil › Configurações › Dados Extras HD.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.13.0

### 🎨 Leitura visual da base
- **Zonas por cor:** um halo suave no piso em volta de cada categoria de prédio, para a base deixar de ser toda marrom.
  - industrial âmbar (Hash);
  - bio verde-água (Nutrientes);
  - militar vermelho (defesas, Doca e Bastião);
  - ciência roxo (Laboratório Neural, Hangar);
  - logística ciano (Drones, Plataforma, Enclave).
- **Reflexo de neon:** poça de luz colorida no chão sob prédios que emitem luz, com uma respiração lenta na intensidade.
- **Núcleo de Comando em destaque:**
  - anel dourado no chão;
  - anel tracejado ciano girando;
  - onda de pulso a cada ~2,8 s.
  - O olhar vai direto para o coração da base.

### ⚡ Sem custo de desempenho
- Zonas e reflexos são **duas imagens estáticas** (ImageBitmap) do tamanho da base.
  - São refeitas só quando um prédio é construído, movido ou destruído.
  - Na tela, custam 2 desenhos de imagem por quadro.
  - A respiração da luz é só a opacidade da imagem.
- O destaque do Núcleo custa 3 traços por quadro.
- No preset Turbo, os efeitos ficam desligados. No Desempenho, ficam só as zonas, sem reflexos nem anel girando.
- Medido no notebook com GPU integrada, na resolução do POCO F7 em Qualidade Máxima: 60 FPS com e sem os efeitos.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.12.7

### 🖼 Camadas de tela cheia residentes na GPU
- **O que o perfil mostrou:** o perfil foi feito no Chrome DevTools de um notebook com GPU AMD integrada, emulando a tela do POCO F7 (853×394 a 2,1x; canvas de 1793×827).
  - A cada quadro, o jogo desenhava dois `<canvas>` grandes: o chão em cache (~2400×1450) e a névoa/vinheta (tamanho da tela).
- **O problema:** no Android, canvas grandes podem ficar sem aceleração e ser reenviados à GPU a cada quadro. Foi o mesmo problema das folhas de sprites na 1.12.5.
- **A correção:** os dois viram `ImageBitmap` assim que ficam estáveis.
  - Toda escrita no chão em cache marca a imagem como suja; enquanto ela estiver suja, o jogo usa o canvas, como antes.
  - Com o chão estável por 200 ms, gera-se uma nova imagem.
- **Limite do cache de desenhos:** ajustado de ~3 para ~4 ms por quadro.

### 📊 Resultado (notebook, resolução do POCO F7, Qualidade Máxima)
- **Parado:** 60 FPS, p95 de 17 ms.
- **Arrastando o mapa:** 60 FPS, com 1 quadro acima de 25 ms (antes eram 11).

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.12.6

### 🎯 Menos travadinhas (p95)
- No Teste A/B da 1.12.5, a Qualidade Máxima já rodava a 45–55 FPS, com quadro mediano de 17 ms (o limite de 60 Hz).
  - O que sobrava eram picos: p95 de 33–50 ms.
- **Cache de desenhos:** o limite por quantidade (2 montagens por quadro, mais 6 de barreiras) virou limite por **tempo**: ~3 ms por quadro.
  - O que passa disso é desenhado ao vivo naquele quadro e montado nos seguintes.
  - O relatório mostra quantas montagens foram adiadas (`cache_adiado`).
- **Bioma:** a recomposição com a câmera parada é feita em pedaços de ~4 ms.
  - Cada bloco de paisagem é desenhado em 2×2 partes.
  - Se a câmera se mexer no meio, o trabalho é descartado e recomeça quando ela parar.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.12.5

### 🖼 Atlas de sprites residentes na GPU
- No Teste A/B feito no POCO F7, nenhum interruptor alterou o FPS (8 FPS, ~120 ms por quadro). Nem a resolução 1x, que reduz os pixels em 4×.
  - Conclusão: o custo é fixo por quadro e não vem dos efeitos.
- Suspeita principal: depois do pré-assado de contorno, cada página do atlas virava um `<canvas>` grande, de até 4096² no pacote HD.
  - No Android, um canvas grande pode ficar sem aceleração e ser reenviado à GPU toda vez que é desenhado.
- Agora as páginas viram `ImageBitmap` (texturas estáticas), enviadas à GPU uma única vez.

### 📊 Diagnóstico
- Teste A/B: nova opção **Mostrar FPS na tela**, para medir com o painel fechado.
- Relatório: novo campo `sprites`, com o pacote (HD ou padrão) e o formato de cada página (B = bitmap, C = canvas, I = imagem).

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.12.4

### 🧪 Teste A/B de desempenho (Perfil › Configurações › Diagnóstico)
- Interruptores que desligam, **só nesta sessão**, um item da cena por vez:
  - paisagem em imagem única, barreiras de Luz-Líquida, brilhos aditivos;
  - cinzas, atmosfera, varredura de luz, fumaça, fauna;
  - efeitos dos prédios, sombras de contato e resolução 1x.
- O painel mostra o FPS real medido pelo `requestAnimationFrame`, já incluindo a espera pela GPU: FPS, quadro mediano e p95 dos últimos 2 s.
- O relatório copiado ganhou os campos `fps_2s` e `ab_desligados`.
- Objetivo: descobrir no próprio aparelho o que pesa na GPU, sem nenhuma mudança permanente.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.12.3

### 🌍 Bioma: imagem residente na GPU
- Na 1.12.2, a paisagem composta ficava num `<canvas>` comum.
  - No Android, o jogo já usa centenas de canvases, então esse podia ficar sem aceleração.
  - Nesse caso eram ~15 MB copiados para a GPU a cada quadro: 138 ms por quadro, mesmo com o JS em 17 ms.
- Agora a composição é feita num `OffscreenCanvas` e vira um `ImageBitmap`, enviado à GPU **uma única vez**.
- **Com a câmera parada:** 1 textura por quadro.
- **Arrastando ou com zoom:** os blocos são desenhados direto, como na 1.12.0, e a paisagem é recomposta 150 ms depois que a câmera para.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.12.2

### ↩ Correção de regressão da 1.12.1
- **Revertido:** a conversão de círculos (fumaça, rebites, fauna, LEDs) em imagens prontas.
  - A fumaça cresce continuamente, então gerava imagens novas a cada quadro.
  - Na GPU do celular, cada imagem nova é um envio de textura. Resultado: 138 ms por quadro (antes eram 23 ms).
  - Os círculos voltam a ser vetoriais, que a GPU desenha de forma nativa e barata.
- **Mantidos:**
  - a correção da abertura com Qualidade Máxima;
  - o bioma composto numa única imagem do tamanho da tela;
  - as barreiras de Luz-Líquida pré-desenhadas.
- O relatório de diagnóstico ganhou o campo `bioma_cache`, com o número de recomposições do bioma.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.12.1

### 🐞 Correção: travamento na abertura com Qualidade Máxima
- No celular, com o preset **Qualidade Máxima** salvo, o primeiro redimensionamento da tela usava uma variável ainda não inicializada (`NM_MOBILE`).
- Com isso o jogo parava na tela de carregamento e só abria pelo **Modo seguro**. Corrigido.

### 🌍 Biomas sem quedas de FPS
- Antes, cada quadro desenhava de 10 a 20 blocos de paisagem de 1024².
- No Android, quando o cache de texturas da GPU enchia (por exemplo, após trocar de bioma algumas vezes), esses blocos eram reenviados à GPU a cada quadro. Resultado: 7 FPS, mesmo no modo Turbo.
- Agora a paisagem é composta numa **única imagem do tamanho da tela**:
  - ela só é refeita ao arrastar além da margem ou quando o zoom para;
  - durante a pinça, a última composição é reaproveitada escalada.

### ⚡ Qualidade Máxima mais leve (zero efeitos removidos)
- **Barreiras de Luz-Líquida:** painel, trilhos duplos/triplos e linha de varredura num único quadro pré-desenhado (12 fases).
  - Cada segmento custa 1 imagem por quadro, contra 3–5 traços antes.
  - As faíscas continuam, mais frequentes em muros danificados.
  - No máximo 6 montagens por quadro, para evitar engasgos.
- **Círculos repetidos** (fumaça, rebites, fauna, LEDs) viram sprites por cor e tamanho real em pixels. Cores animadas continuam vetoriais.
- Na base de teste (muralhas nível 4/7/10, bioma ativo, preset Máximo):
  - fill+stroke+arc caíram de 741 para 444 por quadro (−40%);
  - o tempo de desenho caiu 31%.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.12.0

### ⚡ Muralhas instantâneas & nova economia
- A evolução de muralhas é **instantânea**, tanto de um muro quanto em lote:
  - não precisa de drone nem tem tempo de obra;
  - nível, HP e SFX são aplicados na hora (um único som para o lote);
  - a seleção continua ativa para evoluir o próximo nível em sequência.
- **Custo por muro (próximo nível):**

  | Nível | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
  |---|---|---|---|---|---|---|---|---|---|
  | Hash | 1.000 | 2.200 | 4.500 | 8.000 | 13.000 | 20.000 | 30.000 | 45.000 | 65.000 |
  | Quantum Core | — | — | — | — | — | — | 5 | 10 | 20 |

- O que faltar pode ser completado com Nanites: 1 Nanite a cada 25 Hash e 5 Nanites por Quantum.

### 🧱 Muralhas com visual por nível
- Novos modelos no Blender, um para cada um dos 10 níveis:
  - **1–3:** blocos de sucata rebitados, com placa de base aparafusada e conduíte de baixa energia;
  - **4–6:** blindagem chanfrada, saia larga e trilhos emissores duplos/triplos;
  - **7–9:** bastião de fortaleza com contrafortes, pilones gêmeos/triplos e nós Magitek;
  - **10:** bastião ápice dourado com halo.
- As barreiras de Luz-Líquida ganham cor e intensidade por fase (ciano tênue → ciano intenso → violeta → ouro), com trilhos duplos ou triplos.

### 🔍 Nitidez
- O canvas usa a razão exata entre os pixels reais e os da tela, então o navegador não aplica mais escala fracionária.
- **Qualidade Máxima** renderiza na densidade nativa da tela (até 3x). **Equilibrado** vai até 1,75x no celular e 2x no PC, com escala 0,9.
- A suavização fica em *high* (mipmaps), sem serrilhado ao afastar ou aproximar, e cai para *medium* só quando a resolução dinâmica está sob pressão.

### 🎵 Tema 64-bit — “A Descida a Kármenor”
- Loop de 32 compassos em Ré menor a 92 BPM (~83 s):
  - pads de serra e coro em wavetable;
  - baixo FM e sub;
  - lead “Éter” com eco e reverberação de cripta;
  - sinos FM nos arpejos e bigornas inarmônicas;
  - o “boom” do Deus-Máquina a cada 8 compassos.
- O loop é contínuo, sem clique nem silêncio, e respeita o volume e o mudo da trilha. A música de batalha continua a mesma.

### 📦 Dados Extras HD
- O pacote **Modelos HD v2** traz as novas muralhas.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.11.0

### 🌍 Biomas pré-renderizados
- O botão **🎨 Paisagem**, no Núcleo, abriu uma loja de biomas. Cada paisagem é um pacote próprio de imagens pré-renderizadas (chão, cenário distante e decoração):

  | Bioma | Tamanho |
  |---|---|
  | Deserto de Ferrugem (original) | 5,7 MB |
  | Aço Terracota | 13,5 MB |
  | Quartzo do Crepúsculo | 11,3 MB |
  | Oásis de Âmbar | 13,5 MB |

- **Baixar → Aplicar e reiniciar:** o pacote fica salvo no aparelho (IndexedDB) e o jogo reinicia já com o bioma.
- O pacote cobre todas as fases da colônia (grades 28, 34 e 40) e as invasões (grade 18). Cada grade carrega sob demanda, e no máximo 2 ficam na memória. Aparelhos com menos de 6 GB de RAM decodificam os blocos em meia resolução.
- **Desempenho:** com o bioma ativo, o chão e o cenário são só blocos de imagem desenhados pela GPU. Não há re-bake ao arrastar, ao dar zoom ou ao mudar a resolução, nem filtro de cor em tempo real. No teste com CPU 4x mais lenta, a mediana ficou em 6 ms por quadro ao arrastar e ao dar zoom, com pior quadro de 21–24 ms. Antes, o pior quadro ia de 100 a 170 ms, e o re-bake ficava visível.
- Nas invasões, o bioma é usado quando o defensor tem a mesma paisagem. Fora isso, vale o modo procedural.
- **Voltar ao modo procedural:** há um link no próprio modal.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.10.1

### ⚡ Correção dos travamentos (causa raiz)
- **Temas com correção de cor** (Quartzo do Crepúsculo, Aço Terracota, Oásis de Âmbar): cada objeto do cenário era desenhado no cache do chão com `ctx.filter`. Com isso, o navegador cria uma camada do tamanho do cache inteiro e a filtra a cada traço.
  - No teste com CPU 4x mais lenta, um único re-bake levava **11 a 30 s**. Isso acontecia ao trocar de tema, ao mudar a resolução, ao arrastar além da margem e ao terminar um zoom.
  - Agora o cenário vai para uma camada separada e recebe o filtro **uma vez**. Objetos e decoração do tema viram bitmaps em cache, e a decoração fora da tela não é desenhada.
  - O mesmo re-bake caiu para ~0,3 s no teste. Os quadros normais ficam em 5–12 ms.
- **Zoom:** durante a pinça ou a animação, o chão é escalado a partir do cache. Ele só é refeito quando o zoom para. A margem do cache passou de 110 px para 150 px, então arrastar a câmera exige menos re-bakes.
- **Automáticos estáveis:**
  - a resolução dinâmica e o Turbo automático usam a **mediana** dos últimos 90 quadros, então um engasgo isolado não derruba mais a qualidade em cascata;
  - a resolução dinâmica nunca fica abaixo de 70%;
  - há um período de carência ao trocar tema ou preset.

### 📈 Diagnóstico de desempenho
- Em **Perfil › Configurações** aparecem FPS, tempo de quadro (mediana e p95), tempo de JS, resolução, DPR, último bake, cache de bitmaps, tema, grade e memória. O botão **Copiar relatório** facilita enviar os números.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.10.0

### 🛠️ Novos modelos (pipeline Blender)
- Todas as 18 construções (Lv 1/4/7/10) e as 12 tropas e heróis (tiers 1/5/9) foram remodeladas no Blender. Um passe de detalhe procedural acrescenta rebites, placas, juntas, respiros, LEDs e cabos.
- O bake é feito na câmera do jogo (ortográfica, 30°), com 5 direções × idle, walk e attack para as tropas. As construções têm cabeças de torre em 8 direções e 8 quadros de animação.
- Os scripts ficam em `blender/` no repositório.

### 📦 Dados Extras HD
- Novo painel em **Perfil › Configurações**. O pacote **Modelos HD (2x)** (~6,6 MB):
  - é baixado uma vez e guardado no aparelho (IndexedDB, com pedido de armazenamento persistente);
  - é carregado localmente nas próximas aberturas;
  - pode ser pausado e retomado de onde parou, ativado/desativado ou removido;
  - o painel mostra o espaço usado no aparelho.
- Fica desligado automaticamente em aparelhos com menos de 6 GB de RAM ou no preset Ultra Leve. Se faltar algum arquivo, o jogo volta ao atlas padrão.
- A nuvem continua guardando só a conta e o progresso. Os pacotes moram em `packs/` (fora do APK).

### 🪶 Instalação mais leve
- Os atlas padrão caíram de ~6 MB para ~3,9 MB (três atlas a menos).

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.9.1

A 1.9.0 publicada só trazia o Zoom LOD. A 1.9.1 inclui também o ícone oficial e a auditoria de desempenho.

### 🛡️ Novo ícone
- O selo de ferrugem e Éter de Kármenor é o novo ícone do app:
  - ícone adaptativo (primeiro plano + fundo escuro com brilho azul);
  - versão monocromática para ícones temáticos do Android 13+;
  - versões legadas (quadrado e redondo) em todas as densidades;
  - favicon e ícone 512 px para a loja.

### ⚡ Desempenho & estabilidade (auditoria)
- **Causa da queda de FPS no Android:** a WebView era forçada a usar uma camada de hardware extra (`LAYER_TYPE_HARDWARE`), que re-rasteriza a página inteira numa textura a cada quadro do canvas. Ela foi removida; a WebView já compõe na GPU. O console só vai para o logcat em builds de depuração ou quando é erro.
- **Cache vetorial → bitmap:**
  - o cenário estático dentro do mapa, os destroços e os painéis das barreiras de Luz-Líquida (pré-rasterizados em 8 fases da onda) passaram a ser bitmaps;
  - os comandos de desenho caíram de ~1.900 para ~850 por quadro na base de teste (Núcleo 10).
- **Poeira, vento e calor** numa camada de meia resolução, com as rajadas agrupadas em 3 traçados. **Chão:** só o pedaço visível do cache é copiado para a tela.
- **Resolução dinâmica:** abaixo de 78% do FPS-alvo, os pixels reais caem em degraus de 15% (até 55%). Voltam a subir quando há folga, sem mexer no preset escolhido.
- **Carregamento blindado:**
  - fontes Orbitron/Rajdhani embutidas no jogo; o `@import` do Google Fonts bloqueava a primeira pintura e os scripts com a rede lenta ou ausente;
  - os quadros de espera têm prazo, então o carregamento não congela mais com a janela minimizada ou a aba oculta;
  - substituto em memória quando o `localStorage` é bloqueado;
  - marcos `[NM boot]` no console;
  - cão de guarda: se o percentual parar, aparece um painel com *Entrar mesmo assim*, *Modo seguro* (preset Ultra Leve) ou *Recarregar*.
- **Bugs corrigidos:**
  - a sincronização do HUD parava num botão de áudio removido em versões anteriores, e o HUD da colônia aparecia por cima da invasão (e a barra de construção e a seleção deixavam de atualizar);
  - removidas as funções `idbPut`/`idbGet` duplicadas, que eram código morto;
  - removida do pacote uma imagem de 1,3 MB que não era usada.

### 🔍 Zoom Fidelity & LOD visual
- **3 estados de zoom:**
  - afastado (< 0,72);
  - padrão;
  - aproximado (> 1,25).
- A histerese de 0,03 evita que o estado fique alternando na fronteira. O zoom mínimo agora é 0,55.
- **Suavização de imagem** por preset e zoom:
  - *medium* no Ultra Leve e no zoom padrão;
  - *high* no zoom aproximado e no preset Qualidade Máxima.
- **Cache de sprites 0,5x** para aparelhos de até 4 GB ou no preset Ultra Leve. É usado automaticamente quando o sprite aparece pequeno na tela.
- **Fade de detalhes:** partículas, efeitos de prédios e números flutuantes do mundo somem suavemente abaixo de 0,65. Acima de 1,15, os prédios são alinhados ao pixel do aparelho e ficam mais nítidos.
- **Leitura do primeiro plano:**
  - contorno escuro suave pré-assado nos atlas, com leve ganho de contraste;
  - chão com menos contraste;
  - anel com a cor do tier no pé de cada prédio (bronze Nv.1–3, ciano 4–6, violeta 7–9, ouro 10). O anel fica mais forte no zoom afastado.
- **Sombras de contato** em todos os prédios, muralhas, tropas, tropas estacionadas e aeronaves, inclusive no Ultra Leve.
- **Desempenho:**
  - o chão e o cenário continuam pré-assados numa única textura, com culling por viewport;
  - o laço de desenho reaproveita objetos e closures (crateras sem gradiente novo por quadro, tropas estacionadas em pool, laços indexados).
- **Correção:** as direções espelhadas das tropas agora são espelhadas de verdade. Antes, o quadro era apenas deslocado.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.8.0

### 🎨 Paisagem de Kármenor (3 paletas)
- Toque no **Núcleo Clandestino** e escolha **🎨 Paisagem**. A troca é imediata: o chão, a plataforma, o cenário e a luz são refeitos na hora.
  1. **Terracota Oxidada & Aço Azulado:** cânion terracota com pátina turquesa e sucata carmesim; plataforma de aço ardósia escovado.
  2. **Crepúsculo Arcano & Quartzo do Abismo:** solo índigo-ameixa, cristais violeta brilhantes, musgo tóxico e luz âmbar de pôr do sol; deck de titânio-petróleo.
  3. **Deserto Âmbar & Oásis Magitek:** dunas âmbar-douradas, arbustos mutantes, cristais turquesa e naves enferrujadas; aço carvão com listras de risco âmbar.
- A opção **Kármenor Clássico** continua disponível.
- A paisagem fica salva na base e no layout ativo, e viaja com a base publicada: quem invadir na Arena vê o tema do defensor.

### 👆 Implantação por arrasto
- Com uma tropa selecionada, **segure e arraste** na borda vermelha para soltar unidades ao longo do caminho (a cada ~0,9 casa) ou **segure parado** (a cada ~0,24 s).
- O toque simples continua implantando uma unidade na hora.
- Enquanto você implanta arrastando, a câmera não se move.
- Fora da borda aparece um ✕ vermelho.

### 🔒 Trava de seleção
- Quando a tropa selecionada acaba, a carta continua selecionada com **0** e em cinza. O jogo não troca sozinho de tropa.
- Toques na carta vazia não implantam nada; escolha outra carta na barra.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.7.1

### 🎨 Tela de carregamento
- A arte oficial de Kármenor substitui a pintura procedural na tela de carregamento: a Trupe na borda do abismo e a colônia com Núcleo, torres e muralhas de Luz-Líquida.
- Ela vem em duas resoluções (1920 px e 1100 px; aparelhos de até 4 GB usam a menor).
- Placa de título emoldurada com:
  - aro de bronze enferrujado com chanfros;
  - chapa de ferro com linha de Éter;
  - rebites e listras de risco;
  - letras de cobre com brilho que percorre o nome **NECROMÁQUINA**.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.7.0

### 📡 Torre de Transmissão do Enclave + Chat de Clã
- Toda colônia ganha a **Torre de Transmissão do Enclave** (3×3) no perímetro. Do Núcleo Nv.1 ao 3 ela fica danificada (**🔒 Requer Núcleo Nv. 4 para Reconstruir**). No Nv.4 um drone a reconstrói.
- **Enclaves:** procure por nome ou TAG, veja os membros (troféus e divisão) antes de entrar ou funde o seu com emblema, TAG e troféus mínimos (até 30 membros).
- **Gaveta de chat** colada na borda central-esquerda (💬 + contador de não lidas). Ela tem:
  - mensagens com codinome, brasão da divisão e horário;
  - atalhos táticos;
  - **🆘 Pedir Reforços** com barra `X/Y Espaços` e botão **[ + Doar Tropa ]**;
  - **⚔️ Desafiar Layout** (amistoso: sem troféus, sem saque e as tropas voltam).
- Os reforços doados ficam na Torre e entram na invasão numa **📦 Cápsula Orbital**, que despeja todas as tropas de uma vez.
- No servidor, as tabelas são fechadas e tudo passa por funções que validam membro, espaço e limite de 8 doações por pedido.

### ⚖️ Balanceamento de combate (PvP)
- Toda carta de tropa, herói e defesa mostra **HP Total**, **Dano por Ataque**, **Tempo entre Ataques**, **DPS Efetivo** e alvo favorito/multiplicador.
- Valores base do Nv.1 conforme a especificação: Autômato 110/16/0,8s, Atirador Rail 95/36/1,5s (2 espaços, alcance 5), Rato-Coletor 75/14 (28 em recursos), Demolidor Térmico 120 (480 em muralhas, área 1,3), Colosso 680/48/1,6s, Conjurador 210/68/1,4s, VTOL 540/95/2,2s (área), Torre Cinética 620/22/0,8s, Torre-Trilho 560/24/1,0s (terra e ar), Morteiro 580/65/3,2s (área 1,8), Muralha 450 e Núcleo 1.800.
- Curva única de **+12% por nível** para tropas, heróis, defesas, muralhas e estruturas.
- Mais defesas por Núcleo e a **Rede Defensiva do Núcleo** (+7% de dano por nível do Núcleo) acompanham o alojamento, que cresce ~10× do Nv.1 ao Nv.10.
- Nas simulações contra bases compartimentadas do mesmo nível, o spam de tropas terrestres fica em ~55–75% de destruição.

### 🛠️ Exército: Minhas Predefinições + Formações Indicadas
- 3 slots personalizados com tropas (passos +/− com toque longo), UAPs (respeitando os slots do Hangar) e heróis (Kael Nv.5+, Valeria Nv.6+, Lyr Nv.8+).
- **⚡ Mobilizar Esquadrão** monta o exército, equipa os UAPs e deixa os heróis prontos (Standby) num toque.
- **⭐ Formações Indicadas** geradas para o seu Núcleo, alojamento, slots de UAP e heróis, sempre preenchendo 100% do alojamento.
- Cada formação tem os botões **⚡ Mobilizar Agora** e **📋 Copiar para Editar**.

### 💠 Avatar do Núcleo Clandestino
- O retrato do HUD e do Perfil é um emblema que evolui com o Núcleo:
  - sucata enferrujada;
  - aço Magitek;
  - reator de Luz-Líquida;
  - quartzo abissal;
  - Espira coroada do Deus-Máquina.

### 🖼️ Interface
- Moldura de Kármenor colada nas 4 bordas (0 px, mesmo com recorte da câmera), com listras de risco e rebites.
- Editor de Layouts com **▲ Recolher Topo / ▼ Mostrar Topo**.
- Relatório de Invasão em 3 zonas:
  - cabeçalho fixo;
  - corpo rolável;
  - rodapé fixo com **🏭 SAIR / VOLTAR PARA A COLÔNIA** sempre visível e **▶ PRÓXIMA FASE** na campanha.
- O botão Voltar do Android e o Esc também saem do relatório.

## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.6.0

### 📱 Desempenho em celulares de até 4 GB
- **Ultra Leve (4GB RAM)** é ativado automaticamente no primeiro acesso em aparelhos de entrada: 55% de escala, 30 FPS, sem sombras pesadas.
- **Pixels reais:** a densidade da tela agora tem teto de 1x no Ultra Leve, 1,25x no Equilibrado e 1,5x no Máximo (celular). Num telefone de DPR 3, o buffer do canvas caiu de 1464×659 para 503×227 px no Ultra Leve.
- `shadowBlur` desligado em celular.
- Os gradientes do render são criados uma vez e reaproveitados (antes: ~28 novos por quadro).
- O HUD só toca no DOM quando algum valor muda (0 mutações por segundo parado).

### 👤 Perfil do Comandante (todas as configurações num lugar só)
- **👤 Perfil & Conta:** codinome, divisão, XP, hardware do aparelho (CPU, RAM, GPU, tela, render interno) e Conta da Resistência.
- **🏆 Conquistas.**
- **⚙️ Configurações:**
  - presets Ultra Leve / Equilibrado / Qualidade Máxima;
  - escala de 45% a 100% e FPS 30/60;
  - sombras, fauna e partículas;
  - música e efeitos;
  - rever a introdução;
  - verificar atualizações e Resetar Vila (com confirmação).
- Os botões soltos de gráficos, áudio e reset saíram do HUD. As barras do HUD antigo foram removidas do código.

### ☁️ Conta da Resistência
- **Criar Conta / Entrar** com codinome, e-mail e senha: a vila, os layouts, os troféus e os Nanites ficam na nuvem.
- **🔑 Código de Sincronização de Kármenor:** gera um código `KRM-XXXX-…` que recupera a conta inteira em outro aparelho.
- Sincronização automática nas ações importantes (evolução concluída, fim de invasão, layout salvo, compra), indicador **☁️ Sincronizado** e cópia de segurança local (IndexedDB) sem internet.
- Requer o servidor (Supabase) ligado: rode o `supabase/schema.sql` atualizado.

### 🛡️ Molduras de Kármenor
- Moldura de ferro oxidado com rebites, listras de perigo e linhas de telemetria Éter e âmbar na tela. Ela não bloqueia toques.
- Janelas com cantos chanfrados, borda dupla de aço e titânio, acento de Luz-Líquida e placas rebitadas.

### 📲 App Android 1.6.0
- Confere atualizações **toda vez que abre** (antes: no máximo a cada 3 h) e ao voltar para o app depois de 20 min.
- Limpa o cache da WebView quando o APK ou o conteúdo mudam, e o jogo é carregado com `?v=versão`.
- O backup do Android não restaura mais um pacote de jogo antigo ao reinstalar.
