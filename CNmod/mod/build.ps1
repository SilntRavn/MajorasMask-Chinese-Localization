param(
    [switch]$RegenerateData,
    [string]$RetailRom = "$env:LOCALAPPDATA\Zelda64Recompiled\mm.n64.us.1.0.z64",
    [string]$DecompRoot = "",
    [string]$Clang = "",
    [string]$Ld = "",
    [string]$RecompModTool = ""
)

$ErrorActionPreference = "Stop"
$ProjectRoot = $PSScriptRoot
$WorkspaceRoot = (Resolve-Path (Join-Path $ProjectRoot "..\..")).Path
if (-not $DecompRoot) {
    $DecompRoot = Join-Path $WorkspaceRoot ".reference-mm-decomp"
}
$BuildDir = Join-Path $ProjectRoot "build"
$GeneratedData = Join-Path $ProjectRoot "src\generated\chinese_data.inc"

if (-not $RegenerateData -and -not (Test-Path $GeneratedData)) {
    $PrebuiltData = Join-Path $WorkspaceRoot "CNmod\prebuilt\chinese_data.inc.zip"
    if (-not (Test-Path $PrebuiltData)) {
        throw "Generated Chinese data is missing: $GeneratedData"
    }
    Expand-Archive -LiteralPath $PrebuiltData `
        -DestinationPath (Split-Path $GeneratedData -Parent) -Force
}

if ($RegenerateData) {
    $Generator = Join-Path $WorkspaceRoot "CNmod\tools\generate_mod_data.py"
    $Reviewed = Join-Path $WorkspaceRoot "CNmod\mm_text_cn.reviewed.txt"
    $DecompressedRom = Join-Path $DecompRoot "baseroms\n64-us\baserom-decompressed.z64"
    $FontDir = Join-Path $WorkspaceRoot "CNmod\fonts"
    $Font = (Get-ChildItem $FontDir -Filter "*.ttf" |
        Where-Object { $_.Length -eq 2846152 } | Select-Object -First 1).FullName
    $FallbackFont = Join-Path $WorkspaceRoot "CNmod\tools\NotoSansCJKsc-Regular.otf"
    $TitleFont = (Get-ChildItem $FontDir -Filter "*.ttf" |
        Where-Object { $_.Length -eq 1609592 } | Select-Object -First 1).FullName
    $FontHaoYing = Join-Path $WorkspaceRoot "CNmod\fonts\MFHaoYing_Noncommercial-Regular.otf"
    $Supplemental = Join-Path $WorkspaceRoot "CNmod\mm_text_cn.supplemental.txt"
    $Output = $GeneratedData
    $Report = Join-Path $WorkspaceRoot "CNmod\reports\mod_data_report.json"
    & python $Generator --translation $Reviewed --supplemental $Supplemental --retail-rom $RetailRom --decompressed-rom $DecompressedRom `
        --font $Font --fallback-font $FallbackFont --title-font $TitleFont --action-font $FontHaoYing `
        --italic-primary --italic-title `
        --output $Output --report $Report
    if ($LASTEXITCODE -ne 0) { throw "Translation data generation failed." }
    $ButtonGenerator = Join-Path $WorkspaceRoot "CNmod\tools\generate_button_icons.py"
    $ButtonSource = Join-Path $WorkspaceRoot "CNmod\fonts\MM Reloaded (2Ship) (HD)\nes_font_static"
    $ButtonOutput = Join-Path $ProjectRoot "src\generated\button_icon_textures.inc"
    & python $ButtonGenerator --source $ButtonSource --output $ButtonOutput
    if ($LASTEXITCODE -ne 0) { throw "Button icon generation failed." }
    $HudDigitGenerator = Join-Path $WorkspaceRoot "CNmod\tools\generate_hud_digit_patch.py"
    $HudDigitOutput = Join-Path $ProjectRoot "src\generated\hud_counter_digits.inc"
    $HudDigitRaw = Join-Path $WorkspaceRoot "CNmod\texture-work\hud-counter-native"
    & python $HudDigitGenerator --font $Font --raw-dir $HudDigitRaw --c-include $HudDigitOutput
    if ($LASTEXITCODE -ne 0) { throw "HUD digit generation failed." }
    $ClockDayGenerator = Join-Path $WorkspaceRoot "CNmod\tools\generate_clock_day_patch.py"
    $ClockDayOutput = Join-Path $ProjectRoot "src\generated\clock_day_textures.inc"
    $ClockDayNative = Join-Path $WorkspaceRoot "CNmod\texture-work\clock-day-native"
    $ClockDayHd = Join-Path $WorkspaceRoot "CNmod\texture-pack-current\CN\Three Day Clock"
    $ClockDayReport = Join-Path $WorkspaceRoot "CNmod\reports\clock_day_textures.json"
    & python $ClockDayGenerator --font $TitleFont --native-dir $ClockDayNative `
        --hd-dir $ClockDayHd --c-include $ClockDayOutput --report $ClockDayReport
    if ($LASTEXITCODE -ne 0) { throw "Clock-day texture generation failed." }
    $TitleScreenGenerator = Join-Path $WorkspaceRoot "CNmod\tools\generate_title_screen_textures.py"
    $TitleScreenOutput = Join-Path $ProjectRoot "src\generated\title_screen_textures.inc"
    $TitleScreenPreview = Join-Path $WorkspaceRoot "CNmod\texture-work\title-screen-cn"
    & python $TitleScreenGenerator --title-font $TitleFont --text-font $Font `
        --output $TitleScreenOutput --preview-dir $TitleScreenPreview `
        --hd-dir $TitleScreenPreview --native-dir $TitleScreenPreview
    if ($LASTEXITCODE -ne 0) { throw "Title-screen texture generation failed." }
}

if (-not $Clang) {
    $Candidates = @(
        (Join-Path $WorkspaceRoot "CNmod\toolchain\LLVM\bin\clang.exe"),
        "C:\Program Files\LLVM\bin\clang.exe"
    )
    $Clang = $Candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
}
if (-not $Ld) {
    $Candidates = @(
        (Join-Path $WorkspaceRoot "CNmod\toolchain\LLVM\bin\ld.lld.exe"),
        "C:\Program Files\LLVM\bin\ld.lld.exe"
    )
    $Ld = $Candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
}
if (-not $RecompModTool) {
    $RecompModTool = Join-Path $WorkspaceRoot "CNmod\tools\RecompModTool.exe"
}

foreach ($Tool in @($Clang, $Ld, $RecompModTool)) {
    if (-not $Tool -or -not (Test-Path $Tool)) {
        throw "Required build tool not found: $Tool"
    }
}
if (-not (Test-Path (Join-Path $DecompRoot "include\global.h"))) {
    throw "Majora's Mask decomp headers not found at $DecompRoot"
}

New-Item -ItemType Directory -Force $BuildDir | Out-Null
$Object = Join-Path $BuildDir "chinese_text.o"
$Elf = Join-Path $BuildDir "mod.elf"
$Map = Join-Path $BuildDir "mod.map"
$Source = Join-Path $ProjectRoot "src\chinese_text.c"

$CompileArgs = @(
    "-target", "mips", "-mips2", "-mabi=32", "-O2", "-G0", "-mno-abicalls", "-mno-odd-spreg",
    "-mno-check-zero-division", "-fomit-frame-pointer", "-ffast-math", "-fno-unsafe-math-optimizations",
    "-fno-builtin-memset", "-Wall", "-Wextra", "-Wno-incompatible-library-redeclaration",
    "-Wno-unused-parameter", "-Wno-unknown-pragmas", "-Wno-unused-variable", "-Wno-missing-braces",
    "-Wno-unsupported-floating-point-opt", "-Werror=section", "-D_LANGUAGE_C", "-DMM_VERSION=4", "-DMIPS", "-DF3DEX_GBI_2",
    "-DF3DEX_GBI_PL", "-DGBI_DOWHILE", "-nostdinc", "-ffunction-sections",
    "-I", (Join-Path $ProjectRoot "include"),
    "-I", (Join-Path $ProjectRoot "include\dummy_headers"),
    "-I", (Join-Path $DecompRoot "include"),
    "-I", (Join-Path $DecompRoot "src"),
    "-idirafter", (Join-Path $DecompRoot "include\libc"),
    "-c", $Source, "-o", $Object
)
& $Clang $CompileArgs
if ($LASTEXITCODE -ne 0) { throw "MIPS compilation failed." }

$LinkArgs = @(
    $Object, "-nostdlib", "-T", (Join-Path $ProjectRoot "mod.ld"), "-Map", $Map,
    "--unresolved-symbols=ignore-all", "--emit-relocs", "-e", "0", "--no-nmagic", "-gc-sections", "-o", $Elf
)
& $Ld $LinkArgs
if ($LASTEXITCODE -ne 0) { throw "MIPS link failed." }

Push-Location $ProjectRoot
try {
    & $RecompModTool "mod.toml" "build"
    if ($LASTEXITCODE -ne 0) { throw "RecompModTool packaging failed." }
} finally {
    Pop-Location
}

Get-Item $Elf, (Join-Path $BuildDir "mm_simplified_chinese.nrm") |
    Select-Object FullName, Length, LastWriteTime
