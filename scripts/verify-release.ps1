$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$ReleaseRoot = Join-Path $RepoRoot "release"
$Expected = @{
    "mm_chinese_localization_text.nrm" = "6338E5D073583A7A39987CD3E7A5146244744751375D69D2AD79C13C5393B3CB"
    "mm_chinese_localization_texture.rtz" = "9AC7BFA35ECB905363151A3CAF2B74BCE9A66B237A48218B08C0E7A6679D9AFE"
}

foreach ($Name in $Expected.Keys) {
    $Path = Join-Path $ReleaseRoot $Name
    if (-not (Test-Path $Path)) {
        throw "Missing release file: $Path"
    }
    $Actual = (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash
    if ($Actual -ne $Expected[$Name]) {
        throw "SHA-256 mismatch for $Name`nExpected: $($Expected[$Name])`nActual:   $Actual"
    }
    Write-Host "OK  $Name  $Actual"
}
