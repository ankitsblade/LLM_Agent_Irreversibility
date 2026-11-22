param(
    [Parameter(Mandatory=$true)][string]$Script,
    [Parameter(ValueFromRemainingArguments=$true)][string[]]$ScriptArguments
)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot
$env:PYTHONHASHSEED = '17'
$env:PYTHONUTF8 = '1'
$env:CUBLAS_WORKSPACE_CONFIG = ':4096:8'
$env:TOKENIZERS_PARALLELISM = 'false'
$env:HF_HUB_DISABLE_TELEMETRY = '1'
$env:HF_HUB_DISABLE_XET = '1'
# Keep project model data separate; authentication uses the normal HF token store.
$env:HF_HUB_CACHE = Join-Path $projectRoot '.cache\huggingface\hub'
& (Join-Path $projectRoot '.venv\Scripts\python.exe') -u $Script @ScriptArguments
exit $LASTEXITCODE
