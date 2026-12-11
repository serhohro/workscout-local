@echo off
setlocal
chcp 65001 >nul
title WorkScout AI & Council Launcher
cd /d "%~dp0"

set "ROOT_DIR=%~dp0"
if "%ROOT_DIR:~-1%"=="\" set "ROOT_DIR=%ROOT_DIR:~0,-1%"

:: Настройки локального Ollama
set "OLLAMA_HOST=127.0.0.1:11434"
set "OLLAMA_EXE=%ROOT_DIR%\ollama\ollama.exe"
if exist "%ROOT_DIR%\ollama\data" (
    set "OLLAMA_MODELS=%ROOT_DIR%\ollama\data"
) else if exist "D:\ollama\data" (
    set "OLLAMA_MODELS=D:\ollama\data"
)

:: Путь к локальному AnythingLLM
set "ANYTHINGLLM_EXE=%ROOT_DIR%\anythingllm\AnythingLLM.exe"

echo ===================================================
echo   Запуск WorkScout AI (Ollama + AnythingLLM + Web)
echo ===================================================
echo.

:: 1. Запуск Ollama (только если ещё не запущен)
echo [1/4] Проверка Ollama Engine...
tasklist /FI "IMAGENAME eq ollama.exe" 2>nul | find /I /N "ollama.exe" >nul
if "%ERRORLEVEL%"=="1" (
    if exist "%OLLAMA_EXE%" (
        echo       Запуск локального Ollama...
        start "Ollama Engine" /min cmd /c "set OLLAMA_MODELS=%OLLAMA_MODELS% && set OLLAMA_HOST=%OLLAMA_HOST% && "%OLLAMA_EXE%" serve"
    ) else (
        echo       Запуск системного Ollama...
        start "Ollama Engine" /min cmd /c "set OLLAMA_HOST=%OLLAMA_HOST% && ollama serve"
    )
    timeout /t 3 /nobreak >nul
) else (
    echo       Ollama уже работает.
)

:: 2. Запуск AnythingLLM (только если ещё не запущен)
echo [2/4] Проверка AnythingLLM...
tasklist /FI "IMAGENAME eq AnythingLLM.exe" 2>nul | find /I /N "AnythingLLM.exe" >nul
if "%ERRORLEVEL%"=="1" (
    if exist "%ANYTHINGLLM_EXE%" (
        echo       Запуск AnythingLLM...
        start "" "%ANYTHINGLLM_EXE%"
        timeout /t 4 /nobreak >nul
    ) else (
        echo       [!] AnythingLLM.exe не найден в %ANYTHINGLLM_EXE% — пропускаю.
    )
) else (
    echo       AnythingLLM уже работает.
)

:: 3. Запуск FastAPI бэкенда (server.py)
echo [3/4] Запуск FastAPI сервера (server.py)...
if exist "%ROOT_DIR%\.venv\Scripts\python.exe" (
    start "WorkScout Council Backend" "%ROOT_DIR%\.venv\Scripts\python.exe" server.py
) else if exist "%ROOT_DIR%\venv\Scripts\python.exe" (
    start "WorkScout Council Backend" "%ROOT_DIR%\venv\Scripts\python.exe" server.py
) else (
    start "WorkScout Council Backend" python server.py
)
timeout /t 2 /nobreak >nul

:: 4. Открытие веб-интерфейса (index.html)
echo [4/4] Открытие веб-интерфейса (index.html)...
if exist "%ROOT_DIR%\index.html" (
    start "" "%ROOT_DIR%\index.html"
) else (
    echo       [!] Файл index.html не найден в корне проекта.
)

echo.
echo ===================================================
echo   Все сервисы запущены!
echo ===================================================
endlocal