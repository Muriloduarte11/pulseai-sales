@echo off
setlocal
title Iniciando projeto
cd /d "%~dp0"

where docker >nul 2>nul
if errorlevel 1 (
  echo Docker nao foi encontrado. Instale o Docker Desktop.
  pause
  exit /b 1
)

docker info >nul 2>nul
if errorlevel 1 (
  echo Abra o Docker Desktop e aguarde ele ficar pronto.
  pause
  exit /b 1
)

echo Iniciando os containers...
docker compose up -d --build
if errorlevel 1 (
  echo.
  echo Falha ao iniciar. Execute DIAGNOSTICO.bat e envie o arquivo diagnostico.txt.
  pause
  exit /b 1
)

echo.
echo Sistema: http://localhost:3002
echo API:     http://localhost:8002/docs
echo.
timeout /t 5 /nobreak >nul
start "" "http://localhost:3002"
docker compose ps
pause
