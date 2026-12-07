@echo off
chcp 65001 >nul
set "USB_ROOT=%~dp0"
set "OLLAMA_MODELS=%USB_ROOT%ollama\data"
set "OLLAMA_EXE=%USB_ROOT%ollama\ollama.exe"

:menu
cls
echo ==================================================
echo   PORTABLE AI MENU (D:\ollama\data)
echo ==================================================
echo   [1] Qwen Coder 7B (qwen-coder-7b)
echo   [2] Qwen 2.5 Coder (qwen2.5-coder:latest)
echo   [3] Llama 3.1 8B (llama3.1:8b)
echo   [0] Вихід
echo ==================================================
set /p choice="Оберіть модель (1-3): "

if "%choice%"=="1" "%OLLAMA_EXE%" run qwen-coder-7b
if "%choice%"=="2" "%OLLAMA_EXE%" run qwen2.5-coder:latest
if "%choice%"=="3" "%OLLAMA_EXE%" run llama3.1:8b
if "%choice%"=="0" exit

echo.
pause
goto menu