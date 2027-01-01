@echo off
setlocal
cd /d "%~dp0"

if "%~1"=="" (
  powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\install.ps1"
) else (
  powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\install.ps1" -GameDirectory "%~1"
)
set "RC=%ERRORLEVEL%"
echo.
if not "%RC%"=="0" (
  echo Installation failed. If access was denied, right-click this file and choose "Run as administrator".
)
pause
exit /b %RC%
