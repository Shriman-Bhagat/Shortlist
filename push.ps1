$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$repo = Read-Host 'Paste your empty private repository HTTPS URL'
if ($repo -notmatch '^https://github\.com/[A-Za-z0-9-]+/[A-Za-z0-9._-]+(\.git)?$') { throw 'Invalid GitHub repository URL' }
if (!(Test-Path .git)) { git init -b main }
git add -- .
if ($LASTEXITCODE) { throw 'Could not stage' }
git status --short
if ((Read-Host 'Review the list. Type PUSH to continue') -ne 'PUSH') { exit }
git commit -m 'Build personal opportunity tracker'
if ($LASTEXITCODE) { throw 'Commit failed or no changes. Check Git name and email.' }
git push $repo HEAD:main
