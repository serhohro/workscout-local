@echo off
chcp 65001 > nul
cls

:: Ensure execution in the directory where this batch file is located
cd /d "%~dp0"

echo ===================================================
echo   JOB SEARCH AND ANALYSIS ACROSS ALL ROLES (HAMBURG)
echo ===================================================

echo.
echo [1/5] Searching jobs: Data Analyst...
python auto_agent.py --role "Data Analyst" --location "Hamburg" --limit 3 --sites indeed glassdoor arbeitsagentur
timeout /t 35 /nobreak > nul

echo.
echo [2/5] Searching jobs: AI Data Analyst...
python auto_agent.py --role "AI Data Analyst" --location "Hamburg" --limit 3 --sites indeed glassdoor arbeitsagentur
timeout /t 35 /nobreak > nul

echo.
echo [3/5] Searching jobs: Analytics Engineer / BI Engineer...
python auto_agent.py --role "BI / Analytics Engineer" --location "Hamburg" --limit 3 --sites indeed glassdoor arbeitsagentur
timeout /t 35 /nobreak > nul

echo.
echo [4/5] Searching jobs: Python Developer...
python auto_agent.py --role "Python/Software Developer" --location "Hamburg" --limit 3 --sites indeed glassdoor arbeitsagentur
timeout /t 35 /nobreak > nul

echo.
echo [5/5] Searching jobs: DevOps Engineer...
python auto_agent.py --role "DevOps" --location "Hamburg" --limit 3 --sites indeed glassdoor arbeitsagentur

echo.
echo ===================================================
echo   All directions successfully processed!
echo ===================================================
pause
```[cite: 4]

Збережіть цей код у ваш файл `search_all_tech_jobs.bat`, після чого пайплайн збиратиме вакансії з Indeed, Glassdoor та офіційної німецької біржі праці Arbeitsagentur одночасно[cite: 4].