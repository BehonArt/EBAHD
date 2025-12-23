# EBA ROM Hacking Plan

**Date**: 2025-01-20  
**Goal**: Enable custom songs and charts in the original Elite Beat Agents ROM

---

## 🎯 Overview

ROM hacking for Nintendo DS games is a well-established field with active communities around games like:
- **Pokémon** (DS/3DS) - Extensive modding scene
- **Castlevania** (DS) - Custom level editors
- **Mario Kart DS** - Track modding
- **Rhythm Heaven** - Custom rhythm games

**EBA ROM hacking would be a perfect fit** - it's a rhythm game with clear data structures (charts, audio, visuals) that could be replaced.

---

## ✅ Why This Is Feasible

### 1. **Well-Established DS ROM Hacking Tools**
- **Tinke** - DS ROM extractor/rebuilder
- **CrystalTile2** - Advanced DS ROM editor
- **NDSTool** - Command-line ROM manipulation
- **Your existing tools**: `dsrom`, `dsd`, `QuickBMS`

### 2. **Clear Data Separation**
DS games typically store:
- **Code** (ARM9/ARM7 binaries)
- **Data** (assets, charts, audio)
- **File system** (NitroFS)

Charts and audio are likely in the data section, making them replaceable without touching code.

### 3. **Your Existing Knowledge**
- You already have extracted assets from Ouendan 2
- You understand the chart format (JSON-based in your remaster)
- You have audio analysis tools
- You have decompilation tools ready

---

## 🔍 What Needs to Be Reverse Engineered

### Phase 1: Chart Format Discovery ⭐ HIGH PRIORITY

**Goal**: Understand how EBA stores chart data in the ROM

**Approach**:
1. **Extract ROM file system** using `dsrom` or Tinke
2. **Search for known patterns**:
   - BPM values (you know songs have specific BPMs)
   - Note positions (you have chart data from your remaster)
   - Timing data (milliseconds or frames)
3. **Compare multiple songs**:
   - Extract chart data from 2-3 known songs
   - Identify common structures
   - Map fields to your JSON chart format

**Tools Needed**:
- `dsrom-windows-x86_64.exe` (you have this!)
- Hex editor (HxD, 010 Editor)
- Your chart analysis tools

**Expected Format**:
- Binary format (likely packed)
- May include:
  - Note positions (x, y coordinates)
  - Timing (milliseconds or frame-based)
  - Note types (circle, slider, spinner)
  - Difficulty metadata
  - BPM and timing changes

### Phase 2: Audio Format Discovery

**Goal**: Understand audio format and replacement method

**Known DS Audio Formats**:
- **SDAT** (Nitro Sound Archive) - Most common
- **STRM** (Streaming audio)
- **SWAV** (Wave audio)
- **SSEQ** (Sequences)

**Approach**:
1. **Extract audio files** from ROM
2. **Identify format** (likely SDAT)
3. **Test replacement**:
   - Replace one song's audio with same-length audio
   - Test if game loads it
   - Adjust format/compression if needed

**Tools**:
- **VGMTrans** - SDAT extractor/converter
- **NDS Sound Archive Tool** - SDAT manipulation
- **Your audio tools** - For format conversion

### Phase 3: Asset Replacement

**Goal**: Replace backgrounds, storyboards, UI elements

**You Already Have**:
- Extracted Ouendan 2 assets (NCGR, NCLR, NSCR, etc.)
- Conversion tools (`yyt2_*.exe`)
- Understanding of DS asset formats

**Approach**:
1. **Map asset locations** in ROM
2. **Replace individual assets** (test with one song)
3. **Verify game loads** modified assets

---

## 🛠️ Implementation Strategy

### Step 1: ROM Analysis & Extraction

```bash
# Extract ROM file system
dsrom-windows-x86_64.exe extract "Elite Beat Agents.nds" output/

# Or use Tinke GUI for visual exploration
```

**What to Look For**:
- File structure (folders like `data/`, `sound/`, `graphics/`)
- Chart data files (may be named like `song01.dat`, `chart_01.bin`, etc.)
- Audio files (`.sdat`, `.strm`, `.swav`)
- Asset archives

### Step 2: Chart Format Reverse Engineering

**Method A: Pattern Matching**
1. Extract chart data from known song (e.g., "Walkie Talkie Man")
2. Use your remaster's chart JSON as reference
3. Search ROM for matching patterns:
   - BPM value (108.0 for Walkie Talkie Man)
   - Note count
   - Timing values

**Method B: Decompilation Analysis**
1. Use `dsd` to decompile game code
2. Search for chart loading functions
3. Understand data structures
4. Map to your chart format

