param([switch]$FromLock)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot
if (-not (Test-Path -LiteralPath '.venv\Scripts\python.exe')) {
    py -3.13 -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Virtual environment creation failed.' }
}
$projectPython = Join-Path $projectRoot '.venv\Scripts\python.exe'
$localWheel = Join-Path $projectRoot '.cache\wheels\torch-2.7.1+cu126-cp313-cp313-win_amd64.whl'
if (Test-Path -LiteralPath $localWheel) {
    if ((Get-FileHash -LiteralPath $localWheel -Algorithm SHA256).Hash -ne 'a38a903c9b55cea1217100e0851b25659765b6bb8cd75e6de6bbf0063a2cd51e') { throw 'Local torch wheel hash mismatch.' }
    & $projectPython -m pip install --no-cache-dir $localWheel
} else {
    & $projectPython -m pip install --no-cache-dir 'torch==2.7.1+cu126' --index-url https://download.pytorch.org/whl/cu126
}
if ($LASTEXITCODE -ne 0) { throw 'CUDA PyTorch installation failed.' }
$dependencyFile = if ($FromLock) { 'requirements.txt' } else { 'requirements.in' }
& $projectPython -m pip install --no-cache-dir -r $dependencyFile
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
& $projectPython -m pip install --no-deps --no-build-isolation -e .
if ($LASTEXITCODE -ne 0) { throw 'Project installation failed.' }
& $projectPython -m pip check
if ($LASTEXITCODE -ne 0) { throw 'Dependency consistency check failed.' }
