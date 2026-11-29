# ===========================================================================
# run_all.ps1 — Reproduce every experiment for Assignment 4
# Student: UDDIN MEJBAH (20243120031)
# Usage:   powershell -ExecutionPolicy Bypass -File Code/run_all.ps1
# ===========================================================================

$ErrorActionPreference = "Continue"
$root  = Split-Path -Parent $PSScriptRoot
$code  = Join-Path $root "Code"
$logs  = Join-Path $root "Outputs\logs"
New-Item -ItemType Directory -Force -Path $logs | Out-Null

$env:PYTHONIOENCODING = "utf-8"
$python = "python"

Write-Host "=== [0/7] Installing dependencies (idempotent) ==="
& $python -m pip install -r (Join-Path $code "requirements.txt") *>&1 |
    Tee-Object -FilePath (Join-Path $logs "00_pip_install_log.txt")

function Invoke-Step {
    param([string]$Name, [string]$Script)
    Write-Host "=== $Name ==="
    & $python (Join-Path $code $Script) *>&1 |
        Tee-Object -FilePath (Join-Path $logs "$Name.log")
}

Invoke-Step "01_urllib_log"        "01_urllib_yunnan_weather.py"
Invoke-Step "02_image_download_log" "02_requests_download_python_logo.py"
Invoke-Step "03_douban_log"        "03_bs4_douban_top250.py"
Invoke-Step "03b_python_events_log" "03b_bs4_python_events.py"

Write-Host "=== 04_scrapy_crawl_log (Scrapy spider) ==="
Push-Location (Join-Path $code "WeatherSpider")
try {
    & $python -m scrapy crawl everyCity *>&1 |
        Tee-Object -FilePath (Join-Path $logs "04_scrapy_crawl_log.txt")
}
finally {
    Pop-Location
}

Write-Host "=== 05_generate_figures ==="
& $python (Join-Path $code "generate_figures.py") *>&1 |
    Tee-Object -FilePath (Join-Path $logs "05_generate_figures_log.txt")

Write-Host "=== 06_build_docx ==="
& $python (Join-Path $code "build_report_docx.py") *>&1 |
    Tee-Object -FilePath (Join-Path $logs "06_build_docx_log.txt")

Write-Host "`nAll steps finished. Outputs are under: $root\Outputs"
