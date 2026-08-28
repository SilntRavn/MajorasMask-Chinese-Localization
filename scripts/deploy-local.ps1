$ErrorActionPreference = "Stop"

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$WorkspaceRoot = (Resolve-Path (Join-Path $RepoRoot "..")).Path
$ReleaseRoot = Join-Path $RepoRoot "release"
$InstallRoot = Join-Path $env:LOCALAPPDATA "Zelda64Recompiled\mods"
$Timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$BackupRoot = Join-Path $WorkspaceRoot ".local-backups\$Timestamp-pre-deploy"

$Files = @(
    "mm_chinese_localization_text.nrm",
    "mm_chinese_localization_texture.rtz"
)
$LegacyTextureNames = @(
    "mm_simplified_chinese.nrm",
    "mm_simplified_chinese_textures.rtz",
    "mm_multi_save.nrm",
    "zz_mm_simplified_chinese_textures.rtz",
    "MM月陨中文译本_纹理_1.0.0.rtz"
)

foreach ($Name in $Files) {
    $Source = Join-Path $ReleaseRoot $Name
    if (-not (Test-Path -LiteralPath $Source -PathType Leaf)) {
        throw "Missing release file: $Source"
    }
}

New-Item -ItemType Directory -Path $InstallRoot -Force | Out-Null
$InstalledCandidates = @($Files + $LegacyTextureNames) | Select-Object -Unique
$Existing = @(foreach ($Name in $InstalledCandidates) {
    $Path = Join-Path $InstallRoot $Name
    if (Test-Path -LiteralPath $Path -PathType Leaf) {
        Get-Item -LiteralPath $Path
    }
})

if ($Existing.Count -gt 0) {
    New-Item -ItemType Directory -Path $BackupRoot -Force | Out-Null
    foreach ($Item in $Existing) {
        Copy-Item -LiteralPath $Item.FullName -Destination (Join-Path $BackupRoot $Item.Name) -Force
    }
}

foreach ($Name in $LegacyTextureNames) {
    $LegacyPath = Join-Path $InstallRoot $Name
    if (Test-Path -LiteralPath $LegacyPath -PathType Leaf) {
        Remove-Item -LiteralPath $LegacyPath -Force
    }
}

foreach ($Name in $Files) {
    Copy-Item -LiteralPath (Join-Path $ReleaseRoot $Name) -Destination (Join-Path $InstallRoot $Name) -Force
}

foreach ($Name in $Files) {
    $SourceHash = (Get-FileHash -LiteralPath (Join-Path $ReleaseRoot $Name) -Algorithm SHA256).Hash
    $InstalledHash = (Get-FileHash -LiteralPath (Join-Path $InstallRoot $Name) -Algorithm SHA256).Hash
    if ($SourceHash -ne $InstalledHash) {
        throw "Installed hash mismatch for $Name"
    }
    Write-Host "OK  $Name  $InstalledHash"
}

$LegacyRemaining = @(foreach ($Name in $LegacyTextureNames) {
    $Path = Join-Path $InstallRoot $Name
    if (Test-Path -LiteralPath $Path) { $Path }
})
if ($LegacyRemaining.Count -gt 0) {
    throw "Legacy texture packages remain installed: $($LegacyRemaining -join ', ')"
}

if ($Existing.Count -gt 0) {
    Write-Host "Backup: $BackupRoot"
} else {
    Write-Host "Backup: not needed (no existing Chinese release files)"
}
Write-Host "Installed from: $ReleaseRoot"
Write-Host "Installed to:   $InstallRoot"
