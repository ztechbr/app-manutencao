@echo off
rem Maximo Lock - execucao local no Windows para DEMONSTRACAO (dados ficticios). ADR-024.
rem Sobe API + web (http://127.0.0.1:8000/web), worker OCR e painel (http://127.0.0.1:8501) em janelas separadas.
rem Uso: executar.bat          sobe tudo
rem      executar.bat api      sobe so API/web e worker OCR
rem Servidor/Easypanel: use DockerFile_controle e DockerFile_dashboard (docs\implementacao\operacao.md, secao 5).
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"

set "ROOT=%CD%"
set "PY=%ROOT%\.venv\Scripts\python.exe"
set "PYTHONPATH=%ROOT%\backend;%ROOT%\ocr_worker;%ROOT%\dashboard"
set "PYTHONUTF8=1"
set "MAXIMOLOCK_API_URL=http://127.0.0.1:8000"
set "MODE=%~1"
if "%MODE%"=="" set "MODE=tudo"

if exist "%PY%" goto :deps
echo [1/4] Criando ambiente Python em .venv ...
set "BASEPY="
where py >nul 2>nul && py -3.14 -c "import sys" >nul 2>nul && set "BASEPY=py -3.14"
if not defined BASEPY where python >nul 2>nul && set "BASEPY=python"
if not defined BASEPY (
    echo ERRO: Python 3.14 nao encontrado. Instale o Python 3.14 e execute novamente.
    goto :fail
)
%BASEPY% -c "import sys; sys.exit(0 if sys.version_info >= (3, 14) else 1)"
if errorlevel 1 (
    echo ERRO: e necessario Python 3.14 ou superior.
    goto :fail
)
%BASEPY% -m venv .venv || goto :fail

:deps
"%PY%" -c "import fastapi, uvicorn, streamlit" >nul 2>nul
if errorlevel 1 (
    echo [1/4] Instalando dependencias travadas de requirements.lock.txt ...
    "%PY%" -m pip install --disable-pip-version-check -q -r requirements.lock.txt || goto :fail
)

echo [2/4] Preparando segredos locais e banco de demonstracao ...
if not exist "var\secrets.env" (
    "%PY%" -m maximolock.cli gen-keys || goto :fail
)
set "FIRST=0"
if not exist "var\dev.db" set "FIRST=1"
"%PY%" -m maximolock.cli migrate || goto :fail
if "%FIRST%"=="0" goto :start
if not defined MAXIMOLOCK_SEED_PASSWORD (
    echo Primeira execucao: escolha a senha dos usuarios ficticios op.demo, consulta.demo e admin.demo.
    set /p "MAXIMOLOCK_SEED_PASSWORD=Senha com pelo menos 10 caracteres: "
)
"%PY%" -m maximolock.cli seed || goto :fail

:start
echo [3/4] Iniciando servicos ...
start "Maximo Lock - API e web" /d "%ROOT%" "%PY%" -m uvicorn maximolock.asgi:app --host 127.0.0.1 --port 8000
start "Maximo Lock - worker OCR" /min /d "%ROOT%" "%PY%" -m maximolock_ocr
if /i not "%MODE%"=="api" start "Maximo Lock - painel" /d "%ROOT%\dashboard" "%PY%" -m streamlit run maximolock_dash\app.py --server.port 8501

echo [4/4] Aguardando a API e abrindo o navegador ...
call :wait_api
start "" "http://127.0.0.1:8000/web"
if /i not "%MODE%"=="api" start "" "http://127.0.0.1:8501"
echo.
echo Pronto. Web: http://127.0.0.1:8000/web    Painel: http://127.0.0.1:8501
echo Demonstracao com dados ficticios. Para encerrar, feche as janelas "Maximo Lock".
endlocal
exit /b 0

:wait_api
for /l %%i in (1,1,40) do (
    "%PY%" "%ROOT%\docker\healthcheck.py" >nul 2>nul && exit /b 0
    timeout /t 1 /nobreak >nul
)
echo AVISO: a API nao respondeu em 40 s; veja a janela "Maximo Lock - API e web".
exit /b 0

:fail
echo.
echo Falha na preparacao. Veja a mensagem acima e docs\implementacao\operacao.md.
endlocal
pause
exit /b 1
