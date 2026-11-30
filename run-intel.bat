@echo off
title Giveaway Intel AI
cd /d "%~dp0"
py -3.11 -m pip install "Flask>=2.3,<4"
if errorlevel 1 (
  echo Flask installation failed.
  pause
  exit /b 1
)
start "" http://127.0.0.1:5055
py -3.11 intel_app.py
pause
