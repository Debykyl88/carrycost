@echo off
rem Double-click to start the Agent Monitor; it opens in your browser. Close this window to stop it.
cd /d "%~dp0"
python agent_monitor.py
pause
