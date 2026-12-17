$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$hookSource = Join-Path $PSScriptRoot "pre-commit"
$hookTarget = Join-Path $root ".git/hooks/pre-commit"

Copy-Item -Path $hookSource -Destination $hookTarget -Force
Write-Host "Pre-commit hook installed: $hookTarget"
