@echo off
cd /d "%~dp0"
title LaundryKu - Data Demonstrasi
where py >nul 2>nul
if %errorlevel%==0 (
    py -3 app.py --demo
) else (
    python app.py --demo
)
if errorlevel 1 (
    echo.
    echo LaundryKu tidak dapat dijalankan.
    echo Pastikan Python 3 sudah terpasang dan Tkinter tersedia.
    pause
)
