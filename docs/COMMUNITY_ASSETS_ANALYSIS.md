# Community Assets & ROM Analysis

**Date**: 2025-01-20  
**Purpose**: Analysis of extracted Ouendan 2 assets and tools for potential integration

---

## What We Have

### 1. **Decompilation Tools** (`community/`)
- **`dsd-windows-x86_64.exe`** - Nintendo DS decompiler (from AetiasHax)
- **`dsrom-windows-x86_64.exe`** - DS ROM extractor (from AetiasHax)
- **`QuickBMS/`** - File extraction tool for various game formats

### 2. **Extracted Ouendan 2 Assets** (`community/ouendan 2 toolkit/`)

#### 2D Assets (`picin2d/`)
- **NCGR** (Nitro Cell Graphics Resource) - Tile graphics/sprites
- **NCLR** (Nitro Color Resource) - Color palettes
- **NSCR** (Nitro Screen Resource) - Background screens
- **NCER** (Nitro Cell Animation Resource) - Sprite animations

**Key Files Found**:
- `font10x11.NCGR_`, `font10x11.NCLR_`, `font10x11.NSCR_` - **Original game font!**
- Menu assets (468 files)
- Battle/combat assets (59 files)
- Storyboard assets (16,000+ files across songs)
- Background assets

**Conversion Tools**:
- `yyt2_ncer.exe` - Converts NCER (animations)
- `yyt2_nscr.exe` - Converts NSCR (screens)
- `bitmap_import.py` - Python script for importing modified images

#### 3D Assets (`picin3d/`)
- **NTFP/NTFT** - 3D textures
- **NSBCA** - 3D model animations
- **NSBMD** - 3D models
- **NSBTP** - 3D texture palettes

**Key Files**:
- Agent models (`mdl/` folder)
- Menu 3D elements
- UI textures (pause, buttons, etc.)

**Conversion Tools**:
- `yyt2_ntft.exe` - Converts NTFT textures

### 3. **Original ROMs** (`reference/roms/`)
- `Elite Beat Agents.nds` - Original EBA ROM
- `1081 - Moero Nekketsu Rhythm Damashii Osu Tatakae Ouendan 2 (J)(iND).nds` - Ouendan 2 ROM

---

## Potential Uses

### 1. **Font Extraction & Conversion** ⭐ HIGH PRIORITY
**Current Issue**: Text rendering not working in remaster  
**Solution**: Extract and convert original game font

**Files to Use**:
- `font10x11.NCGR_` - Font graphics
- `font10x11.NCLR_` - Font color palette
- `font10x11.NSCR_` - Font screen layout

**Process**:
1. Use conversion tools to extract font bitmap from NCGR
2. Convert palette from NCLR
3. Create a TTF or bitmap font from the extracted data
4. Use in remaster's TextRenderer

