$ErrorActionPreference = "Stop"
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)

if (Get-Command python -ErrorAction SilentlyContinue) {
  python demo_app/server.py
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
  py -3 demo_app/server.py
} else {
  Write-Host "Python was not found. Install Python or run this from a Python-enabled environment."
  exit 1
}

