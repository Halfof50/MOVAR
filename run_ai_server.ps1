# Starts the vision model server (api/main.py at the project root) on <BindHost>:<Port>.
# Usage (from anywhere):  .\run_ai_server.ps1                       -> 0.0.0.0:8001 (reachable from other machines)
#                         .\run_ai_server.ps1 -BindHost 127.0.0.1   -> this PC only
#                         .\run_ai_server.ps1 -Port 8002
# Stop with Ctrl+C. Keep this terminal open while the backend uses the server.
# This server has NO authentication. Do not forward its port on the router; the backend reaches it locally.
#
# Needs (all inside the project): venv\ (root virtualenv), doopi_model\best.pt (checkpoint),
# "AI MODEL\" (model source, EUPE code and pretrained weights).
# Set MOVAR_CHECKPOINT to use a different checkpoint.
param([int]$Port = 8001, [string]$BindHost = '0.0.0.0')

$ErrorActionPreference = 'Stop'
$repo = $PSScriptRoot   # this script lives in the project root
$python = Join-Path $repo 'venv\Scripts\python.exe'

if (-not (Test-Path $python)) { throw "Python of the root venv not found: $python" }
if (-not (Test-Path (Join-Path $repo 'api\main.py'))) { throw "api\main.py not found in: $repo" }
if (-not (Test-Path (Join-Path $repo 'AI MODEL\third_party\EUPE\hubconf.py'))) { throw "EUPE code not found: $repo\AI MODEL\third_party\EUPE" }

# The server prints Korean text; keep the console encoding UTF-8.
$env:PYTHONIOENCODING = 'utf-8'

Push-Location $repo
try {
    Write-Host "Starting vision model server on http://${BindHost}:$Port (health: /health) ..."
    & $python -m uvicorn api.main:app --host $BindHost --port $Port
}
finally {
    Pop-Location
}
