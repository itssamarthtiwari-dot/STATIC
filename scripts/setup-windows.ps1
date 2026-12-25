Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

Write-Host "STATIC setup — Windows 11" -ForegroundColor Cyan
if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
  Write-Host "Python 3.11+ was not found. Install Python from https://www.python.org/downloads/windows/ and enable the Python launcher." -ForegroundColor Yellow
  exit 1
}

py -3.11 -m venv .venv
& .\\.venv\\Scripts\\python.exe -m pip install --upgrade pip
& .\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
Write-Host "Setup complete. Start Ollama separately, then run the start script." -ForegroundColor Green
