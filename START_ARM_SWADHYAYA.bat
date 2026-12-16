@echo off
cd /d "%~dp0"
python start_arm_swadhyaya.py
if errorlevel 1 pause
