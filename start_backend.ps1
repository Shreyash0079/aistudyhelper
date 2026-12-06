# Run from project root: .\start_backend.ps1
Set-Location "$PSScriptRoot\backend"
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
