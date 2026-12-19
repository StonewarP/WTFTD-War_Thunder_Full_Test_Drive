@echo off
cd /d "%~dp0"
rem WTFTD needs Python 3.14+ (compression.zstd reads the installed game): py -3.14 when it's there, even if it isn't the default python
set "PY="
set "PYW=pythonw"
py -3.14 -c "import compression.zstd" >nul 2>nul && (set "PY=py -3.14" & set "PYW=pyw -3.14")
if not defined PY (
  python -c "import compression.zstd" >nul 2>nul && set "PY=python"
)
if not defined PY (echo Python 3.14+ is required: https://www.python.org/downloads/ & pause & exit /b 1)
rem no option: run without a console window (pythonw); the app window's closing stops it, messages go to .cache\wtftd.log
if "%~1"=="" (
  if not "%PY%"=="python" (start "" %PYW% -m wtftd & exit /b 0)
  where pythonw >nul 2>nul && (start "" pythonw -m wtftd & exit /b 0)
)
title WTFTD - War Thunder Full Test Drive
%PY% -m wtftd %*
