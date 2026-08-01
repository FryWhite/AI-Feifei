$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot ".venv\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $python)) {
    throw "Missing .venv. Create it and install project dependencies first."
}

Push-Location $projectRoot
try {
    & $python -m pytest -q
    if ($LASTEXITCODE -ne 0) { throw "Tests failed; packaging stopped." }
    & $python -m PyInstaller --noconfirm --clean "packaging\aipet.spec"
    if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed." }
    Write-Host "Build complete: $projectRoot\dist\AI-Feifei\AI-Feifei.exe"
}
finally {
    Pop-Location
}
