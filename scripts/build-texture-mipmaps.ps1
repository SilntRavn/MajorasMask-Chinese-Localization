param(
    [string]$SourceRoot,
    [string]$Texconv
)

$ErrorActionPreference = "Stop"

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
if ([string]::IsNullOrWhiteSpace($SourceRoot)) {
    $SourceRoot = Join-Path $RepoRoot "CNmod\texture-pack-current"
}
if ([string]::IsNullOrWhiteSpace($Texconv)) {
    $Texconv = Join-Path $RepoRoot "CNmod\tools\texconv.exe"
}
if (-not (Test-Path -LiteralPath $Texconv -PathType Leaf)) {
    throw "Missing texconv: $Texconv"
}

$Pngs = @(Get-ChildItem -LiteralPath $SourceRoot -Recurse -File -Filter "*.png")
foreach ($Group in ($Pngs | Group-Object DirectoryName)) {
    # MM Reloaded supplies these overlapping pause-page slices with seven mips.
    # Keep the replacement chain identical so RT64 selects the same LODs.
    $MipCount = if ($Group.Name -like "*\CN\Recomp Pause Titles") { "7" } else { "0" }
    $Options = @(
        "-nologo", "-y", "-m", $MipCount, "-f", "BC7_UNORM", "-if", "FANT",
        "-sepalpha", "-o", $Group.Name, "--"
    )
    $Output = & $Texconv @Options @($Group.Group.FullName) 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "texconv failed for $($Group.Name):`n$($Output -join "`n")"
    }
    Write-Host "Generated $($Group.Group.Count) DDS file(s): $($Group.Name)"
}

$DdsCount = @(Get-ChildItem -LiteralPath $SourceRoot -Recurse -File -Filter "*.dds").Count
if ($DdsCount -ne $Pngs.Count) {
    throw "DDS count mismatch: PNG=$($Pngs.Count), DDS=$DdsCount"
}
Write-Host "Generated $DdsCount BC7 DDS textures. Recomp Pause Titles use 7 mips; all other textures use full chains."
