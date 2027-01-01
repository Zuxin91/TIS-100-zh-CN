[CmdletBinding()]
param(
    [string]$GameDirectory
)

$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent $PSScriptRoot

function Get-DefaultGameDirectory {
    param([string]$Root)
    $localExe = Join-Path $Root 'tis100.exe'
    if (Test-Path -LiteralPath $localExe) { return $Root }
    $candidates = @(
        'C:\Program Files (x86)\Steam\steamapps\common\TIS-100',
        'C:\Program Files\Steam\steamapps\common\TIS-100'
    )
    foreach ($candidate in $candidates) {
        if (Test-Path -LiteralPath (Join-Path $candidate 'tis100.exe')) { return $candidate }
    }
    return $null
}

try {
    if (-not $GameDirectory) { $GameDirectory = Get-DefaultGameDirectory -Root $ProjectRoot }
    if (-not $GameDirectory) {
        throw 'Cannot find TIS-100. Pass -GameDirectory "C:\path\to\TIS-100".'
    }
    if (-not (Test-Path -LiteralPath $GameDirectory)) {
        throw "Game directory does not exist: $GameDirectory"
    }
    $GameDirectory = (Resolve-Path -LiteralPath $GameDirectory).Path
    $manifestPath = Join-Path $ProjectRoot 'manifest.json'
    if (-not (Test-Path -LiteralPath $manifestPath)) {
        throw 'manifest.json is missing. Run this script from the release ZIP or the project folder.'
    }
    $manifest = Get-Content -LiteralPath $manifestPath -Encoding UTF8 -Raw | ConvertFrom-Json
    $backupRoot = Join-Path $GameDirectory '.tis100-zh\backup'
    if (-not (Test-Path -LiteralPath $backupRoot)) {
        throw 'No localization backup was found. Use Steam "Verify integrity of game files" to restore the English files.'
    }

    Write-Host ''
    Write-Host 'Restoring original TIS-100 files...'
    foreach ($entry in $manifest.files) {
        $relative = [string]$entry.path
        $backup = Join-Path $backupRoot $relative
        $destination = Join-Path $GameDirectory $relative
        if (-not (Test-Path -LiteralPath $backup)) {
            Write-Warning "Original backup missing, skipped: $relative"
            continue
        }
        if (Test-Path -LiteralPath $destination) {
            $item = Get-Item -LiteralPath $destination -Force
            if ($item.IsReadOnly) { $item.IsReadOnly = $false }
        }
        Copy-Item -LiteralPath $backup -Destination $destination -Force
        Write-Host "  restored   $relative"
    }
    Write-Host ''
    Write-Host 'Restore complete. The backup folder .tis100-zh was kept for safety.' -ForegroundColor Green
    exit 0
}
catch {
    Write-Host ''
    Write-Host ('Restore failed: ' + $_.Exception.Message) -ForegroundColor Red
    Write-Host 'You can also use Steam: Library -> TIS-100 -> Properties -> Installed Files -> Verify integrity of game files.'
    exit 1
}
