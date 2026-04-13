# PowerShell script to add Windows Firewall rule for backend
# Run this as Administrator

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Mental Health Chatbot - Firewall Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if running as administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "[ERROR] This script must be run as Administrator!" -ForegroundColor Red
    Write-Host "Right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
    Write-Host ""
    pause
    exit 1
}

Write-Host "[INFO] Adding firewall rule for port 8000..." -ForegroundColor Yellow

try {
    # Check if rule already exists
    $existingRule = Get-NetFirewallRule -DisplayName "Python Backend Port 8000" -ErrorAction SilentlyContinue
    
    if ($existingRule) {
        Write-Host "[INFO] Firewall rule already exists. Enabling it..." -ForegroundColor Yellow
        Enable-NetFirewallRule -DisplayName "Python Backend Port 8000"
        Write-Host "[OK] Firewall rule enabled!" -ForegroundColor Green
    } else {
        # Create new firewall rule
        New-NetFirewallRule -DisplayName "Python Backend Port 8000" `
            -Direction Inbound `
            -LocalPort 8000 `
            -Protocol TCP `
            -Action Allow `
            -Profile Domain,Private,Public `
            -Description "Allows Mental Health Chatbot backend on port 8000"
        
        Write-Host "[OK] Firewall rule created successfully!" -ForegroundColor Green
    }
    
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "[OK] Firewall configured!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Cyan
    Write-Host "1. Make sure backend is running: python main.py" -ForegroundColor White
    Write-Host "2. Rebuild Flutter app: flutter run" -ForegroundColor White
    Write-Host ""
    
} catch {
    Write-Host "[ERROR] Failed to create firewall rule: $_" -ForegroundColor Red
    Write-Host ""
    Write-Host "You can manually add the rule:" -ForegroundColor Yellow
    Write-Host "1. Open Windows Defender Firewall" -ForegroundColor White
    Write-Host "2. Advanced Settings > Inbound Rules > New Rule" -ForegroundColor White
    Write-Host "3. Port > TCP > 8000 > Allow" -ForegroundColor White
    Write-Host ""
}

pause









