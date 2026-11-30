# Deliberate failure test for the report (section 6).
#   .\scripts\failure_test.ps1 break     -> makes one test fail, commits and pushes (run turns red)
#   .\scripts\failure_test.ps1 restore   -> restores the test, commits and pushes (run turns green)
param([Parameter(Mandatory = $true)][ValidateSet("break", "restore")][string]$Mode)
$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)

$file = "tests/test_training.py"
$content = Get-Content $file -Raw

if ($Mode -eq "break") {
    if ($content -notmatch 'MIN_IN_DOMAIN_ACCURACY = 0\.8') { throw "Threshold 0.8 not found; already broken?" }
    $content = $content -replace 'MIN_IN_DOMAIN_ACCURACY = 0\.8', 'MIN_IN_DOMAIN_ACCURACY = 0.99'
    $message = "Deliberately break accuracy test (failure demo)"
}
else {
    if ($content -notmatch 'MIN_IN_DOMAIN_ACCURACY = 0\.99') { throw "Threshold 0.99 not found; already restored?" }
    $content = $content -replace 'MIN_IN_DOMAIN_ACCURACY = 0\.99', 'MIN_IN_DOMAIN_ACCURACY = 0.8'
    $message = "Restore accuracy test"
}

# Write without BOM, keep LF endings
[System.IO.File]::WriteAllText((Join-Path (Get-Location) $file), $content, (New-Object System.Text.UTF8Encoding $false))

git add $file
git commit -m $message
git push
Write-Host "`nPushed '$Mode'. Check the Actions tab and take your screenshots."
