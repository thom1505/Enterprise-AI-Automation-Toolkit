[CmdletBinding()]
param(
    [string]$Repo = (Join-Path $HOME 'Documents\Enterprise-AI-Automation-Toolkit'),
    [string]$Evidence = '',
    [string]$Python = (Join-Path $HOME 'Documents\Bridgewell_AI_Runtime\r8_review\Scripts\python.exe')
)
$ErrorActionPreference = 'Stop'
$Base = '0c0c26652629a1ba8c93019ad6484a7c27dc343e'
$RawHash = 'f5dee7fe1d59f508fdd7ce0fce8e599c1451d123a8c0bb9e6f97fd9177362781'
$Git = 'C:\Program Files\Git\cmd\git.exe'
if (-not (Test-Path -LiteralPath $Git)) { $Git = (Get-Command git.exe -ErrorAction Stop).Source }
function G { & $Git -C $Repo @args; if ($LASTEXITCODE -ne 0) { throw "Git check failed: $($args[0])" } }
function Check([string]$Operation) { if ($LASTEXITCODE -ne 0) { throw "$Operation failed; no publication performed." } }
if ((G rev-parse HEAD) -ne $Base) { throw 'Expected the reviewed R8 commit. Do not reset or overwrite your repository.' }
if (@(G status --porcelain --untracked-files=all).Count -ne 0) { throw 'Preserve local changes before replay.' }
if (-not (Test-Path -LiteralPath $Python -PathType Leaf)) { throw 'Existing R8 Python environment missing. Provide -Python.' }
$Archive = Join-Path $HOME 'Documents\Bridgewell_Research_Archive'
if (-not $Evidence) {
    $Candidates = @(Get-ChildItem -LiteralPath $Archive -Directory -Filter 'R8_Pacific_*' | Where-Object {
       $Raw = Join-Path $_.FullName 'source/external_raw_wdi.json'
       (Test-Path -LiteralPath $Raw -PathType Leaf) -and ((Get-FileHash -LiteralPath $Raw -Algorithm SHA256).Hash.ToLowerInvariant() -eq $RawHash)
    })
    if ($Candidates.Count -ne 1) { throw "Expected exactly one archived Pacific source matching the locked run. Supply -Evidence to choose." }
    $Evidence = $Candidates[0].FullName
}
if (-not (Test-Path -LiteralPath $Evidence -PathType Container)) { throw 'Original research evidence missing.' }
$Stage = Join-Path $Archive ('R9_Review_' + (Get-Date -Format 'yyyyMMdd_HHmmss') + '_' + [guid]::NewGuid().ToString('N').Substring(0,8))
New-Item -ItemType Directory -Path $Stage | Out-Null
Write-Host "Review stage: $Stage"
Write-Host "Evidence: $Evidence"
& $Python -m pip check
Check 'Dependency check'
& $Python -B -m unittest discover -s $PSScriptRoot -p 'test_*.py' -v
Check 'Independent unit tests'
& $Python -B (Join-Path $PSScriptRoot 'audit_r81.py') --repo $Repo --archive $Evidence --stage $Stage
Check 'Pacific source audit, computational replay, and report validation'
$Audited = Join-Path $Stage '02_Digital_Inclusion/R8_1/results'
$Policy = Join-Path $Stage 'R9_Policy'
$Coverage = Join-Path $Stage 'R92_Caribbean_Risk'
& $Python -B (Join-Path $PSScriptRoot 'policy_audit.py') --results $Audited --out $Policy
Check 'Combined policy diagnostics'
& $Python -B (Join-Path $PSScriptRoot 'coverage_stress.py') --results (Join-Path $Repo '02_Digital_Inclusion/R8/results') --raw (Join-Path $Repo '02_Digital_Inclusion/R7c/r7b_snapshot/results/raw_wdi.json') --out $Coverage
Check 'Caribbean country-risk diagnostics'
$Node = Get-Command node.exe -ErrorAction SilentlyContinue
if ($Node) {
    & $Node.Source (Join-Path $PSScriptRoot 'test_dashboard.js') (Join-Path $Policy 'policy-dashboard.html') (Join-Path $Policy 'dashboard_test.json')
    Check 'Policy dashboard interaction simulation'
}
$Audit = Join-Path $Stage '02_Digital_Inclusion/R8_1/AUDIT.json'
Get-Content -LiteralPath $Audit -Encoding UTF8
Get-Content -LiteralPath (Join-Path $Policy 'summary.json') -Encoding UTF8
Get-Content -LiteralPath (Join-Path $Coverage 'summary.json') -Encoding UTF8
$Zip = Join-Path $Stage 'Bridgewell_Validated_Review_Evidence.zip'
# Package only the reviewed source/results/audit and diagnostic tables; keep duplicate replay outside zip.
Compress-Archive -LiteralPath @((Join-Path $Stage '02_Digital_Inclusion/R8_1'),$Policy,$Coverage) -DestinationPath $Zip
Get-FileHash -LiteralPath $Zip -Algorithm SHA256
Write-Host 'BRIDGEWELL REVIEW PIPELINE COMPLETE - NO RESULTS PUBLISHED' -ForegroundColor Green
Write-Host "Review evidence ZIP: $Zip"
Write-Host "Combined forecast dashboard: $(Join-Path $Stage 'docs/r8-1/dashboard.html')"
Write-Host "Policy dashboard: $(Join-Path $Policy 'policy-dashboard.html')"
Write-Host "Country-risk research: $Coverage"
