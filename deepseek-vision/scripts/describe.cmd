@echo off
setlocal EnableExtensions EnableDelayedExpansion

rem Cross-platform Windows launcher for deepseek-vision.
rem %~dp0 resolves describe.py relative to this file, not the current directory.

where py >nul 2>nul
if not errorlevel 1 (
    py -3 "%~dp0describe.py" %*
    exit /b !errorlevel!
)

where python >nul 2>nul
if not errorlevel 1 (
    python "%~dp0describe.py" %*
    exit /b !errorlevel!
)

echo deepseek-vision: Python 3 was not found. 1>&2
echo Install Python 3 from https://www.python.org/downloads/windows/ and run this launcher again. 1>&2
exit /b 127
