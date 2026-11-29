# NECROMÁQUINA: O EVANGELHO DA FERRUGEM — Protocol: Nexus 2184

Estratégia de base isométrica (estilo Clash of Clans) num mundo **dungeon-punk** pós-apocalíptico. Você constrói uma colônia de Renegados na borda da cratera d'**A Ruptura**, evolui o Núcleo Clandestino e invade postos dos Tecno-Pontífices com tropas Magitek, UAPs de apoio e os três heróis da Trupe: **Kael**, **Valeria** e **Lyr**.

- Pacote Android `com.sturtew.necromaquina`, versão **1.2.0** (versionCode 2, conteúdo do jogo v3)
- O jogo é um único `web/index.html` em canvas 2D, com modelos 3D/2.5D pré-renderizados (`web/nm_sprites/`), trilha chiptune e efeitos sintetizados em tempo real
- Roda no navegador e no Android (WebView nativa em tela cheia, com atualizações automáticas)

## Lore em 30 segundos
Uma sonda corporativa perfurou fundo demais, e a humanidade desceu pelas paredes da cratera para erguer **Kármenor**, uma cidade-abismo vertical. Lá, a vida vale a Voltagem Anímica que carrega e a piedade é crime (*Síndrome do Parasita*). Kael sangra Luz-Líquida, o combustível Magitek mais puro que existe, e por isso é caçado. A história completa está em [`docs/LORE.md`](docs/LORE.md) e dentro do jogo, em 📜 Arquivos de Kármenor.

## Estrutura do repositório
```
necromaquina-nexus-2184/
├── .github/workflows/build-android-apk.yml  # CI: compila APK + AAB e publica na Release (tags v*)
├── android/                                 # projeto Android Studio (WebView nativa, atualizador, assinatura)
│   ├── app/src/main/java/com/sturtew/necromaquina/   MainActivity · WebBundle · Updater
│   └── GERAR-APK.bat                        # gera o APK no Windows com dois cliques
├── web/                                     # o jogo (copiado para o APK em cada build)
│   ├── index.html
│   ├── nm_sprites/                          # atlas WebP dos modelos 3D/2.5D e texturas HD
│   └── assets/SPLASH_PROMPT.md              # coloque aqui splash_karmenor.png (opcional)
├── patches/balance_v1.json                  # balanceamento remoto aplicado no boot
├── supabase/schema.sql                      # banco da Arena Online (multijogador)
├── docs/                                    # GDD, lore, áudio, atualizações
├── version.json                             # manifesto OTA lido na tela de carregamento
├── RELEASE_NOTES.md                         # texto da próxima Release
└── README.md
```

## Rodar no computador
Abra `web/index.html` direto no Chrome ou no Edge: funciona offline.

Para testar também a verificação OTA, sirva a pasta por http:
```
cd web
python -m http.server 8080      # e abra http://localhost:8080
```

## Gerar o APK

### Windows, com dois cliques
1. Instale o **Android Studio** e abra-o uma vez (ele baixa o SDK).
2. Na pasta `android/`, dê dois cliques em **`GERAR-APK.bat`**. O arquivo `Necromaquina-1.2.0.apk` aparece na própria pasta `android/`.

### Android Studio
1. **File > Open** e escolha a pasta **`android/`**.
2. Espere o Gradle Sync terminar.
3. Em **Build > Select Build Variant…**, escolha `release`.
4. **Build > Generate App Bundles or APKs > Generate APKs**. Clique em *locate* para achar `app/build/outputs/apk/release/app-release.apk`.

O build copia `../web` para dentro do APK automaticamente (tarefa `syncWebAssets`), então o jogo nunca fica duplicado no repositório.

### GitHub Actions (automático)
Todo push na `main` gera o APK e o AAB como *artefatos* do workflow. Toda tag `v*` cria uma **Release** com (sem os Secrets da chave, só os dois últimos itens são publicados):
- `Necromaquina-x.y.z.apk` e `.aab`
- `update.json`, `www-bundle.zip` e `Necromaquina.apk` (usados pelo atualizador do app)

## Subir para o GitHub (primeira vez)
1. Crie o repositório **público** `necromaquina-nexus-2184` em github.com, **sem** README.
2. Nesta pasta, rode:
   ```
   git init -b main
   git add .
   git update-index --chmod=+x android/gradlew
   git commit -m "Necromáquina 1.2.0"
   git remote add origin https://github.com/SturtEw/necromaquina-nexus-2184.git
   git push -u origin main
   ```
   Se preferir, use o **GitHub Desktop**: *Add local repository*, depois *Publish*.
3. **Cadastre a chave de assinatura** em *Settings > Secrets and variables > Actions > New repository secret*:

   | Secret | Valor |
   |---|---|
   | `KEYSTORE_BASE64` | o arquivo `android/necromaquina-release.jks` em Base64. No PowerShell: `[Convert]::ToBase64String([IO.File]::ReadAllBytes("android\necromaquina-release.jks")) \| Set-Clipboard` |
   | `KEYSTORE_PASSWORD` | `storePassword` do `android/keystore.properties` |
   | `KEY_ALIAS` | `necromaquina` |
   | `KEY_PASSWORD` | `keyPassword` do `android/keystore.properties` |

4. Publique uma Release:
   ```
   git tag v1.2.0
   git push origin --tags
   ```

> ⚠️ **A chave `necromaquina-release.jks` é o que permite atualizar o app sem perder o progresso.** O `.gitignore` impede que ela vá para o GitHub. Guarde uma cópia dela e do `keystore.properties` fora do computador. Se a chave for perdida, a próxima versão vai exigir desinstalar o app.

## Atualizações sem perder o progresso
| Tipo | Como publicar | O que o jogador vê |
|---|---|---|
| Balanceamento, eventos, notas | edite `version.json` / `patches/` direto no GitHub | aplicado na próxima abertura, sem reinstalar |
| Jogo novo (`web/`) | aumente `NM_WEB_VERSION` e crie uma tag | o app baixa o jogo novo e pergunta *"Reiniciar agora?"* |
| App novo (`android/`) | aumente `NM_VERSION_CODE`/`NM_VERSION_NAME` e crie uma tag | *"Baixar e instalar"*: o Android atualiza por cima |

Os detalhes e os campos aceitos estão em [`docs/ATUALIZACOES.md`](docs/ATUALIZACOES.md).

> Quem instalou o **1.0.0** precisa instalar o **1.1.0** manualmente uma vez, por cima, sem desinstalar. O 1.0.0 procurava atualizações em outro endereço. A partir do 1.1.0, tudo chega pelo app.

## Multijogador
**⚔️ BATALHA → Central de Batalha:** Campanha (IA), **🤝 Desafio de Amigo** (código da base, funciona já) e **🌐 Arena Online** (multijogador assíncrono com servidor gratuito no Supabase). Como ligar a Arena: [`docs/MULTIJOGADOR.md`](docs/MULTIJOGADOR.md).

## Áudio
Trilha 8-bit original de 4 canais: Colônia a 108 BPM e Batalha a 148 BPM, em Ré menor. Há mais de 45 efeitos sonoros procedurais. O 🎵 do HUD liga e desliga a música separado dos efeitos, e os volumes ficam em ⚙️. Veja [`docs/AUDIO.md`](docs/AUDIO.md).

## Licença
© SturtEw. Todos os direitos reservados.
