# Sends release 6's Safe transactions to the beta.3 Sepolia registry 0xD21b24aE64D82685B0752db11Fe6af473999A55C, in
# the order of safetxs.json: any registration SafeTxs (none expected), then every release-6 batch (the first opens
# release 6, the last seals it). Signed by two of the 2-of-3 test Safe's owners and sent by the shared deployer, as
# releases 1 to 5 did. Resumable: each step reads the chain first (batches_r6.py next).
# NOT RUN in the dry run. Run it only on the owner's go, after pin_r6.py (every step and check) and the final dry
# run on the commit being released. Nothing prints a key or a password.
param([string]$Rpc = $(if ($env:MUSEUM_RPC) { $env:MUSEUM_RPC } else { 'https://ethereum-sepolia-rpc.publicnode.com' }))
$ErrorActionPreference = 'Stop'
$env:MUSEUM_RPC = $Rpc
# settings (README): the signer module, this folder, the sender repository, the signer names
Import-Module $(if ($env:MUSEUM_SIGNER_MODULE) { $env:MUSEUM_SIGNER_MODULE } else { Join-Path $PSScriptRoot 'Signer.psm1' }) -Force
$Dir = if ($env:MUSEUM_CHAIN_DIR) { $env:MUSEUM_CHAIN_DIR } else { $PSScriptRoot }
$Repo = if ($env:MUSEUM_SENDER_REPO) { $env:MUSEUM_SENDER_REPO } else { Join-Path $PSScriptRoot '..\prov-deploy-beta1' }   # release 3's sender repository: script/ExecFile.s.sol
$Deployer = '0x26A3f4505145b5E6164260cc868e50ddd9863697'
$Safe = '0x87BD1Be4FbDEf9251C318b4870542217AA2AdB68'
$Registry = '0xD21b24aE64D82685B0752db11Fe6af473999A55C'
$RuntimeHash = '0x8db79d74b0818f766048928187d7d186a7688f0e1c3494bc6db122830207b958'
$Signers = @("$env:MUSEUM_SAFE_SIGNERS" -split ',' | ForEach-Object { $_.Trim() } | Where-Object { $_ })   # sorted by address, as release 3's run.ps1
$DeployerSigner = "$env:MUSEUM_DEPLOYER_SIGNER".Trim()
if ($Signers.Count -ne 2) { throw 'set MUSEUM_SAFE_SIGNERS to two Safe owners'' signer names, sorted by owner address' }
if (-not $DeployerSigner) { throw 'set MUSEUM_DEPLOYER_SIGNER to the deployer''s signer name' }
$Log = Join-Path $Dir 'live-log.jsonl'

function Py([string[]]$A) { Push-Location $Dir; try { return (Invoke-Tool 'python' (@('-I', 'batches_r6.py') + $A)).Trim() } finally { Pop-Location } }

function Wait-NoPending {
    foreach ($i in 1..30) {
        $l = (Invoke-Tool cast @('nonce', $Deployer, '--block', 'latest', '--rpc-url', $Rpc)).Trim()
        $p = (Invoke-Tool cast @('nonce', $Deployer, '--block', 'pending', '--rpc-url', $Rpc)).Trim()
        if ($l -eq $p) { return }
        Start-Sleep -Seconds 6
    }
    throw 'the deployer has a pending transaction from another process; stopping'
}

if ((Invoke-Tool cast @('chain-id', '--rpc-url', $Rpc)).Trim() -ne '11155111') { throw 'not Sepolia' }
if ((Invoke-Tool cast @('codehash', $Registry, '--rpc-url', $Rpc)).Trim() -ne $RuntimeHash) { throw 'the registry is not deployed with the beta.3 code' }
if ((Invoke-Tool cast @('call', $Registry, 'owner()(address)', '--rpc-url', $Rpc)).Trim() -ne $Safe) { throw 'the Safe does not own the registry' }
if ((Invoke-Tool cast @('call', $Registry, 'frozen()(bool)', '--rpc-url', $Rpc)).Trim() -ne 'false') { throw 'the registry is frozen' }
$plan = Get-Content -Raw (Join-Path $Dir 'plan.json') | ConvertFrom-Json
if ($plan.release -ne 6 -or $plan.draft -ne $true -or $plan.records.Count -lt 1) { throw 'plan.json is not a release-6 plan with records' }
$pinned = Get-Content -Raw (Join-Path $Dir 'pinned.json') | ConvertFrom-Json
$idx = $pinned.PSObject.Properties | Where-Object { $_.Name -eq 'index:file-index.json' }
if (-not $idx -or $idx.Value -ne $plan.rootCid) { throw 'the pinned file index is not plan.json''s rootCid: run pin_r6.py first' }
$txs = Get-Content -Raw (Join-Path $Dir 'safetxs.json') | ConvertFrom-Json
while ($true) {
    $next = Py @('next')
    if ($next -eq '-1') { break }
    $n = [int]$next
    $hash = Py @('hash', "$n")
    $sigs = '0x'
    foreach ($s in $Signers) { $sigs += (Invoke-Signed $s 'cast' @('wallet', 'sign', '--no-hash', $hash)).Trim().Substring(2) }
    $null = Py @('exec', "$n", $sigs)
    Copy-Item (Join-Path $Dir "exec-$n.hex") (Join-Path $Repo 'test\fixtures\exec-current.hex') -Force
    Wait-NoPending
    Push-Location $Repo
    try {
        $a = @('script', 'script/ExecFile.s.sol:ExecFile', '--sig', 'run(address,string)', $Safe, 'test/fixtures/exec-current.hex',
            '--rpc-url', $Rpc, '--broadcast', '--sender', $Deployer, '--slow', '--skip-simulation', '--gas-estimate-multiplier', '130')
        $null = Invoke-Signed $DeployerSigner 'forge' $a
        $run = Get-Content -Raw (Join-Path $Repo 'broadcast\ExecFile.s.sol\11155111\run-latest.json') | ConvertFrom-Json
        foreach ($rc in $run.receipts) {
            $entry = [ordered]@{ step = $txs[$n].label; tx = $rc.transactionHash; status = $rc.status; gasUsed = [Convert]::ToInt64($rc.gasUsed, 16); block = [Convert]::ToInt64($rc.blockNumber, 16) }
            ($entry | ConvertTo-Json -Compress) | Add-Content -Path $Log -Encoding utf8
            Write-Host ("{0}: {1} gas {2:N0} status {3}" -f $txs[$n].label, $rc.transactionHash, $entry.gasUsed, $rc.status)
            if ($rc.status -ne '0x1') { throw "$($txs[$n].label) failed: $($rc.transactionHash)" }
        }
    }
    finally { Pop-Location }
}
Write-Host 'done'
