<#
Build script for Windows (PowerShell).
Usage:
  .\.venv\Scripts\Activate.ps1  # optional: activate venv
  .\build_exe.ps1
This script installs/updates PyInstaller and builds a single-window exe including `utada.gif`.
#>

$python = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    $python = "python"
}

& $python -m pip install --upgrade pyinstaller

& $python -m PyInstaller --noconfirm --onefile --windowed --add-data "utada.gif;." --name utada_cpu_monitor main.py

Write-Host "Build finished. See the 'dist' folder for utada_cpu_monitor.exe"
