[CmdletBinding()]
param(
    [string]$ChromePath
)

$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$html = Join-Path $ProjectRoot 'manual\zh-CN.html'
$outDir = Join-Path $ProjectRoot '.work'
$out = Join-Path $outDir 'manual-final-raw.pdf'
$profile = Join-Path $outDir 'chrome-manual-profile'

if (-not (Test-Path -LiteralPath $html)) { throw "Manual HTML was not found: $html" }
if (-not $ChromePath) {
    $candidates = @(
        'C:\Program Files\Google\Chrome\Application\chrome.exe',
        'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
        'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
        'C:\Program Files\Microsoft\Edge\Application\msedge.exe'
    )
    foreach ($candidate in $candidates) {
        if (Test-Path -LiteralPath $candidate) { $ChromePath = $candidate; break }
    }
}
if (-not $ChromePath -or -not (Test-Path -LiteralPath $ChromePath)) {
    throw 'Could not find Chrome or Edge. Pass -ChromePath "C:\path\to\chrome.exe".'
}
New-Item -ItemType Directory -Path $outDir -Force | Out-Null
$uri = ([System.Uri]$html).AbsoluteUri
$args = @(
    '--headless=new',
    '--disable-gpu',
    '--no-sandbox',
    '--disable-crashpad',
    '--disable-breakpad',
    '--disable-crash-reporter',
    '--no-pdf-header-footer',
    '--run-all-compositor-stages-before-draw',
    '--virtual-time-budget=15000',
    "--user-data-dir=$profile",
    "--print-to-pdf=$out",
    $uri
)
& $ChromePath @args
if (-not (Test-Path -LiteralPath $out)) {
    throw 'Browser did not write the PDF. Make sure no other headless browser is using the profile directory.'
}
Write-Host "Rendered: $out"
Write-Host 'Next, run: python tools/finalize_manual.py .work/manual-final-raw.pdf manual/TIS-100-zh-CN.pdf'
