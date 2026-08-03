$ErrorActionPreference = "Stop"

$taskRoot = Split-Path -Parent $PSScriptRoot
$venvPython = Join-Path $taskRoot ".venv\Scripts\python.exe"

Set-Location $taskRoot

if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    throw "Python launcher missing. Install Python 3.11, then rerun this script."
}

& py -3.11 -c "import sys; print(sys.version)"
if ($LASTEXITCODE -ne 0) {
    throw "Python 3.11 missing. Install it, then rerun this script."
}

if (-not (Test-Path $venvPython)) {
    Write-Output "Creating .venv with Python 3.11"
    & py -3.11 -m venv .venv
}

Write-Output "Installing Python dependencies"
& $venvPython -m pip install --upgrade pip
& $venvPython -m pip install -r requirements.txt

$requiredTools = @("ffmpeg", "latex", "dvisvgm", "node", "npm.cmd")
$missingTools = @($requiredTools | Where-Object { -not (Get-Command $_ -ErrorAction SilentlyContinue) })
if ($missingTools.Count -gt 0) {
    throw "Missing system tools: $($missingTools -join ', '). Install FFmpeg, MiKTeX, and Node.js LTS as needed."
}

Write-Output "Installing Remotion dependencies"
Push-Location (Join-Path $taskRoot "remotion")
try {
    & npm.cmd ci
} finally {
    Pop-Location
}

Write-Output "Setup complete"
Write-Output "Next: .\.venv\Scripts\python.exe scripts\run_pipeline.py --to segment"
