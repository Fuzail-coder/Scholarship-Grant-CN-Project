# Run from the REPO ROOT (the folder that contains .git and CN_Project).
# It only UNTRACKS secrets/junk from Git. It does not delete your local .env.
$ErrorActionPreference = "Continue"
if (-not (Test-Path .git)) { Write-Host "Run this from the repo root." -ForegroundColor Red; exit 1 }

Write-Host "1) Untracking .env files, caches, venv, body.json ..."
git ls-files | Where-Object { $_ -match '(^|/)\.env$' } | ForEach-Object { git rm --cached -q $_; Write-Host "  untracked $_" }
git ls-files | Where-Object { $_ -match '__pycache__|\.pyc$|(^|/)venv/|(^|/)body\.json$' } | ForEach-Object { git rm --cached -q $_ }

Write-Host "2) Empty root server.py (only if size is 0) ..."
if ((Test-Path server.py) -and ((Get-Item server.py).Length -eq 0)) { git rm -q -f server.py; Write-Host "  removed server.py" }

Write-Host "3) Renormalize line endings ..."
git add --renormalize .

Write-Host "4) Status:"
git status --short
Write-Host "`nIf it looks right: git commit -m 'chore: remove secrets and junk from tracking, add gitignore/gitattributes'"
Write-Host "Then change the DB password (see instructions) because the old one is in Git history." -ForegroundColor Yellow
