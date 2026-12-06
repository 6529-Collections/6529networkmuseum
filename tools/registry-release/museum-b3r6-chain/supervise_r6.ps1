# Runs run_r6.ps1 until release 6 of the beta.3 registry is sealed. NOT RUN in the dry run. A run that stops before broadcasting (an RPC error, a lagging node)
# is started again after 20 s; a transaction that reverts on chain stops everything.
$d = if ($env:MUSEUM_CHAIN_DIR) { $env:MUSEUM_CHAIN_DIR } else { $PSScriptRoot }   # this folder (README)
Set-Location $d
$log = Join-Path $d 'run.log'
foreach ($i in 1..20) {
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $d 'run_r6.ps1') *>> $log
    $code = $LASTEXITCODE
    "exit $code (attempt $i)" | Add-Content -Path $log
    if ($code -eq 0) { 'SUPERVISOR: done' | Add-Content -Path $log; exit 0 }
    $tail = (Get-Content $log -Tail 60) -join "`n"
    if ($tail -match 'failed: 0x[0-9a-fA-F]{64}') { 'SUPERVISOR: a transaction reverted on chain; stopping' | Add-Content -Path $log; exit 2 }
    Start-Sleep -Seconds 20
}
'SUPERVISOR: 20 attempts; stopping' | Add-Content -Path $log
exit 3
