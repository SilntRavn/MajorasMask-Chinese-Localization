$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$ReleaseRoot = Join-Path $RepoRoot "release"
$Expected = @{
    "mm_simplified_chinese.nrm" = "BD1A4E33D219713590553F3E585D8ACEB49133BCE3A8EA8C6D9D890BC742080A"
    "mm_simplified_chinese_textures.rtz" = "0042D2F430E373D68755822B7F5DD409A064A792691A18332905E84F6504500A"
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
