@echo off
chcp 65001 >nul
title EMU Recruiting - Tikleap-Liste holen
cd /d "%~dp0"
python zwischenablage_holen.py
echo.
echo ================================================
echo.
pause
