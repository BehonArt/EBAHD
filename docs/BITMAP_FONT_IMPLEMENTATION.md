# Bitmap Font Implementation Plan

**Date**: 2025-01-20  
**Status**: Font extracted and analyzed, ready for implementation

---

## Font Analysis Results

**Font File**: `assets/fonts/original/font10x11.bmp`
- **Size**: 256x256 pixels
- **Character Size**: 10x11 pixels per character
- **Layout**: Grid of 25 columns × 23 rows = 575 character slots
- **Character Mapping**: ASCII order starting from space (0x20)
  - Slot 0 = ' ' (space)
  - Slot 1 = '!'
  - Slot 33 = 'A'
  - Slot 65 = 'a'
  - Slots 95+ likely contain Japanese characters

**Preview**: `assets/fonts/original/font10x11_preview.png` (shows grid overlay)

---

## Implementation Strategy

### Option 1: Add Bitmap Font Support to TextRenderer (Recommended)
- Add `InitializeBitmapFont()` method alongside `Initialize()`
- Load BMP using TextureLoader (stb_image supports BMP)
- Create glyph mapping from character code to UV coordinates
- Use same rendering pipeline (texture atlas approach)
- **Advantage**: Reuses existing rendering code, just different font source

### Option 2: Separate BitmapFontRenderer Class
- New class specifically for bitmap fonts
- Completely separate from TTF rendering
- **Advantage**: Clean separation, easier to debug
- **Disadvantage**: Code duplication

### Option 3: Unified Font Interface
- Abstract font loading behind interface
- Both TTF and bitmap fonts implement same interface
- **Advantage**: Most flexible, clean architecture
- **Disadvantage**: More refactoring needed

---

## Recommended Implementation (Option 1)

### Step 1: Add Bitmap Font Initialization
```cpp
bool TextRenderer::InitializeBitmapFont(const char* bitmapPath, 
                                         int charWidth, int charHeight,
                                         int charsPerRow, int startChar = 32);
```

### Step 2: Load Bitmap and Create Glyph Map
- Load BMP using TextureLoader or stb_image
- For each ASCII character, calculate UV coordinates:
  ```cpp
  int charIndex = codepoint - startChar;
  int col = charIndex % charsPerRow;
  int row = charIndex / charsPerRow;
  float u0 = (col * charWidth) / (float)bitmapWidth;
  float v0 = (row * charHeight) / (float)bitmapHeight;
  float u1 = ((col + 1) * charWidth) / (float)bitmapWidth;
  float v1 = ((row + 1) * charHeight) / (float)bitmapHeight;
  ```

### Step 3: Use Existing Rendering Pipeline
- Store glyph info in same GlyphInfo structure
- Use same texture atlas approach
- Same rendering code works!

---

## Why This Might Fix Text Rendering

1. **Simpler Pipeline**: Bitmap fonts don't require TTF parsing, glyph rasterization, or complex metrics
2. **Known Good Format**: This is the exact font the original game used
3. **Direct Texture Mapping**: No intermediate steps that could fail
4. **Matches Original**: If original game used bitmap fonts, this matches that approach exactly

---

## Next Steps

1. Implement `InitializeBitmapFont()` in TextRenderer
2. Update `main.cpp` to try bitmap font first, fallback to TTF
3. Test rendering - see if bitmap font works where TTF fails
4. Compare results to determine root cause

---

## Code Structure

```cpp
// In TextRenderer.h
bool InitializeBitmapFont(const char* bitmapPath, 
                          int charWidth = 10, int charHeight = 11,
                          int charsPerRow = 25, int startChar = 32);

// In TextRenderer.cpp
static bool s_usingBitmapFont = false;
static int s_charWidth = 10;
static int s_charHeight = 11;
static int s_charsPerRow = 25;
static int s_startChar = 32;

bool TextRenderer::InitializeBitmapFont(...) {
    // Load bitmap
    // Create glyph cache from bitmap layout
    // Set s_usingBitmapFont = true
}

// Modify GetGlyph() to handle bitmap fonts
static GlyphInfo GetGlyph(int codepoint) {
    if (s_usingBitmapFont) {
        // Calculate UV from grid position
    } else {
        // Existing TTF code
    }
}
```



















