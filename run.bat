@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo Checking Flask installation...
pip install flask >nul 2>&1

echo Starting Office Launcher...
start http://127.0.0.1:5000
python server.py
