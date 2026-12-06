@echo off
rem Double-click in Explorer to remove Starnoth (the add-on and its starmap route line).
title Remove Starnoth
cd /d "%~dp0"
echo === Remove Starnoth ===
echo.
if not exist "%~dp0install.ps1" (
    echo Extract the whole zip first, then run "Uninstall Starnoth.bat" from the extracted folder.
    goto end
)
set "answer="
set /p answer="Remove the Starnoth add-on from Wesnoth? [y/N] "
if /i "%answer:~0,1%"=="y" (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1" -Uninstall
) else (
    echo Nothing was changed.
)
:end
echo.
pause