**Method C: Comparative Analysis**
1. Extract charts from multiple songs
2. Compare differences
3. Identify patterns and structure

### Step 3: Create Conversion Tools

**Chart Converter** (JSON → EBA Binary Format):
```python
# tools/convert_chart_to_eba.py
def convert_json_to_eba_binary(json_chart, output_file):
    """
    Convert your JSON chart format to EBA's binary format
    
    Steps:
    1. Parse JSON chart
    2. Convert to EBA binary structure
    3. Write to file
    """
    pass
```

**Audio Converter** (WAV/MP3 → SDAT/STRM):
```python
# tools/convert_audio_to_eba.py
def convert_audio_to_eba_format(audio_file, output_file):
    """
    Convert audio to EBA's format (likely SDAT or STRM)
    
    Steps:
    1. Load audio file
    2. Convert to DS audio format
    3. Match original file size/compression
    4. Write to ROM-compatible format
    """
    pass
```

### Step 4: ROM Patching Tool

**Create ROM Patcher**:
```python
# tools/patch_eba_rom.py
def patch_eba_rom(rom_path, chart_file, audio_file, output_path):
    """
    Patch EBA ROM with custom chart and audio
    
    Steps:
    1. Load ROM
    2. Locate chart data section
    3. Replace with new chart
    4. Locate audio section
    5. Replace with new audio
    6. Update file table if needed
    7. Save patched ROM
    """
    pass
```

---

## 📊 Chart Format Research Plan

### Known Data Points (From Your Analysis)

**Walkie Talkie Man**:
- BPM: 108.0
- Note count: ~252 (from your analysis)
- Timing: Various hit times in milliseconds

**Search Strategy**:
1. **Hex Search for BPM**: Search ROM for `6C 42` (108.0 as float) or `00 00 D8 42`
2. **Pattern Search**: Look for sequences matching note patterns
3. **Structure Analysis**: Identify repeating patterns (likely note entries)

### Expected Chart Structure

Based on rhythm game patterns, likely structure:

```cpp
// Hypothetical EBA chart structure
struct EBAChart {
    uint16_t song_id;
    uint16_t difficulty;  // 0=Easy, 1=Normal, 2=Hard, 3=Insane
    float bpm;
    uint32_t note_count;
    NoteEntry notes[];
};

struct NoteEntry {
    uint32_t time_ms;      // Hit time in milliseconds
    uint16_t x;            // X position (0-256 for DS screen)
    uint16_t y;            // Y position (0-192 for DS screen)
    uint8_t type;          // 0=circle, 1=slider, 2=spinner
    uint8_t flags;         // Additional flags
};
```

---

## 🎵 Audio Replacement Strategy

### Format Identification

**Test Method**:
1. Extract audio from one song
2. Analyze format (use `file` command or hex editor)
3. Try replacing with same-format audio
4. Test in emulator

### Compression Considerations

DS games often use:
- **IMA-ADPCM** - Common for streaming audio
- **PCM** - Uncompressed (rare, large files)
- **Custom compression** - Game-specific

**Approach**:
- Match original compression
- Match file size (or update file table)
- Test compatibility

---

## 🔗 Integration with Remaster Project

### Synergy Benefits

1. **Shared Chart Format**:
   - Your JSON charts → Convert to EBA binary
   - EBA binary → Convert to your JSON
   - **Bidirectional conversion!**

2. **Timing Research**:
   - Decompile EBA → Learn exact timing formulas
   - Apply to your remaster for accuracy

3. **Asset Pipeline**:
   - Extract assets from ROM → Use in remaster
   - Create assets in remaster → Inject into ROM

4. **Community Tools**:
   - Chart editor for remaster → Export to ROM format
   - ROM chart extractor → Import to remaster

### Tool Development Priority

1. **Chart Format Research** (Highest priority)
   - Enables custom songs in ROM
   - Provides timing/formula insights for remaster

2. **Audio Replacement** (High priority)
   - Completes custom song functionality
   - Tests ROM patching workflow

3. **Asset Replacement** (Medium priority)
   - Visual customization
   - Storyboard modding

---

## 🛡️ Legal & Ethical Considerations

### ROM Hacking Best Practices

1. **Distribution**:
   - Distribute **patches** (IPS, BPS, xdelta) not full ROMs
   - Require users to provide their own ROM
   - Clear disclaimer about Nintendo/iNiS ownership

2. **Attribution**:
   - Credit original game developers
   - Note that assets belong to Nintendo/iNiS
   - Mark as fan modification

3. **Non-Commercial**:
   - Keep project non-commercial
   - No monetization
   - Educational/research purposes

### Recommended Approach

