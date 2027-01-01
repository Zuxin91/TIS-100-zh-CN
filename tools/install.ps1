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
    if (-not (Test-Path -LiteralPath (Join-Path $GameDirectory 'tis100.exe'))) {
        throw "tis100.exe was not found in $GameDirectory. Please pass the TIS-100 installation folder."
    }

    $payloadRoot = Join-Path $ProjectRoot '直接复制到游戏目录'
    $manifestPath = Join-Path $ProjectRoot 'manifest.json'
    if (-not (Test-Path -LiteralPath $manifestPath) -or -not (Test-Path -LiteralPath $payloadRoot)) {
        throw '直接复制到游戏目录/ or manifest.json is missing. Extract the complete release ZIP.'
    }
    $manifest = Get-Content -LiteralPath $manifestPath -Encoding UTF8 -Raw | ConvertFrom-Json
    $backupRoot = Join-Path $GameDirectory '.tis100-zh\backup'

    Write-Host ''
    Write-Host "TIS-100 Chinese localization $($manifest.version)" -ForegroundColor Cyan
    Write-Host "Game directory: $GameDirectory"
    Write-Host ''

    foreach ($entry in $manifest.files) {
        $relative = [string]$entry.path
        if ([System.IO.Path]::IsPathRooted($relative) -or $relative -match '(^|[\\/])\.\.([\\/]|$)') {
            throw "Unsafe path in manifest: $relative"
        }
        $source = Join-Path $payloadRoot $relative
        if (-not (Test-Path -LiteralPath $source)) { throw "Patch file missing: $relative" }
        $actualHash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($actualHash -ne ([string]$entry.sha256).ToLowerInvariant()) {
            throw "Patch checksum mismatch: $relative"
        }

        $destination = Join-Path $GameDirectory $relative
        $destinationDir = Split-Path -Parent $destination
        if (-not (Test-Path -LiteralPath $destinationDir)) { New-Item -ItemType Directory -Path $destinationDir -Force | Out-Null }

        $backup = Join-Path $backupRoot $relative
        if (-not (Test-Path -LiteralPath $backup)) {
            if (-not (Test-Path -LiteralPath $destination)) {
                throw "A required original game file is missing: $relative. Repair the game in Steam first."
            }
            $backupDir = Split-Path -Parent $backup
            if (-not (Test-Path -LiteralPath $backupDir)) { New-Item -ItemType Directory -Path $backupDir -Force | Out-Null }
            Copy-Item -LiteralPath $destination -Destination $backup -Force
            Write-Host "  backed up  $relative"
        } else {
            Write-Host "  backup kept $relative"
        }

        if (Test-Path -LiteralPath $destination) {
            $item = Get-Item -LiteralPath $destination -Force
            if ($item.IsReadOnly) { $item.IsReadOnly = $false }
        }
        Copy-Item -LiteralPath $source -Destination $destination -Force
        Write-Host "  installed  $relative"
    }

    $stateDir = Join-Path $GameDirectory '.tis100-zh'
    if (-not (Test-Path -LiteralPath $stateDir)) { New-Item -ItemType Directory -Path $stateDir -Force | Out-Null }
    $state = [ordered]@{
        name = 'TIS-100 Simplified Chinese Localization'
        version = $manifest.version
        installed_at = (Get-Date).ToString('o')
        game_directory = $GameDirectory
    }
    $state | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $stateDir 'install.json') -Encoding UTF8

    Write-Host ''
    Write-Host 'Installation complete.' -ForegroundColor Green
    Write-Host 'To restore the original files, run:'
    Write-Host "  powershell -ExecutionPolicy Bypass -File `"$(Join-Path $ProjectRoot 'tools\uninstall.ps1')`" -GameDirectory `"$GameDirectory`""
    Write-Host 'Original files are kept in .tis100-zh\backup inside the game folder.'
    exit 0
}
catch {
    Write-Host ''
    Write-Host ('Installation failed: ' + $_.Exception.Message) -ForegroundColor Red
    Write-Host 'No original backup is overwritten by this installer. If the game folder is protected, run PowerShell as administrator.'
    exit 1
}
