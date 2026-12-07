@echo off
title Portable AI - Install
color 0B
echo ===================================================
echo     PORTABLE AI SETUP (Intel Core Ultra Edition)
echo ===================================================
echo.
powershell -ExecutionPolicy Bypass -File "%~dp0install-core.ps1"
echo.
pause
