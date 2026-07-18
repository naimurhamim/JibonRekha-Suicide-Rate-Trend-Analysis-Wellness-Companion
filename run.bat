@echo off
REM Launch the JibonRekha Streamlit dashboard from outside VS Code.
REM Double-click this file, or run `run.bat` from a terminal.

setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\streamlit.exe" (
    echo [run.bat] Virtual environment or streamlit not found.
    echo [run.bat] Create it first:  py -3.10 -m venv .venv
    echo [run.bat] Then install:     .venv\Scripts\pip install -r requirements.txt
    pause
    exit /b 1
)

set "PYTHONPATH=%CD%"
".venv\Scripts\streamlit.exe" run "app\main.py"

endlocal
