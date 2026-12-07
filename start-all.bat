@echo off
setlocal
chcp 65001 >nul

set "ROOT_DIR=%~dp0"
if "%ROOT_DIR:~-1%"=="\" set "ROOT_DIR=%ROOT_DIR:~0,-1%"

set "OLLAMA_EXE=%ROOT_DIR%\ollama\ollama.exe"
set "OLLAMA_MODELS=%ROOT_DIR%\ollama\data"
set "OLLAMA_HOST=127.0.0.1:11434"
set "ANYTHINGLLM_EXE=%ROOT_DIR%\anythingllm\AnythingLLM.exe"

echo ===================================================
echo   Запуск Portable AI (Ollama + AnythingLLM)
echo ===================================================

if not exist "%OLLAMA_EXE%" (
    echo [!] Не найден ollama.exe: %OLLAMA_EXE%
    pause
    exit /b 1
)

if not exist "%ANYTHINGLLM_EXE%" (
    echo [!] Не найден AnythingLLM.exe: %ANYTHINGLLM_EXE%
    pause
    exit /b 1
)

echo [+] Запуск Ollama Engine...
start "Ollama Engine" /min cmd /c "set OLLAMA_MODELS=%OLLAMA_MODELS% && set OLLAMA_HOST=%OLLAMA_HOST% && "%OLLAMA_EXE%" serve"

timeout /t 3 /nobreak >nul

echo [+] Запуск AnythingLLM...
start "" "%ANYTHINGLLM_EXE%"

echo [OK] Готово.
endlocal