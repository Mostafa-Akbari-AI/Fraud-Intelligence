@echo off
cd /d "%~dp0"
if not defined FRAUD_STREAMLIT_PORT set FRAUD_STREAMLIT_PORT=8501
.venv\Scripts\python.exe -m streamlit run streamlit_app.py --server.address 127.0.0.1 --server.port %FRAUD_STREAMLIT_PORT% --server.headless true
