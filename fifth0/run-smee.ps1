$envFile = Join-Path $PSScriptRoot '.env'
$line = Select-String -Path $envFile -Pattern '^\s*SMEE_URL\s*=' | Select-Object -First 1
if (-not $line) { throw "fifth0\.env 里没有 SMEE_URL" }
$url = ($line.Line -split '=', 2)[1].Trim().Trim('"')
if (-not $url) { throw "SMEE_URL 是空的" }
Write-Host "中继: $url  ->  http://127.0.0.1:3000/webhook" -ForegroundColor Cyan
smee -u $url -t http://127.0.0.1:3000/webhook