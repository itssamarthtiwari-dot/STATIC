Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
$venvPython = Join-Path (Get-Location) ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
  throw "Environment missing. Run scripts/setup-windows.ps1 first."
}
& $venvPython -m uvicorn static_core.main:app --host 127.0.0.1 --port 8765
