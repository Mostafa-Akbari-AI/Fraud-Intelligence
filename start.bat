@echo off
cd /d "%~dp0"
if not defined FRAUD_PORT set FRAUD_PORT=8000
.venv\Scripts\python.exe -m uvicorn api:app --host 127.0.0.1 --port %FRAUD_PORT%
