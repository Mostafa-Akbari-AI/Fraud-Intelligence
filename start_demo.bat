@echo off
cd /d "%~dp0"
if not defined FRAUD_PORT set FRAUD_PORT=8001
set FRAUD_DEMO=1
if not exist data\demo mkdir data\demo
for /f %%i in ('powershell -NoProfile -Command "[guid]::NewGuid().ToString()"') do set FRAUD_DEMO_ID=%%i
set "FRAUD_DB=%~dp0data\demo\%FRAUD_DEMO_ID%.sqlite3"
echo Demonstration workspace: a new isolated history. Normal history is unchanged.
.venv\Scripts\python.exe -m uvicorn api:app --host 127.0.0.1 --port %FRAUD_PORT%
