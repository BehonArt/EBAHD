# EBA ROM Hacking Roadmap

**Date**: 2025-01-20  
**Goal**: Create custom song replacement for Walkie Talkie Man (Normal difficulty)

---

## 🎯 Prototype Blueprint

### Phase 1: Format Discovery & Analysis ✅ IN PROGRESS
**Goal**: Understand EBA's chart and audio formats

**Tasks**:
- [x] Extract ROM
- [x] Decompile ARM9 code
- [ ] Analyze `.seq_` file format (SS01_n.seq_ = Walkie Talkie Man Normal)
- [ ] Identify chart structure (header, note entries, etc.)
- [ ] Map fields (time, position, type, etc.)
- [ ] Understand audio format (BGM files, SDAT)
- [ ] Document format specification

**Tools**:
- HxD (hex editor)
- Python analysis scripts
- Decompiled code analysis

**Deliverable**: Format specification document

---

### Phase 2: Editor Adaptation
**Goal**: Create/adapt editor to work with EBA format

**Tasks**:
- [ ] Understand EBA grid system (4 resolution levels)
- [ ] Map EBA coordinate system to editor
- [ ] Create EBA chart loader (`.seq_` → internal format)
- [ ] Create EBA chart writer (internal format → `.seq_`)
- [ ] Test: Import SS01_n.seq_ (Walkie Talkie Man Normal)
- [ ] Test: Edit 1-2 notes/sliders
- [ ] Test: Export back to `.seq_` format
- [ ] Verify file size matches original (or understand size requirements)

**Considerations**:
- EBA uses 4 grid resolution levels (need to understand these)
- Coordinate system (DS screen: 256x192)
- Note types (circle, slider, spinner, hold)
- Timing format (milliseconds? frames?)

**Deliverable**: Working EBA chart editor/converter

---

### Phase 3: ROM Patching & Testing
**Goal**: Replace chart in ROM and verify it works

**Tasks**:
- [ ] Locate SS01_n.seq_ in ROM file system
- [ ] Create patched ROM with modified chart
- [ ] Test in emulator (DeSmuME, No$GBA, etc.)
- [ ] Verify:
  - Chart loads correctly
  - Edited notes appear in correct positions
  - Timing is correct
  - Gameplay works as expected
- [ ] Create XDelta patch for distribution

**Tools**:
- `dsrom` (ROM rebuilding)
- XDelta (patch creation)
- Emulator for testing

**Deliverable**: Working patched ROM + XDelta patch

---

### Phase 4: Audio Replacement
**Goal**: Replace Walkie Talkie Man audio with custom song

**Tasks**:
- [ ] Extract BPM and song length from chart
- [ ] Find matching song (similar BPM, length)
- [ ] Identify EBA audio format:
  - Check `data/bgm/SS01` file format
  - Check `data/sdat/sound_data.sdat` structure
  - Determine compression/codec
- [ ] Convert custom song to EBA format:
  - Match bitrate
  - Match codec
  - Match file size (or update file table)
- [ ] Replace audio in ROM
- [ ] Test in emulator
- [ ] Verify audio syncs with chart

**Deliverable**: ROM with custom audio + chart

---

## 📋 Current Focus: Walkie Talkie Man (SS01_n)

### Why This Song?
- ✅ Unlocked from start (no save file needed)
- ✅ Already analyzed in remaster project
- ✅ Known BPM: 108.0
- ✅ Chart file: `rom_extract/eba/files/data/seq/SS01_n.seq_` (2.4 KB)
- ✅ Audio file: `rom_extract/eba/files/data/bgm/SS01`

### Known Data
- **Song ID**: SS01
- **Difficulty**: Normal (n)
- **Chart File**: SS01_n.seq_ (2,425 bytes)
- **BPM**: 108.0 (from remaster analysis)
- **Note Count**: ~252 notes (estimated from video analysis)

---

## 🛠️ Tools Available

### ROM Tools
- ✅ `dsrom` - Extract/rebuild ROM
- ✅ `dsd` - Decompilation
- ✅ XDelta - Patch creation (`community/XDelta/`)
- ✅ HxD - Hex editor

### Analysis Tools
- ✅ Python scripts (can create more)
- ✅ Decompiled code (`decompiled/arm9/`)

