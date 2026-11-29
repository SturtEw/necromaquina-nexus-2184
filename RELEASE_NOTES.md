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
