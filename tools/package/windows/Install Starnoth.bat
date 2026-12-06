@echo off
rem Double-click in Explorer to install or update Starnoth.
title Starnoth installer
cd /d "%~dp0"
echo === Starnoth installer ===
echo.
if not exist "%~dp0install.ps1" (
    echo This file was started from inside the zip. Right-click the zip, choose
    echo "Extract All...", then run "Install Starnoth.bat" from the extracted folder.
    goto end
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1" -Interactive
:end
echo.
pause
