@echo off
rem Liga o Docker Desktop (se preciso), sobe o FreeLingo e abre o navegador.
rem Uso: iniciar-freelingo.bat          (abre a pagina no final)
rem      iniciar-freelingo.bat teste    (nao abre o navegador)
chcp 65001 >nul
setlocal
cd /d "%~dp0"
set "PATH=%PATH%;C:\Program Files\Docker\Docker\resources\bin"
set "URL=http://localhost:3000"
set "LOG=%TEMP%\freelingo_up.log"
set "COMPOSE=docker compose -f docker-compose.dev.yml -f docker-compose.local.yml --env-file .env"

if not exist ".env" goto sem_env

echo [1/4] Verificando o Docker...
docker info >nul 2>&1
if not errorlevel 1 goto docker_ok
echo       Docker desligado. Iniciando o Docker Desktop...
start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"
set /a N=0
:espera_docker
docker info >nul 2>&1
if not errorlevel 1 goto docker_ok
set /a N+=1
if %N% GEQ 60 goto docker_falhou
ping -n 6 127.0.0.1 >nul
goto espera_docker

:docker_ok
echo       Docker pronto.

echo [2/4] Subindo os containers (banco, redis, backend, frontend)...
%COMPOSE% up -d >nul 2>"%LOG%"
if errorlevel 1 goto up_falhou

echo [3/4] Esperando a pagina responder (a primeira vez demora)...
set /a N=0
:espera_site
curl.exe -s -o nul -m 20 %URL%/login
if not errorlevel 1 goto site_ok
set /a N+=1
if %N% GEQ 30 goto site_ok
ping -n 4 127.0.0.1 >nul
goto espera_site

:site_ok
echo [4/4] Pronto: %URL%
if /i not "%~1"=="teste" start "" "%URL%"
echo.
echo Para desligar depois, use parar-freelingo.bat
if /i not "%~1"=="teste" ping -n 6 127.0.0.1 >nul
exit /b 0

:sem_env
echo ERRO: arquivo .env nao encontrado em %CD%
pause
exit /b 1

:docker_falhou
echo ERRO: o Docker nao ficou pronto em 5 minutos. Abra o Docker Desktop e tente de novo.
pause
exit /b 1

:up_falhou
echo ERRO ao subir os containers. Detalhes:
type "%LOG%"
pause
exit /b 1
