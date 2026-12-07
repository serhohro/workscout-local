@echo off
chcp 65001 >nul
title Portable AI Launcher - Ollama Engine
color 0A

set "USB_ROOT=%~dp0"
set "OLLAMA_MODELS=%USB_ROOT%ollama\data"

if not exist "%OLLAMA_MODELS%" mkdir "%OLLAMA_MODELS%"

echo ===================================================
echo   Запуск Portable AI (Ollama Engine)
echo ===================================================
echo.

:: Завершуємо попередні завислі процеси
taskkill /F /IM "ollama.exe" >nul 2>&1
timeout /t 1 >nul

echo [+] Запуск Ollama Engine...
start "Ollama Engine" /B /AboveNormal "%USB_ROOT%ollama\ollama.exe" serve
timeout /t 3 >nul

echo ===================================================
echo   Двигун Ollama успішно запущено в фоні!
echo ===================================================
echo.
pause