### Testing
- Emulator (DeSmuME, No$GBA, etc.)
- Original ROM for comparison

---

## 📁 Directory Structure

### Separation of Concerns
**ROM Hacking files** should be kept separate from **Remaster build files**

```
EBAHD/
├── build/                    # Remaster app builds (KEEP SEPARATE)
│   └── bin/Release/          # Remaster executables/assets
│
├── rom_hacking/              # ROM hacking workspace (NEW)
│   ├── extracted/            # Extracted ROM files
│   │   └── eba/              # (symlink or copy of rom_extract/eba)
│   ├── decompiled/           # Decompiled code
│   │   └── arm9/             # (symlink or copy of decompiled/arm9)
│   ├── patches/              # XDelta patch files (.xdelta)
│   │   └── walkie_talkie_man_custom.xdelta
│   ├── patched_roms/         # Patched ROM files (for testing)
│   │   └── Elite Beat Agents (Patched).nds
│   ├── charts/               # Custom chart files
│   │   ├── SS01_n_custom.seq_
│   │   └── converted/        # JSON ↔ SEQ conversions
│   ├── audio/                # Custom audio files
│   │   ├── SS01_custom.bgm
│   │   └── converted/        # Audio format conversions
│   ├── tools/                # ROM hacking specific tools
│   │   ├── chart_converter.py
│   │   └── audio_converter.py
│   └── docs/                 # ROM hacking documentation
│       └── format_spec.md
│
├── rom_extract/              # Original extraction (reference)
├── decompiled/               # Original decompilation (reference)
└── build/                    # Remaster builds (DO NOT MIX)
```

**Note**: Consider using symlinks or keeping `rom_extract/` and `decompiled/` as shared references, but all **outputs** (patches, patched ROMs, converted files) go in `rom_hacking/`.

---

## 📝 Format Discovery Checklist

### Chart Format (`.seq_`)
- [ ] File header structure
- [ ] Note entry format
- [ ] Time encoding (ms? frames? ticks?)
- [ ] Position encoding (x, y coordinates)
- [ ] Note type encoding
- [ ] Slider format
- [ ] Spinner format
- [ ] Hold format
- [ ] BPM storage location
- [ ] Metadata (song name, etc.)

### Audio Format
- [ ] File format (SDAT? STRM? Custom?)
- [ ] Compression method
- [ ] Bitrate
- [ ] Sample rate
- [ ] Codec
- [ ] File size requirements
- [ ] Replacement method

### Grid System
- [ ] 4 resolution levels explained
- [ ] Coordinate mapping
- [ ] Grid snapping rules

---

## 🎯 Success Criteria

### Phase 1 Complete When:
- [ ] Can read `.seq_` file structure
- [ ] Can identify all note fields
- [ ] Understand timing format
- [ ] Document format specification

### Phase 2 Complete When:
- [ ] Editor can import SS01_n.seq_
- [ ] Editor can export to `.seq_` format
- [ ] Modified chart loads in game
- [ ] Edited notes appear correctly

### Phase 3 Complete When:
- [ ] Patched ROM works in emulator
- [ ] Edited notes play correctly
- [ ] XDelta patch created

### Phase 4 Complete When:
- [ ] Custom audio plays in game
- [ ] Audio syncs with chart
- [ ] Full custom song working

---

## 🚀 Next Immediate Steps

1. **Analyze SS01_n.seq_ in HxD**
   - Open file in hex editor
   - Compare with SS02_n.seq_ (larger file)
   - Identify patterns

2. **Search ROM for chart loading code**
   - Use HxD to search ROM for `.seq` string
   - Find file loading functions
   - Trace data structure

3. **Document findings**
   - Create format specification
   - Map fields to known values

4. **Create converter tool**
   - Python script to read `.seq_` format
   - Convert to JSON (for editor)
   - Convert back to `.seq_` (for ROM)

---

## 💡 Notes

- **Incremental approach**: Test each step before moving forward
- **Focus on one song**: Walkie Talkie Man only (reduce variables)
- **Normal difficulty**: Simplest to start with
- **Editor reuse**: Adapt existing editor rather than build from scratch
- **Legal**: Use XDelta patches (users provide own ROM)

---

**Status**: Ready to begin Phase 1 format discovery! 🚀

