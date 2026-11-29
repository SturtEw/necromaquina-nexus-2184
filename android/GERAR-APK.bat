@echo off
setlocal EnableExtensions EnableDelayedExpansion
title Necromaquina - gerando APK
cd /d "%~dp0"

echo ==============================================================
echo   NECROMAQUINA - gerador de APK (de dois cliques e espere)
echo ==============================================================
echo.

if not exist "settings.gradle" (
  echo [ERRO] Este arquivo precisa ficar na mesma pasta do settings.gradle.
  echo        Extraia o .zip inteiro e rode o GERAR-APK.bat de dentro da pasta extraida.
  goto :fim
)

rem ---- Java: usa o JDK que vem junto com o Android Studio
if exist "%ProgramFiles%\Android\Android Studio\jbr\bin\java.exe" (
  set "JAVA_HOME=%ProgramFiles%\Android\Android Studio\jbr"
) else if exist "%LOCALAPPDATA%\Programs\Android Studio\jbr\bin\java.exe" (
  set "JAVA_HOME=%LOCALAPPDATA%\Programs\Android Studio\jbr"
)
if not defined JAVA_HOME (
  echo [ERRO] Nao achei o Java do Android Studio. Instale o Android Studio e abra-o uma vez.
  goto :fim
)
echo Java: %JAVA_HOME%

rem ---- Android SDK
set "SDK=%ANDROID_HOME%"
if not defined SDK set "SDK=%LOCALAPPDATA%\Android\Sdk"
if not exist "%SDK%\platform-tools" if not exist "%SDK%\build-tools" (
  echo [ERRO] Nao achei o Android SDK em "%SDK%".
  echo        Abra o Android Studio uma vez e conclua o assistente inicial ^(ele baixa o SDK^).
  goto :fim
)
set "SDKF=%SDK:\=/%"
> local.properties echo sdk.dir=%SDKF%
echo SDK:  %SDK%
echo.
echo Compilando... na primeira vez demora alguns minutos (baixa o Gradle e as bibliotecas).
echo.

call gradlew.bat --no-daemon assembleRelease packageWebUpdate
if errorlevel 1 (
  echo.
  echo [ERRO] A compilacao falhou. Tire um print desta janela e mande para o Claude.
  goto :fim
)

for /f "tokens=2 delims==" %%v in ('findstr /b "NM_VERSION_NAME=" gradle.properties') do set "VER=%%v"
set "OUT=Necromaquina-%VER%.apk"
copy /y "app\build\outputs\apk\release\app-release.apk" "%OUT%" >nul

echo.
echo ==============================================================
echo   PRONTO!  %CD%\%OUT%
echo.
echo   Copie esse arquivo para o celular e toque nele para instalar.
echo   Pacote de atualizacao (para publicar): app\build\update\
echo ==============================================================
explorer /select,"%CD%\%OUT%"

:fim
echo.
pause
