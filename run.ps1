# Master run script - starts ALL services and syncs tunnel URL automatically
param(
    [switch]$NoSync = $false
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Starting Internship Platform" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# Function to extract and update tunnel URL
function Sync-TunnelUrl {
    Write-Host "`n[*] Scanning for tunnel URL..." -ForegroundColor Yellow
    
    # Look for trycloudflare URL in recent command history or processes
    $tunnelPattern = "[a-zA-Z0-9\-]+\.trycloudflare\.com"
    
    # Try to extract from available terminals or recent output
    # For now, return empty and user must manually check
    return $null
}

# Get current tunnel URL (user should provide or we extract)
$tunnelUrl = $null

Write-Host "`n[+] Starting Flask Backend on port 5050..." -ForegroundColor Green
Start-Process python -ArgumentList "backend\app.py" -WorkingDirectory (Get-Location) -NoNewWindow

Write-Host "[+] Starting Vite Frontend on port 5174..." -ForegroundColor Green
Start-Process npm -ArgumentList "run", "dev" -WorkingDirectory (Get-Location + "\frontend") -NoNewWindow

Write-Host "[+] Starting Cloudflare Tunnel..." -ForegroundColor Green
$tunnelProcess = Start-Process `
    -FilePath "C:\Program Files (x86)\cloudflared\cloudflared.exe" `
    -ArgumentList "tunnel", "--url", "http://localhost:5174", "--protocol", "http2" `
    -NoNewWindow `
    -PassThru

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Waiting for tunnel to initialize..." -ForegroundColor Cyan
Write-Host "Check tunnel terminal for URL" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan

Write-Host "`nAll services started!" -ForegroundColor Green
Write-Host "Press Enter to keep running..."
Read-Host