**Benefits**:
- Authentic look matching original game
- Known to work (it's the original font!)
- May help debug text rendering issues

### 2. **Asset Import Pipeline**
**Goal**: Convert Nintendo DS formats to modern formats for remaster

**Format Mapping**:
- **NCGR → PNG/BMP**: Tile graphics → standard images
- **NCLR → Palette**: Color palettes → RGBA colors
- **NSCR → PNG**: Background screens → full images
- **NTFP/NTFT → PNG**: 3D textures → standard textures

**Implementation Ideas**:
- Create converter utility using existing tools
- Batch convert all assets
- Store converted assets in `assets/textures/original/`

### 3. **Reference for Original Game Behavior**
**Use Cases**:
- Study original font rendering approach
- Understand original asset organization
- Reference for UI layout and design
- Animation timing and effects

### 4. **Direct Asset Usage**
**Possibilities**:
- Use original backgrounds (converted to PNG)
- Use original UI elements
- Use original character sprites/models
- Use original effects and animations

**Legal Note**: Ensure you have rights to use these assets. Since this is a remaster/fan project, consider:
- Using as reference only
- Creating new assets inspired by originals
- Proper attribution if using directly

---

## Technical Details

### Nintendo DS File Formats

#### NCGR (Nitro Cell Graphics Resource)
- Tile-based graphics format
- Used for sprites, fonts, UI elements
- Supports multiple color depths (4-bit, 8-bit, 16-bit)
- Can be converted to standard bitmap formats

#### NCLR (Nitro Color Resource)
- Color palette format
- Typically 16 or 256 colors
- Used with NCGR for indexed color graphics

#### NSCR (Nitro Screen Resource)
- Background/screen format
- Tile map data
- References NCGR tiles and NCLR palettes

#### NCER (Nitro Cell Animation Resource)
- Sprite animation format
- Defines cell (sprite) positions and transformations
- Used for animated sprites

### Conversion Workflow

**For 2D Assets**:
```
NCGR + NCLR → BMP/PNG (via yyt2 tools or custom converter)
NSCR → PNG (full background image)
NCER → Animation data (JSON or custom format)
```

**For 3D Assets**:
```
NTFP/NTFT → PNG (texture images)
NSBMD → OBJ/FBX (3D models, may need additional tools)
NSBCA → Animation data
```

---

## Implementation Plan

### Phase 1: Font Extraction (Immediate)
1. **Extract font bitmap** from `font10x11.NCGR_`
2. **Extract palette** from `font10x11.NCLR_`
3. **Convert to TTF or bitmap font**
4. **Test in remaster** - may help debug text rendering!

### Phase 2: Asset Converter Utility
1. **Create C++ utility** or Python script
2. **Use existing tools** (`yyt2_*.exe`) or implement format readers
3. **Batch convert** all assets
4. **Organize** converted assets in project structure

### Phase 3: Integration
1. **Replace placeholder assets** with converted originals
2. **Update asset loading** to use new files
3. **Test and refine**

---

## Tools & Resources

### Existing Tools in Project
- `community/ouendan 2 toolkit/picin2d/yyt2_ncer.exe`
- `community/ouendan 2 toolkit/picin2d/yyt2_nscr.exe`
- `community/ouendan 2 toolkit/picin3d/yyt2_ntft.exe`
- `community/ouendan 2 toolkit/picin2d/bitmap_import.py`

### External Resources
- **AetiasHax tools**: https://github.com/AetiasHax/ds-rom, https://github.com/AetiasHax/ds-decomp
- **Nintendo DS format documentation**: Various homebrew/ROM hacking resources
- **QuickBMS**: http://aluigi.altervista.org/quickbms.htm

### Project Integration Points
- **TextureLoader**: Currently uses stb_image (PNG/JPG) - can add NCGR→PNG conversion
- **TextRenderer**: Uses TTF fonts - can add bitmap font support
- **GraphicsAssets**: Loads from `assets/textures/` - can add original asset path

---

## Next Steps

### Immediate (Font Extraction)
1. **Test font extraction**:
   ```bash
   # Try using yyt2 tools or QuickBMS to extract font10x11
   # Convert to PNG/BMP
   # Create TTF or bitmap font
   ```

2. **Add to remaster**:
   - Place in `assets/fonts/original/`
   - Update TextRenderer to load it
   - Test if it renders correctly

### Short-term (Asset Pipeline)
1. **Create converter script** for NCGR/NCLR → PNG
2. **Batch convert** key assets (backgrounds, UI elements)
3. **Organize** in project structure

### Long-term (Full Integration)
1. **Complete asset conversion** of all assets
2. **Update asset loading** to support both original and custom assets
3. **Create asset management system** for switching between asset sets

---

## Questions to Consider

1. **Legal**: Can we use original assets directly, or should we recreate them?
2. **Scope**: Which assets are most important to convert first?
3. **Format**: Should we convert everything to standard formats, or support DS formats natively?
4. **Priority**: Font extraction vs. other assets - what's most urgent?

---

## Font Extraction - Detailed Plan

Since text rendering is currently broken, extracting the original font could be very valuable:

### Option A: Direct Bitmap Font
1. Extract `font10x11.NCGR_` → bitmap image
2. Extract `font10x11.NCLR_` → color palette
3. Create bitmap font atlas (similar to current TextRenderer approach)
4. Map characters to glyph positions

### Option B: Convert to TTF
1. Extract font bitmap
2. Use tool like `potrace` or `fontforge` to convert bitmap → vector
3. Generate TTF file
4. Use existing TextRenderer TTF loading

### Option C: Study Original Rendering
1. Analyze how original game renders font
2. Understand coordinate system and layout
3. Replicate approach in remaster

**Recommendation**: Start with Option A (bitmap font) since it's fastest and TextRenderer already supports bitmap fonts via atlas.

---

## File Structure Suggestion

```
assets/
  fonts/
    original/          # Extracted original fonts
      font10x11.png    # Extracted font bitmap
      font10x11.pal    # Color palette
    custom/            # Custom/remaster fonts
  textures/
    original/          # Converted original game assets
      2d/              # 2D sprites, backgrounds
      3d/              # 3D textures
    custom/            # Custom/remaster assets
  models/
    original/          # Converted 3D models (if applicable)
    custom/            # Custom models
```

---

## Conclusion

The community assets provide a treasure trove of original game data that could:
1. **Help debug text rendering** (original font)
2. **Provide authentic assets** for the remaster
3. **Serve as reference** for original game behavior
4. **Enable asset pipeline** for future expansion

**Immediate Action**: Extract and test the original font (`font10x11`) - it might solve the text rendering issue and provide an authentic look!



















