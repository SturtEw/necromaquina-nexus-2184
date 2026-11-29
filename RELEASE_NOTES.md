## NECROMÁQUINA: O EVANGELHO DA FERRUGEM — 1.4.0

### ⚔️ Batalhar Online (ranqueado)
- Radar **Procurando Oponente…**: colônias online e offline com ±150 🏆 e **sem Escudo Planetário**. Tem **⏭ Próximo Alvo** (taxa em Hash) e **✕ Cancelar Busca**.
- **Só o Batalhar Online vale troféus** (Voltagem de Honra). A Campanha e os Postos da IA dão recursos e XP.
- **🔴 Alerta de Invasão:** quem estiver online quando atacarem a própria base recebe o alerta e pode **👁️ ver o ataque ao vivo** até o relatório final.
- Troféus e escudos calculados no servidor (rode de novo o `supabase/schema.sql` — veja `docs/MULTIJOGADOR.md`).

### 🧱 Muros em sequência
- Depois de **Evoluir N Muros** (ou finalizar com Nanites), os mesmos muros continuam selecionados e o painel já mostra **Nv. X → Nv. X+1**, o custo e o ganho de HP.

### ✥ Mover estruturas
- **Arrastar:** toque numa estrutura já selecionada (ou segure 180 ms em qualquer uma) e arraste. A planta fica ciano quando o lugar é válido e vermelha quando há colisão, e a câmera anda sozinha nas bordas.
- **Tocar e tocar:** botão **✥ Mover** no painel da estrutura e depois toque no destino.

### 📦 Centro de Edição de Layouts
- 3 slots (*Colônia Principal*, *Defesa de Rank*, *Cofre de Recursos*) com miniatura e status **Ativo / Salvo / Rascunho Incompleto**.
- No editor:
  - inventário lateral com contadores;
  - **📦 Recolher Tudo** e **⬇️ Recolher** (estrutura ou fileira inteira de muros);
  - arrastar itens do inventário para o mapa;
  - pintura de fileiras de muros arrastando no mapa.
- **⏸️ Continuar Edição Mais Tarde** guarda rascunhos. **💾 Salvar Layout** libera quando o inventário zera. **✓ Colocar em Uso** vale para a colônia e para as defesas online.

### 🔐 APK assinado no GitHub Actions
- A Release recebe `.apk` e `.aab` assinados com a chave oficial: a senha vem do Secret `ANDROID_KEYSTORE_PASSWORD` e o arquivo da chave do Secret `ANDROID_KEYSTORE_BASE64`.
- O CI confere a impressão digital da chave antes de publicar.

**Quem já tem o app 1.1.0+:** a atualização do jogo chega sozinha ("Reiniciar agora?"). Com a chave configurada no CI, o app também oferece o APK 1.4.0, que instala por cima sem perder o progresso.
