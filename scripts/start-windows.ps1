Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
if (-not (Test-Path ".venv\\Scripts\\python.exe")) {
  throw "Environment missing. Run scripts/setup-windows.ps1 first."
}
& .\\.venv\\Scripts\\python.exe -m uvicorn static_core.main:app --host 127.0.0.1 --port 8765
