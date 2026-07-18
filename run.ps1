# Launch the JibonRekha Streamlit dashboard from PowerShell.
# Usage:  .\run.ps1

Set-Location -Path $PSScriptRoot

if (-not (Test-Path ".\.venv\Scripts\streamlit.exe")) {
    Write-Host "[run.ps1] Virtual environment or streamlit not found." -ForegroundColor Yellow
    Write-Host "[run.ps1] Create it first:  py -3.10 -m venv .venv"
    Write-Host "[run.ps1] Then install:     .\.venv\Scripts\pip install -r requirements.txt"
    exit 1
}

$env:PYTHONPATH = $PSScriptRoot
& ".\.venv\Scripts\streamlit.exe" run ".\app\main.py"
