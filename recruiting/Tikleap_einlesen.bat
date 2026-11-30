@echo off
chcp 65001 >nul
title EMU Recruiting - Tikleap einlesen
cd /d "%~dp0"
echo.
echo ================================================
echo   EMU Recruiting - Tikleap-Listen einlesen
echo ================================================
echo.
python tikleap_import.py
echo.
echo ================================================
echo.
echo Fertig. Die 30er-Liste liegt in backstage_charge.txt
echo.
pause
