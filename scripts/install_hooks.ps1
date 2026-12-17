$ErrorActionPreference = "Stop"

$hookSource = Join-Path $PSScriptRoot "pre-commit"
$hookTarget = Join-Path (Join-Path (Split-Path -Parent $PSScriptRoot) ".git/hooks") "pre-commit"

Copy-Item -Path $hookSource -Destination $hookTarget -Force
Write-Host "Pre-commit hook installed: $hookTarget"
