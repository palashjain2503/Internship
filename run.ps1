$root = $PSScriptRoot
$backend = Join-Path $root "backend"
$frontend = Join-Path $root "frontend"
$python = Join-Path $root ".venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    $python = "python"
}

Start-Process -FilePath $python -ArgumentList "app.py" -WorkingDirectory $backend
Start-Process -FilePath "npm" -ArgumentList "run", "dev" -WorkingDirectory $frontend

Write-Host "Backend: http://127.0.0.1:5050"
Write-Host "Frontend: http://localhost:5174/LiveCase.ai.html"
