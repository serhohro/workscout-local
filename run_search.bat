@echo off
chcp 65001 > nul
echo Запуск пошуку вакансій через AnythingLLM...
python auto_agent.py --mode search --role "Data Analyst" --location "Hamburg"
pause