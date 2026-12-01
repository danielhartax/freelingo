@echo off
rem Desliga os containers do FreeLingo. Os dados ficam salvos em .\data
chcp 65001 >nul
setlocal
cd /d "%~dp0"
set "PATH=%PATH%;C:\Program Files\Docker\Docker\resources\bin"
set "LOG=%TEMP%\freelingo_down.log"
docker compose -f docker-compose.dev.yml -f docker-compose.local.yml --env-file .env down >nul 2>"%LOG%"
if errorlevel 1 (
  echo ERRO ao desligar. Detalhes:
  type "%LOG%"
  pause
  exit /b 1
)
echo FreeLingo desligado. O Docker Desktop continua aberto; feche pela bandeja se quiser liberar memoria.
if /i not "%~1"=="teste" ping -n 4 127.0.0.1 >nul
endlocal
