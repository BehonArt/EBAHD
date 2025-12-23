# ROM Hacking Workspace

This directory contains all files related to EBA ROM hacking and modding.

**Keep this separate from the remaster build files in `/build`!**

## Directory Structure

- `patches/` - XDelta patch files (.xdelta) for distribution
- `patched_roms/` - Patched ROM files for testing (DO NOT DISTRIBUTE)
- `charts/` - Custom chart files (.seq_ format)
  - `converted/` - JSON ↔ SEQ conversion outputs
- `audio/` - Custom audio files
  - `converted/` - Audio format conversions
- `tools/` - ROM hacking specific tools/scripts
- `docs/` - ROM hacking documentation

## Reference Files

- Original ROM extraction: `../rom_extract/eba/`
- Decompiled code: `../decompiled/arm9/`
- Original ROM: `../reference/roms/Elite Beat Agents.nds`

## Workflow

1. Extract/modify charts → `charts/`
2. Convert audio → `audio/converted/`
3. Build patched ROM → `patched_roms/`
4. Create XDelta patch → `patches/`
5. Test in emulator using patched ROM

## Legal Note

- Patched ROMs are for testing only
- Distribute XDelta patches only (users provide own ROM)
- Never distribute full ROMs

