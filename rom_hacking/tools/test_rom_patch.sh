#!/bin/bash
# Test ROM Patching Script
# Replaces SS01_n.seq_ in extracted ROM and rebuilds

echo "=== EBA ROM Patching Test ==="
echo ""

# Copy modified chart to extracted ROM
echo "1. Copying modified chart..."
cp "rom_hacking/charts/SS01_n_test.seq_" "rom_extract/eba/files/data/seq/SS01_n.seq_"

# Rebuild ROM
echo "2. Rebuilding ROM..."
cd F:\EBAHD
.\community\dsrom-windows-x86_64.exe build --rom-config "rom_extract/eba/config.yaml" --path "rom_hacking/patched_roms/Elite Beat Agents (Test).nds"

echo ""
echo "3. ROM rebuilt! Test in emulator:"
echo "   rom_hacking/patched_roms/Elite Beat Agents (Test).nds"