- **Research & Documentation**: Study ROM structure (legal)
- **Tool Development**: Create conversion/patching tools (legal)
- **Patch Distribution**: Distribute patches only (legal, with disclaimers)
- **Community Sharing**: Users create and share their own patches (legal)

---

## 📚 Resources & References

### DS ROM Hacking Tools

- **Tinke**: https://github.com/pleonex/tinke
- **CrystalTile2**: Advanced ROM editor
- **NDSTool**: Command-line ROM manipulation
- **VGMTrans**: SDAT audio extraction
- **HxD / 010 Editor**: Hex editors

### DS Format Documentation

- **NitroFS**: DS file system format
- **SDAT**: Sound archive format
- **NCGR/NCLR/NSCR**: Graphics formats (you already know these!)

### Community Resources

- **ROMhacking.net**: General ROM hacking community
- **GBATemp**: DS/3DS modding community
- **Pokémon ROM Hacking Communities**: Extensive DS modding knowledge

### Your Existing Tools

- `dsrom-windows-x86_64.exe` - ROM extraction
- `dsd-windows-x86_64.exe` - Decompilation
- `QuickBMS/` - File extraction
- Ouendan 2 toolkit - Asset conversion

---

## 🚀 Recommended First Steps

### Week 1: ROM Exploration
1. **Extract ROM file system** using `dsrom`
2. **Explore structure** - identify folders, file types
3. **Document findings** - create file map
4. **Identify chart data location** - search for known values

### Week 2: Chart Format Research
1. **Extract chart from known song** (Walkie Talkie Man)
2. **Hex analyze** - look for patterns
3. **Compare with your JSON chart** - map fields
4. **Document structure** - create format specification

### Week 3: Audio Format Research
1. **Extract audio file** from same song
2. **Identify format** (SDAT, STRM, etc.)
3. **Test replacement** - try swapping audio
4. **Document requirements** - compression, format, size

### Week 4: Proof of Concept
1. **Create simple chart** in your JSON format
2. **Convert to EBA format** (based on research)
3. **Patch ROM** with new chart
4. **Test in emulator** - verify it works!

---

## 🎯 Success Criteria

### Minimum Viable ROM Hack

- [ ] Extract chart data from ROM
- [ ] Understand chart format structure
- [ ] Convert JSON chart → EBA binary format
- [ ] Patch ROM with custom chart
- [ ] Game loads and plays custom chart

### Full Custom Song Support

- [ ] Chart replacement working
- [ ] Audio replacement working
- [ ] Background/storyboard replacement (optional)
- [ ] Tool chain for easy modding
- [ ] Documentation for community

---

## 💡 Advanced Possibilities

### Future Enhancements

1. **Chart Editor Integration**:
   - Your remaster editor → Export to ROM format
   - One tool for both projects!

2. **Community Modding Platform**:
   - Chart sharing website
   - ROM patch distribution
   - Rating/review system

3. **Multi-Song Packs**:
   - Replace entire song sets
   - Custom campaigns
   - Themed song packs

4. **Visual Modding**:
   - Custom agent models
   - Custom backgrounds
   - Custom UI themes

---

## 📝 Next Actions

### Immediate (This Week)

1. **Extract EBA ROM** using `dsrom`:
   ```bash
   dsrom-windows-x86_64.exe extract "reference/roms/Elite Beat Agents.nds" rom_extract/
   ```

2. **Explore file structure** - document what you find

3. **Search for chart data** - look for BPM values, note patterns

4. **Create research document** - `docs/ROM_CHART_FORMAT_RESEARCH.md`

### Short-term (This Month)

1. **Reverse engineer chart format** - map structure
2. **Create chart converter** - JSON → EBA binary
3. **Test ROM patching** - proof of concept
4. **Document findings** - share with community

### Long-term (Next 3 Months)

1. **Complete tool chain** - chart + audio replacement
2. **Community release** - tools + documentation
3. **Example mods** - showcase custom songs
4. **Integration** - connect with remaster project

---

## 🤝 Community Impact

**This would be HUGE for the EBA community!**

- First public ROM hacking tools for EBA
- Enable custom song creation
- Revive interest in the game
- Connect remaster and ROM hacking communities
- Educational value for DS ROM hacking

**You'd be pioneering EBA ROM hacking!** 🎉

---

## 📌 Key Takeaways

1. **ROM hacking is feasible** - DS games are well-understood
2. **You have the tools** - decompilers, extractors ready
3. **Chart format is key** - once understood, everything follows
4. **Synergy with remaster** - research benefits both projects
5. **Community potential** - could create active modding scene

**This is an exciting direction that complements your remaster perfectly!** 🚀

