@echo off
setlocal
title Parando projeto

REM Garante que os comandos sejam executados na pasta do projeto.
cd /d "%~dp0"

docker compose down
pause
