# MelonDS Testing Instructions

**ROM File**: `../../patched_roms/Elite Beat Agents (Test).nds`

---

## Quick Test Steps

### 1. Setup MelonDS
1. Extract MelonDS to this directory
2. Place BIOS files (if required) in `bios/` folder
3. Launch MelonDS

### 2. Load Test ROM
1. File → Open ROM
2. Navigate to: `F:\EBAHD\rom_hacking\patched_roms\Elite Beat Agents (Test).nds`
3. Click Open

### 3. Test Walkie Talkie Man
1. Navigate through menus to song selection
2. Select "Walkie Talkie Man"
3. Select "Normal" difficulty
4. Try to start the song

### 4. Expected Results

**If Successful** ✅:
- Game loads normally
- Song plays correctly
- Notes appear at correct times
- **Conclusion**: ROM rebuilding works! File structure preserved.

**If Failed** ❌:
- Note the error/behavior
- Check if game loads at all
- Check if song selection works
- Document what happens

---

## What to Look For

### Success Indicators
- ✅ Game boots normally
- ✅ Menus work
- ✅ Song selection works
- ✅ Song loads and plays
- ✅ Notes appear correctly
- ✅ Timing is correct

### Failure Indicators
- ❌ Game won't boot
- ❌ Black screen
- ❌ Error messages
- ❌ Song won't load
- ❌ Notes don't appear
- ❌ Timing is off

---

## Next Steps After Testing

### If Successful:
1. ✅ Document success
2. ✅ Try header modification test
3. ✅ Continue with note modifications

### If Failed:
1. ❌ Document failure details
2. ❌ Check file sizes
3. ❌ Verify ROM integrity
4. ❌ Try rebuilding again
5. ❌ Research the issue

---

## Troubleshooting

### ROM Won't Load
- Check file size (should be ~128 MB)
- Verify file isn't corrupted
- Try original ROM (should work)

### Song Won't Play
- Check if other songs work
- Verify SEQ file was copied correctly
- Check file permissions

### Notes Don't Appear
- File might be corrupted
- Format might be wrong
- Need to investigate further

---

**Status**: Ready for testing! 🚀

