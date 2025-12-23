# Audio and Text Rendering Issues - Questions for Gemini

## Context
We have a C++17 rhythm game editor built with OpenGL (immediate mode) on Windows. Two critical issues persist:

## Issue 1: Text Not Rendering in Editor

### Current Implementation
- Using `TextRenderer` based on stb_truetype library
- Initializes with Windows system fonts (Arial, Calibri, Segoe UI, Tahoma)
- Uses OpenGL immediate mode (`glBegin/glEnd`, `glVertex2f`)
- Texture atlas approach with glyph caching
- Checked with `TextRenderer::IsInitialized()` before rendering

### Rendering Code
```cpp
void TextRenderer::RenderTextUTF8(float x, float y, const std::string& utf8Text,
                                  float r, float g, float b, float a) {
    if (!s_initialized || s_atlasTexture == 0) return;

    glEnable(GL_BLEND);
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    glEnable(GL_TEXTURE_2D);
    glBindTexture(GL_TEXTURE_2D, s_atlasTexture);
    glColor4f(r, g, b, a);

    // ... renders glyphs using glBegin(GL_QUADS) / glEnd()
    // Uses glVertex2f() with screen pixel coordinates
}
```

### Integration
- Called during editor rendering after `SpriteRenderer::BeginFrame()`
- SpriteRenderer sets up projection: `glOrtho(0, screenWidth, screenHeight, 0, -1, 1)` (top-left origin, pixel coordinates)
- Text is rendered using same coordinate system (x, y in pixels, top-left origin)

### What We've Checked
- Font files exist at paths (verified with Test-Path)
- TextRenderer::Initialize() appears to succeed (returns true)
- TextRenderer::IsInitialized() returns true when checked
- No OpenGL errors during texture creation (added glGetError checks)
- OpenGL context is current when TextRenderer initializes

### Symptoms
- No text visible on UI buttons, labels, or anywhere in editor
- Buttons render as colored rectangles (geometry works, text doesn't)
- No console errors about text rendering

### Questions for Gemini
1. **Matrix/State Issue**: Could TextRenderer's OpenGL state modifications (glEnable/glDisable GL_TEXTURE_2D, GL_BLEND) interfere with rendering if called in the wrong order relative to SpriteRenderer?

2. **Glyph Atlas**: If glyphs are added to atlas on-demand (first render), could empty atlas cause invisible text? Should we pre-populate common characters?

3. **Coordinate System**: TextRenderer uses `glVertex2f()` - is this compatible with the orthographic projection set up by SpriteRenderer? Could text be rendering off-screen?

4. **Texture Binding**: Should we verify the atlas texture is actually bound and contains valid data? Could the texture be all black/transparent?

5. **Immediate Mode Compatibility**: Are there known issues with immediate mode OpenGL text rendering in Windows? Should we switch to vertex arrays/VBOs?

6. **OpenGL Context**: Even though we check IsValid() and MakeCurrent(), could context switching issues cause text not to render?

---

## Issue 2: Audio Not Playing in Editor

### Current Implementation
- Using Windows MCI (Media Control Interface) API
- `mciSendStringW` for audio commands
- WAV file format
- Path resolution from relative to absolute using executable directory

### Audio System Code
```cpp
void AudioSystem::StartMusic(const std::wstring& path) {
    StopMusic();
    
    std::wstring absolute = ResolveWidePath(path);  // Converts relative to absolute
    
    // Check file exists
    DWORD fileAttributes = GetFileAttributesW(absolute.c_str());
    if (fileAttributes == INVALID_FILE_ATTRIBUTES) {
        // Error logged
        return;
    }
    
    // Open with MCI
    std::wstring openCmd = L"open \"" + absolute + L"\" type waveaudio alias " + kMusicAlias;
    MCIERROR mciError = mciSendStringW(openCmd.c_str(), nullptr, 0, nullptr);
    if (mciError != 0) {
        // Error logged with mciGetErrorStringW
        return;
    }
    
    // Play
    std::wstring playCmd = std::wstring(L"play ") + kMusicAlias + L" from 0";
    mciError = mciSendStringW(playCmd.c_str(), nullptr, 0, nullptr);
    // ... error handling
}
```

### What We've Checked
- Audio file exists: `assets/music/walkie_talkie_man.wav` and `build/bin/Release/assets/music/walkie_talkie_man.wav`
- Added file existence checks with GetFileAttributesW
- Added MCI error reporting with mciGetErrorStringW
- Added console logging for resolved paths

### Symptoms
- No audio plays when pressing Space to play/pause
- No audio plays when scrubbing timeline
- Console shows: `[Editor] Audio path (wide): assets/music/walkie_talkie_man.wav` (repeatedly)
- Need to check console for actual MCI error messages

### Questions for Gemini
1. **MCI Aliases**: Could the alias name `kMusicAlias = L"EBAHD_BGM"` conflict if multiple instances or previous sessions left it open? Should we use unique aliases?

2. **Path Issues**: MCI with WAV files - are there known issues with spaces in paths, long paths, or Unicode paths? Should we use short path names (8.3 format)?

3. **MCI Commands**: Is `"play alias from 0"` the correct syntax? Should we use milliseconds or time format instead of "0"?

4. **Timing**: If we call `StartMusic()` then immediately `SeekMusic()`, could that cause issues if the file isn't fully opened yet?

5. **WAV Format**: Are there WAV format requirements for MCI? Could codec or sample rate issues cause silent playback?

6. **Alternative APIs**: Should we consider DirectSound, WASAPI, or a library like FMOD/SDL_mixer instead of MCI for better reliability?

---

## System Info
- **OS**: Windows 10/11
- **Compiler**: MSVC 2019 (Visual Studio 16 2019)
- **Architecture**: x64
- **OpenGL**: Immediate mode (legacy, not core profile)
- **Audio**: Windows MCI API
- **Build System**: CMake

## What to Check Next
1. Console output when running editor - does TextRenderer say "initialized successfully"?
2. Console output when pressing Space - what MCI errors appear?
3. Is audio file actually playable outside the editor (test in Windows Media Player)?
4. Are there any Windows audio device/permission issues?





