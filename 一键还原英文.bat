@echo off
setlocal
cd /d "%~dp0"

if "%~1"=="" (
  powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\uninstall.ps1"
) else (
  powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\uninstall.ps1" -GameDirectory "%~1"
)
set "RC=%ERRORLEVEL%"
echo.
if not "%RC%"=="0" (
  echo Restore failed. If a backup is missing, use Steam to verify the game files.
)
pause
exit /b %RC%
