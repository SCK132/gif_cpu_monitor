<#
Build script for Windows (PowerShell).
Usage:
  .\.venv\Scripts\Activate.ps1  # optional: activate venv
  .\build_exe.ps1
This script installs/updates PyInstaller and builds a single-window exe including `ゼンノビ.gif`.
#>

$python = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    $python = "python"
}

& $python -m pip install --upgrade pyinstaller

# Run PyInstaller using the spec file which handles UTF-8 characters better
& $python -m PyInstaller --noconfirm gif_cpu_monitor.spec

Write-Host "Build finished. See the 'dist' folder for gif_cpu_monitor.exe"
