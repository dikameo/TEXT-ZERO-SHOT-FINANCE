# Jalankan layanan model (Python) dan web (PHP). Ctrl+C untuk berhenti.
$ErrorActionPreference = "Stop"
$python = "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe"   # butuh torch dan transformers
$php = "C:\laragon\bin\php\php-8.3.30-Win32-vs16-x64\php.exe"
foreach ($f in $python, $php) { if (-not (Test-Path $f)) { throw "Tidak ditemukan: $f" } }

$model = Start-Process $python -ArgumentList "`"$PSScriptRoot\ml\server.py`"" -PassThru -NoNewWindow
try {
    Write-Host "Buka http://localhost:8000 (model butuh sekitar 20 detik untuk siap)"
    & $php -S localhost:8000 -t "$PSScriptRoot\public"
} finally {
    Stop-Process -Id $model.Id -ErrorAction SilentlyContinue
}
