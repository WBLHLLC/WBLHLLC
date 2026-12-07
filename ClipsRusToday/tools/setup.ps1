# One-time setup for ClipsRus Today (run in PowerShell from this folder)
winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements
winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
python -m pip install -r tools\requirements.txt
Write-Host "Setup done. Close and reopen PowerShell so ffmpeg is on PATH."
