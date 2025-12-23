# Quick Start - Testing Your First ROM Hack

**Goal**: Test that we can rebuild ROM with modified chart file

---

## 🚀 Quick Test (5 minutes)

### Step 1: Copy Test File
```powershell
cd F:\EBAHD
Copy-Item "rom_hacking\charts\SS01_n_test.seq_" "rom_extract\eba\files\data\seq\SS01_n.seq_" -Force
```

### Step 2: Rebuild ROM
```powershell
.\community\dsrom-windows-x86_64.exe build --config "rom_extract/eba/config.yaml" --rom "rom_hacking/patched_roms/Elite Beat Agents (Test).nds"
```

### Step 3: Test in Emulator
- Open `rom_hacking/patched_roms/Elite Beat Agents (Test).nds` in DeSmuME or No$GBA
- Try to play "Walkie Talkie Man" (Normal)
- **Success**: Game loads and plays (even if unchanged)

---

## 🎯 What This Tests

✅ **ROM rebuilding works**  
✅ **File structure preserved**  
✅ **Game can load modified files**

---

## 📝 Next Steps After Success

1. **Try minimal modification**: Change one byte in header
2. **Search for parser**: Look in decompiled code for SEQ loading
3. **Format research**: Continue analyzing data section

---

**Status**: Ready to test! 🚀

