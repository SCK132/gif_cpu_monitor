<#
Build script for Windows (PowerShell).
Usage:
  .\.venv\Scripts\Activate.ps1  # optional: activate venv
  .\build_exe.ps1
Requires PyInstaller and the packages in requirements.txt.
Builds the exe and copies the optional GIFs into dist.
#>

$python = $env:GIF_BUILD_PYTHON
if (-not $python) { $python = ".\.venv\Scripts\python.exe" }
if (-not (Test-Path $python)) {
    $python = "python"
}

$variants = @(
    @{ Name = "cpu_monitor_animation"; Gif = "animation.gif" },
    @{ Name = "cpu_monitor_ultrafast_utada"; Gif = "ultrafast_utada.gif" },
    @{ Name = "cpu_monitor_happycat"; Gif = "happycat.gif" },
    @{ Name = "cpu_monitor_utada"; Gif = "utada.gif" }
)
foreach ($variant in $variants) {
    $assetDir = Join-Path "build" $variant.Name
    New-Item -ItemType Directory -Force -Path $assetDir | Out-Null
    Copy-Item -LiteralPath $variant.Gif -Destination (Join-Path $assetDir "animation.gif") -Force
    $env:GIF_BUILD_SOURCE = Join-Path $assetDir "animation.gif"
    $env:GIF_BUILD_NAME = $variant.Name
    & $python -m PyInstaller --noconfirm gif_cpu_monitor.spec
    if ($LASTEXITCODE -ne 0) { throw "PyInstaller build failed for $($variant.Name)." }
}
Remove-Item Env:GIF_BUILD_SOURCE, Env:GIF_BUILD_NAME
Write-Host "Build finished. See dist for the executables."
