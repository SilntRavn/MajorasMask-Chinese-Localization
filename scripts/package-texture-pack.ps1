param(
    [string]$OutputPath,
    [string]$Texconv = ""
)

$ErrorActionPreference = "Stop"

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$SourceRoot = Join-Path $RepoRoot "CNmod\texture-pack-current"
$ReleaseRoot = Join-Path $RepoRoot "release"
$WorkspaceRoot = (Resolve-Path (Join-Path $RepoRoot "..")).Path
$TexturePacker = Join-Path $WorkspaceRoot "Z64RE_CN_Launcher\build-mouse-camera\texture_packer.exe"
if ([string]::IsNullOrWhiteSpace($Texconv)) {
    $Texconv = Join-Path $WorkspaceRoot "Z64RE_CN_Mod\CNmod\tools\texconv.exe"
}
if ([string]::IsNullOrWhiteSpace($OutputPath)) {
    $OutputPath = Join-Path $ReleaseRoot "mm_simplified_chinese_textures.rtz"
} else {
    $OutputPath = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputPath)
}
$TempRoot = Join-Path ([System.IO.Path]::GetTempPath()) ("z64re-cn-rtz-" + [guid]::NewGuid().ToString("N"))
$ZipPath = Join-Path $TempRoot "mm_simplified_chinese_textures.zip"

if (-not (Test-Path -LiteralPath (Join-Path $SourceRoot "rt64.json") -PathType Leaf)) {
    throw "Missing rt64.json in texture source: $SourceRoot"
}

& (Join-Path $PSScriptRoot "build-texture-mipmaps.ps1") -SourceRoot $SourceRoot -Texconv $Texconv
if (-not (Test-Path -LiteralPath $TexturePacker -PathType Leaf)) {
    throw "Missing RT64 texture_packer: $TexturePacker"
}
& $TexturePacker $SourceRoot --create-low-mip-cache
if ($LASTEXITCODE -ne 0) {
    throw "RT64 low mip cache generation failed."
}

$Manifest = Get-Content -LiteralPath (Join-Path $SourceRoot "rt64.json") -Encoding UTF8 -Raw | ConvertFrom-Json
$Textures = @($Manifest.textures)
$Missing = @($Textures | Where-Object {
    -not (Test-Path -LiteralPath (Join-Path $SourceRoot ($_.path + ".png")) -PathType Leaf)
})
$MissingDds = @($Textures | Where-Object {
    -not (Test-Path -LiteralPath (Join-Path $SourceRoot ($_.path + ".dds")) -PathType Leaf)
})
$DuplicateHashes = @($Textures | Group-Object { $_.hashes.rt64 } | Where-Object Count -gt 1)
if ($Missing.Count -gt 0) {
    throw "Missing $($Missing.Count) texture PNG(s): $($Missing[0].path).png"
}
if ($MissingDds.Count -gt 0) {
    throw "Missing $($MissingDds.Count) texture DDS file(s): $($MissingDds[0].path).dds"
}
if ($DuplicateHashes.Count -gt 0) {
    throw "Duplicate RT64 hash: $($DuplicateHashes[0].Name)"
}

New-Item -ItemType Directory -Path (Split-Path -Parent $OutputPath) -Force | Out-Null
New-Item -ItemType Directory -Path $TempRoot -Force | Out-Null
try {
    Compress-Archive -Path (Join-Path $SourceRoot "*") -DestinationPath $ZipPath -CompressionLevel Optimal
    Move-Item -LiteralPath $ZipPath -Destination $OutputPath -Force

    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $Archive = [System.IO.Compression.ZipFile]::OpenRead($OutputPath)
    try {
        $Names = @($Archive.Entries | ForEach-Object FullName)
        if ($Names -notcontains "rt64.json") {
            throw "Packaged RTZ does not contain rt64.json at its root"
        }
    } finally {
        $Archive.Dispose()
    }
    $Hash = (Get-FileHash -LiteralPath $OutputPath -Algorithm SHA256).Hash
    Write-Host "Created $OutputPath"
    Write-Host "Mappings $($Textures.Count), missing references 0, duplicate RT64 hashes 0"
    Write-Host "SHA-256 $Hash"
} finally {
    if (Test-Path -LiteralPath $TempRoot) {
        Remove-Item -LiteralPath $TempRoot -Recurse -Force
    }
}
