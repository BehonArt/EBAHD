# Test ROM Patching Script (PowerShell)
# Replaces SS01_n.seq_ in extracted ROM and rebuilds

Write-Host "=== EBA ROM Patching Test ===" -ForegroundColor Cyan
Write-Host ""

# Copy modified chart to extracted ROM
Write-Host "1. Copying modified chart..." -ForegroundColor Yellow
Copy-Item "rom_hacking\charts\SS01_n_test.seq_" "rom_extract\eba\files\data\seq\SS01_n.seq_" -Force

# Rebuild ROM
Write-Host "2. Rebuilding ROM..." -ForegroundColor Yellow
cd F:\EBAHD
.\community\dsrom-windows-x86_64.exe build --config "rom_extract/eba/config.yaml" --rom "rom_hacking/patched_roms/Elite Beat Agents (Test).nds"

Write-Host ""
Write-Host "3. ROM rebuilt! Test in emulator:" -ForegroundColor Green
Write-Host "   rom_hacking\patched_roms\Elite Beat Agents (Test).nds" -ForegroundColor White

