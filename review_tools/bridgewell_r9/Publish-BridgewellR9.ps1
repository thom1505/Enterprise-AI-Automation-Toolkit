[CmdletBinding()]
param(
  [string]$Repo = (Join-Path $HOME 'Documents\Enterprise-AI-Automation-Toolkit'),
  [string]$Stage = (Join-Path $HOME 'Documents\Bridgewell_Research_Archive\R9_Review_20261218_190819_f0e18177'),
  [string]$Python = (Join-Path $HOME 'Documents\Bridgewell_AI_Runtime\r8_review\Scripts\python.exe')
)
$ErrorActionPreference = 'Stop'
$Base = '0c0c26652629a1ba8c93019ad6484a7c27dc343e'
$Git = 'C:\Program Files\Git\cmd\git.exe'
if (-not (Test-Path -LiteralPath $Git)) { $Git = (Get-Command git.exe -ErrorAction Stop).Source }
function G { & $Git -C $Repo @args; if ($LASTEXITCODE -ne 0) { throw "Git command failed: $($args[0]). Review before retrying." } }
if ((G remote get-url origin) -notmatch '^(https://github\.com/thom1505/Enterprise-AI-Automation-Toolkit(\.git)?|git@github\.com:thom1505/Enterprise-AI-Automation-Toolkit(\.git)?)$') { throw 'Unexpected remote.' }
if ((G branch --show-current) -ne 'main') { throw 'Expected main branch.' }
if (@(G status --porcelain --untracked-files=all).Count -ne 0) { G status --short; throw 'Uncommitted changes; preserve and review first.' }
G fetch origin main
if ((G rev-parse HEAD) -ne $Base -or (G rev-parse origin/main) -ne $Base) { throw 'R8 base changed. Do not reset or overwrite; review first.' }
if (-not (Test-Path -LiteralPath $Stage -PathType Container)) { throw 'Successful review stage not found.' }
if (-not (Test-Path -LiteralPath $Python -PathType Leaf)) { throw 'R8 environment missing.' }
$Temp = Join-Path $env:TEMP ('Bridgewell_Publish_' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $Temp | Out-Null
$Payload = Join-Path $Temp 'payload'
Write-Host 'VERIFYING ORIGINAL REVIEW EVIDENCE AND RECOMPUTING DIAGNOSTICS' -ForegroundColor Cyan
& $Python -B (Join-Path $PSScriptRoot 'prepare_publication.py') --repo $Repo --stage $Stage --out $Payload
if ($LASTEXITCODE -ne 0) { throw 'Publication preflight failed. Git working tree unchanged.' }
$ManifestJson = [IO.File]::ReadAllText((Join-Path $Temp 'publish_manifest.json'))
$DecodedManifest = ConvertFrom-Json -InputObject $ManifestJson
# Windows PowerShell 5.1 may emit a JSON array as one pipeline object.
$Manifest = @(foreach ($Item in $DecodedManifest) { $Item })
if ($Manifest.Count -ne 76) { throw "Unexpected release inventory: $($Manifest.Count), expected 76." }
Write-Host "PUBLICATION INVENTORY VERIFIED: $($Manifest.Count) files" -ForegroundColor Green
$Targets = @('02_Digital_Inclusion/R8_1','02_Digital_Inclusion/R9','02_Digital_Inclusion/R9_2','docs/r8-1','docs/r9','docs/r9-2','review_tools/bridgewell_r9')
foreach ($Target in $Targets) {
  if (Test-Path -LiteralPath (Join-Path $Repo $Target)) { throw "Target exists: $Target" }
}
foreach ($Entry in $Manifest) {
  if (($Entry.path -notin @('README.md','docs/index.html')) -and ($Entry.path -notmatch '^(02_Digital_Inclusion/(R8_1|R9|R9_2)/|docs/(r8-1|r9|r9-2)/|review_tools/bridgewell_r9/)')) { throw "Unexpected path: $($Entry.path)" }
  if ($Entry.path -match '(^|/)\.\.(/|$)' -or $Entry.path -match '\\|:') { throw 'Invalid release path.' }
  $Source = Join-Path $Payload $Entry.path
  if (-not (Test-Path -LiteralPath $Source -PathType Leaf) -or (Get-FileHash -LiteralPath $Source -Algorithm SHA256).Hash.ToLowerInvariant() -ne $Entry.sha256) { throw "Payload integrity failure: $($Entry.path)" }
}
# Recheck the repository after the numerical validation.
G fetch origin main
if ((G rev-parse HEAD) -ne $Base -or (G rev-parse origin/main) -ne $Base -or @(G status --porcelain --untracked-files=all).Count -ne 0) { throw 'Repository changed during preflight; no publication.' }
foreach ($Entry in $Manifest) {
  $File = Join-Path $Repo $Entry.path
  New-Item -ItemType Directory -Path (Split-Path -Parent $File) -Force | Out-Null
  Copy-Item -LiteralPath (Join-Path $Payload $Entry.path) -Destination $File
  if ((Get-FileHash -LiteralPath $File -Algorithm SHA256).Hash.ToLowerInvariant() -ne $Entry.sha256) { throw "Installed bytes differ: $($Entry.path)" }
  # Publish the exact reviewed bytes, including CSV line endings and source data.
  $Blob = G hash-object -w --no-filters -- (Join-Path $Repo $Entry.path)
  G update-index --add --cacheinfo "100644,$Blob,$($Entry.path)"
  if ((G rev-parse ":$($Entry.path)") -ne $Blob) { throw "Staged blob differs: $($Entry.path)" }
}
$Expected = @($Manifest | ForEach-Object { $_.path } | Sort-Object)
$Actual = @(G diff --cached --name-only | Sort-Object)
if (Compare-Object $Expected $Actual) { G status --short; throw 'Unexpected staged file inventory.' }
G -c 'core.whitespace=blank-at-eol,blank-at-eof,space-before-tab,cr-at-eol' diff --cached --check -- README.md docs/index.html
G diff --cached --stat
Write-Host 'PUBLISHING VERIFIED R8.1, R9 AND R9.2 TO MAIN' -ForegroundColor Cyan
G commit -m 'Bridgewell R9: audited Pacific transfer, policy and country-risk research observatories'
G push origin main
$Local = G rev-parse HEAD
$Remote = ((G ls-remote origin refs/heads/main) -split '\s+')[0]
if ($Local -ne $Remote) { throw 'Remote verification failed.' }
Write-Host "BRIDGEWELL R9 GITHUB PUBLICATION VERIFIED: $Local" -ForegroundColor Green
Write-Host 'Git publication verified; GitHub Pages deployment is separate.'
Write-Host 'https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/r8-1/dashboard.html'
Write-Host 'https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/r9/dashboard.html'
Write-Host 'https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/r9-2/dashboard.html'
G status --short
