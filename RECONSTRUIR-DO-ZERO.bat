@echo off
setlocal
title Reconstruindo projeto
cd /d "%~dp0"

echo Limpando containers e imagens antigas deste projeto...
docker compose down --remove-orphans

echo.
echo Reconstruindo sem cache e exibindo o log completo...
docker compose build --no-cache --pull --progress=plain
if errorlevel 1 (
  echo.
  echo A compilacao falhou. Tire uma captura das linhas que aparecem logo acima de ERROR.
  pause
  exit /b 1
)

echo.
echo Iniciando o sistema...
docker compose up
pause
