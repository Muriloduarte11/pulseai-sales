@echo off
setlocal
cd /d "%~dp0"

echo Gerando diagnostico completo. Isso pode levar alguns minutos...
(
  echo ===== DATA =====
  date /t
  time /t
  echo.
  echo ===== DOCKER VERSION =====
  docker version
  echo.
  echo ===== COMPOSE CONFIG =====
  docker compose config
  echo.
  echo ===== BUILD COMPLETO =====
  docker compose build --progress=plain
  echo.
  echo ===== CONTAINERS =====
  docker compose ps -a
  echo.
  echo ===== LOGS =====
  docker compose logs --no-color --tail=300
) > diagnostico.txt 2>&1

echo.
echo Diagnostico salvo em: %~dp0diagnostico.txt
pause
