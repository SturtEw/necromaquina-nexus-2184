# Atualizações — como funcionam

O jogo recebe atualizações de três jeitos. Nenhum deles apaga o progresso: o save fica no aparelho, numa origem fixa da WebView, e todo APK é assinado com a mesma chave.

## 1. Ajustes leves (sem reinstalar): `version.json` e `patches/`
Na tela de carregamento, o jogo baixa `https://raw.githubusercontent.com/SturtEw/necromaquina-nexus-2184/main/version.json`. O limite de espera é de 3,5 s; sem internet, ele usa a última cópia que tiver guardado.

| Campo | Efeito |
|---|---|
| `version` | Versão mais nova publicada. Se for maior que a do jogo, o jogador é avisado (no Android, o app oferece a atualização). |
| `minClientVersion` | Versões abaixo dela mostram "Atualização necessária" e não entram no jogo. |
| `patchNotesPT` | Lista de novidades, mostrada uma vez por versão. |
| `balanceOverridesUrl` | JSON de balanceamento (`patches/balance_v1.json`) aplicado no boot. |
| `maintenanceMode` / `maintenanceMessagePT` | Tela de manutenção com "Tentar de novo" e "Jogar offline". |
| `eventBannerPT` | Faixa de evento exibida após o carregamento. |
| `apkUrl` | Link do APK mais recente (usado fora do app Android). |

Exemplo de `patches/balance_v1.json`:
```json
{
  "troops":    { "SCOUT": { "hp": 240, "dps": 50 }, "MECH": { "speed": 1.4 } },
  "heroes":    { "VALKYRIE": { "baseDps": 210 } },
  "buildings": { "TURRET": { "range": 6.5 }, "RIG": { "rate": 260 } },
  "eventBannerPT": "Fim de semana da Ferrugem: Rigs produzindo mais!"
}
```
Campos aceitos:
- **Tropas:** `hp`, `dps`, `speed`, `range`, `cost`.
- **Heróis:** `baseHp`, `baseDps`, `speed`, `range`.
- **Construções:** `hp`, `cost`, `rate`, `maxBuffer`, `cap`, `range`, `fireRate`, `build`.

Por segurança, cada valor é travado entre 0,25x e 4x do original. Os valores de construções valem para estruturas novas e para batalhas.

## 2. Conteúdo novo do jogo (sem reinstalar): `www-bundle.zip`
O app Android consulta o `update.json` da **última Release**. Se `web.version` for maior que a instalada, ele baixa o jogo novo em segundo plano, confere o SHA-256 e pergunta *"Reiniciar agora?"*.

## 3. APK novo
Quando muda algo do Android (código Java, permissões, ícone), o app oferece **"Baixar e instalar"**, e o Android instala por cima da versão atual.

## Como publicar
1. Edite `web/` (o jogo) e, se for o caso, `android/`.
2. Em `android/gradle.properties`, aumente `NM_WEB_VERSION`. Se mudou o app, aumente também `NM_VERSION_CODE` e `NM_VERSION_NAME`. No `web/index.html`, `NM_CLIENT_VERSION` deve acompanhar o `version` do `version.json`.
3. Faça commit e envie, depois crie a tag:
   ```
   git tag v1.3.0
   git push origin main --tags
   ```
4. O GitHub Actions compila e cria a Release com `Necromaquina-x.y.z.apk`, `.aab`, `update.json`, `www-bundle.zip` e `Necromaquina.apk`.
5. Atualize `version.json` (`version` e `patchNotesPT`) na `main`. Os jogadores são avisados na próxima abertura.

## Desempenho e Modo Turbo Leve (1.3.0)
- Presets: **Desempenho** (50%, 30 FPS, 40 partículas), **Equilibrado** (80%, 60 FPS, 120 partículas), **Qualidade Máxima** (100%, 60 FPS, 250 partículas) e **Turbo Leve** (60%, 30 FPS, sem fauna e sem fumaça).
- O Turbo Leve entra sozinho quando o jogo fica abaixo de 24 FPS por 3 segundos. Aparece um aviso com **Reverter**; em Perfil › ⚙️ Configurações há a opção *Turbo automático (térmico)*.
- Diagnóstico no console do navegador: `nmPerfStats()`.

## App Android 1.6.0 — cache e atualizações
- O updater confere `update.json` a cada abertura do app (e ao voltar depois de 20 min). Uma falha não bloqueia a próxima tentativa.
- `webView.clearCache(true)` quando `VERSION_CODE` ou a versão do conteúdo mudam. `LOAD_NO_CACHE`, `Cache-Control: no-store` nos arquivos do jogo e URL com `?v=código.conteúdo`.
- O backup do Google exclui `nm_update.xml`, `nm_app.xml` e o pacote baixado (`files/www_live`), para que uma reinstalação não traga de volta um jogo antigo.
- Build local: a tarefa `syncWebAssets` copia `web/` para `app/build/generated/nmWebAssets/www` antes de cada compilação. Não é preciso copiar `index.html` à mão.
- Em Perfil › ⚙️ Configurações › JOGO: **🔄 Verificar atualizações** mostra o resultado (inclusive o motivo de uma falha).
