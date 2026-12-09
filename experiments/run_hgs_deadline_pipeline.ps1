$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot "route_optimize\Scripts\python.exe"

$env:HGS_SEEDS = "42,43,44,45,46,47,48,49,50,51"
$env:HGS_COMPARISON_SEEDS = "42,43,44,45,46,47,48,49,50,51"
$env:HGS_MAX_WORKERS = "16"
$env:HGS_NUM_SHARDS = "64"
$env:PYTHONUNBUFFERED = "1"
Remove-Item Env:HGS_MAX_ROUTES -ErrorAction SilentlyContinue

& $python -u (Join-Path $PSScriptRoot "run_hgs_multiseed_full.py")
if ($LASTEXITCODE -ne 0) {
    throw "HGS full-run failed with exit code $LASTEXITCODE"
}

& $python -u (Join-Path $PSScriptRoot "analyze_hgs_vs_ga.py")
if ($LASTEXITCODE -ne 0) {
    throw "HGS-vs-GA analysis failed with exit code $LASTEXITCODE"
}
