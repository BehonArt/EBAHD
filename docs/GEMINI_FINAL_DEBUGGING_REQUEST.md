# Critical Editor Issues - Final Debugging Request for Gemini

## Project Context
- **Language**: C++17
- **Platform**: Windows 10/11
- **Graphics**: OpenGL (immediate mode, legacy fixed-function pipeline)
- **Build System**: CMake with Visual Studio 2019 (x64)
- **Audio API**: Windows MCI (Media Control Interface)
- **Status**: Build succeeds, EXE updates, but three critical issues persist

---

## Issue 1: Audio Restart Loop - MCI Reports Success But No Audio

### Current Symptoms
**Console Output** (repeated TWICE, indicating restart loop):
```
AudioSystem: Resolved path: F:\EBAHD\build\bin\Release\assets/music/walkie_talkie_man.wav
AudioSystem: Short path: F:\EBAHD\build\bin\Release\assets/music/walkie_talkie_man.wav
AudioSystem: Device ready: true
AudioSystem: Successfully started playing: F:\EBAHD\build\bin\Release\assets/music/walkie_talkie_man.wav
AudioSystem: After play command, IsPlaying() = YES
AudioSystem: Actual playback mode: playing
```

**Problem**:
- Audio system reports success TWICE (restart loop still happening)
- MCI reports "playing" status
- **No audio is heard in editor**
- ✅ **Audio WORKS in gameplay mode** (pressing E to enter gameplay, audio plays correctly)
- ❌ **Audio DOES NOT work in editor mode** (pressing Space, scrubbing timeline)

### What We've Tried
1. ✅ Added debounce flag `s_isPlaybackRequested` to prevent restart loop
2. ✅ Changed `PlayPause()` to trust internal `state.isPlaying` instead of MCI status
3. ✅ Added `IsMusicLoaded()` to check if audio is loaded
4. ✅ Modified `SeekTo()` to auto-load audio for scrubbing
5. ✅ Increased delay to 100ms before seeking
6. ✅ Converted paths to short path (8.3 DOS format)
7. ✅ Used unique aliases with `GetTickCount()`
8. ✅ Set volume to maximum (1000)

### Code Implementation

#### AudioSystem::StartMusic()
```cpp
void AudioSystem::StartMusic(const std::wstring& path) {
    // Prevent spamming - if we already requested playback, don't restart
    if (s_isPlaybackRequested) {
        // Check if actually playing now (MCI might have caught up)
        if (IsMusicPlaying()) {
            return;  // Already playing, don't restart
        }
        // If still not playing after a moment, allow restart (maybe it failed)
    }
    
    StopMusic();
    s_isPlaybackRequested = false;  // Reset flag when stopping
    
    // ... path resolution, file checks ...
    
    // Open MCI device
    std::wstring openCmd = L"open \"" + shortPath + L"\" type waveaudio alias " + s_currentAlias;
    mciSendStringW(openCmd.c_str(), nullptr, 0, nullptr);
    
    // Set volume, seek to start, play
    // ...
    
    s_isPlaybackRequested = true;  // Mark that we've requested playback
}
```

#### EditorManager::PlayPause()
```cpp
void EditorManager::PlayPause() {
    auto& state = EditorState::GetInstance();
    
    if (state.isPlaying) {
        state.isPlaying = false;
        AudioSystem::PauseMusic();
    } else {
        state.isPlaying = true;
        
        if (!state.chart.metadata.audioFile.empty()) {
            std::wstring audioPath(...);
            
            // Load audio if not already loaded
            if (!AudioSystem::IsMusicLoaded()) {
                AudioSystem::StartMusic(audioPath);
                Sleep(100);
            } else {
                AudioSystem::ResumeMusic();
            }
            
            AudioSystem::SeekMusic(state.currentTime);
        }
    }
}
```

#### EditorManager::SeekTo()
```cpp
void EditorManager::SeekTo(int timeMs) {
    auto& state = EditorState::GetInstance();
    state.SetCurrentTime(timeMs);
    
    if (!state.chart.metadata.audioFile.empty()) {
        // Load audio if not already loaded
        if (!AudioSystem::IsMusicLoaded()) {
            std::wstring audioPath(...);
            AudioSystem::StartMusic(audioPath);
            if (!state.isPlaying) {
                Sleep(100);
                AudioSystem::PauseMusic();
            }
        }
        
        if (AudioSystem::IsMusicLoaded()) {
            AudioSystem::SeekMusic(timeMs);
        }
    }
}
```

### Key Difference: Gameplay vs Editor

**Gameplay Code** (WORKS ✅):
```cpp
void GameplayManager::StartChart() {
    s_chartPlaying = true;
    s_currentChartTime = 0;
    std::wstring audioPath(s_currentChart.metadata.audioFile.begin(), 
                          s_currentChart.metadata.audioFile.end());
    AudioSystem::StartMusic(audioPath);  // Called ONCE, audio plays
    s_chartStartTime = std::chrono::high_resolution_clock::now();
}
```

**Editor Code** (DOESN'T WORK ❌):
- Same `AudioSystem::StartMusic()` call
- Same audio file
- Same path resolution
- **But audio doesn't play and restart loop occurs**

### Questions for Gemini
1. **Why does the debounce flag not prevent the restart loop?** The console shows `StartMusic()` being called twice despite the flag check. Is `s_isPlaybackRequested` being reset somewhere?

2. **Why does MCI report "playing" but no audio is heard?**
   - MCI status: "playing" ✅
   - `IsMusicPlaying()`: YES ✅
   - Actual audio: Silent ❌
   - Could MCI be playing to a muted device or wrong audio endpoint?

3. **Why does audio work in gameplay but not editor?** Same `AudioSystem::StartMusic()` call, same file, but different behavior. What could be different between the two contexts?

4. **Is `SeekTo()` causing the restart loop?** When scrubbing, `SeekTo()` calls `StartMusic()` if audio isn't loaded. Could this be interfering with `PlayPause()`?

5. **Should we abandon MCI entirely?** Commander Khan recommended switching to miniaudio or SDL_mixer. Given the persistent issues, is this the right time to switch?

---

## Issue 2: Text Not Rendering - Invisible Text Despite Correct Setup

### Current Symptoms
- ❌ **No text visible** on buttons, labels, or anywhere in editor
- ✅ Buttons render as colored rectangles (geometry works, text doesn't)
- ✅ Title bar text works (rendered by Windows, not TextRenderer)
- ✅ Console shows no errors
- ✅ `TextRenderer::IsInitialized()` returns `true`
- ✅ Font files exist and are readable

### What We've Tried
1. ✅ Added `glPixelStorei(GL_UNPACK_ALIGNMENT, 1)` before texture uploads (byte alignment fix)
2. ✅ Added `glTexEnvi(GL_TEXTURE_ENV, GL_TEXTURE_ENV_MODE, GL_MODULATE)` for immediate mode
3. ✅ Pre-populated glyph atlas with common ASCII characters during initialization
4. ✅ Added texture binding verification (`glGetIntegerv(GL_TEXTURE_BINDING_2D)`)
5. ✅ Added OpenGL error checking (`glGetError()`)
6. ✅ Ensured OpenGL context is current during initialization
7. ✅ Added debug quad code (commented out, not yet tested)

### Code Implementation

#### TextRenderer::Initialize()
```cpp
bool TextRenderer::Initialize(const char* fontPath, int fontSize) {
    // Load TTF font file
    // Initialize stb_truetype
    // Create OpenGL texture atlas (GL_RGBA format)
    
    glGenTextures(1, &s_atlasTexture);
    glBindTexture(GL_TEXTURE_2D, s_atlasTexture);
    
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP);
    
    // CRITICAL: Force 1-byte alignment for generated bitmaps
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
    
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, ATLAS_WIDTH, ATLAS_HEIGHT, 0, 
                 GL_RGBA, GL_UNSIGNED_BYTE, s_atlasBitmap.data());
    
    glPixelStorei(GL_UNPACK_ALIGNMENT, 4);  // Restore default
    
    // Pre-populate common characters
    PrepopulateAtlas();
}
```

#### TextRenderer::RenderTextUTF8()
```cpp
void TextRenderer::RenderTextUTF8(float x, float y, const std::string& utf8Text,
                                  float r, float g, float b, float a) {
    if (!s_initialized || s_atlasTexture == 0) return;
    
    glMatrixMode(GL_MODELVIEW);
    glEnable(GL_BLEND);
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    glEnable(GL_TEXTURE_2D);
    glBindTexture(GL_TEXTURE_2D, s_atlasTexture);
    
    // Verify texture is actually bound
    GLint boundTexture = 0;
    glGetIntegerv(GL_TEXTURE_BINDING_2D, &boundTexture);
    if (boundTexture != static_cast<GLint>(s_atlasTexture)) {
        glBindTexture(GL_TEXTURE_2D, s_atlasTexture);
    }
    
    glTexEnvi(GL_TEXTURE_ENV, GL_TEXTURE_ENV_MODE, GL_MODULATE);
    glColor4f(r, g, b, a);
    
    // Render each character using glBegin(GL_QUADS) / glEnd()
    for (each character) {
        GlyphInfo glyph = GetGlyph(codepoint);
        if (glyph.valid && glyph.width > 0 && glyph.height > 0) {
            glBegin(GL_QUADS);
            glTexCoord2f(glyph.u0, glyph.v0); glVertex2f(x0, y0);
            glTexCoord2f(glyph.u1, glyph.v0); glVertex2f(x1, y0);
            glTexCoord2f(glyph.u1, glyph.v1); glVertex2f(x1, y1);
            glTexCoord2f(glyph.u0, glyph.v1); glVertex2f(x0, y1);
            glEnd();
        }
    }
    
    glBindTexture(GL_TEXTURE_2D, 0);
    glDisable(GL_TEXTURE_2D);
    glDisable(GL_BLEND);
    glColor4f(1.0f, 1.0f, 1.0f, 1.0f);
}
```

#### Rendering Order
```cpp
void EditorManager::Render(int width, int height) {
    RenderPlayfield(width, height);   // Draws sprites using SpriteRenderer
    RenderUI(width, height);          // Draws buttons (quads), then calls TextRenderer
    RenderTimeline(width, height);    // Draws timeline, then calls TextRenderer
    RenderToolbar(width, height);     // Draws buttons (quads), then calls TextRenderer
}

// Called from main loop:
SpriteRenderer::BeginFrame(width, height);  // Sets up glOrtho(0, width, height, 0, -1, 1)
Renderer::RenderOpenGL(width, height);      // Calls EditorManager::Render
SpriteRenderer::EndFrame();
g_openglContext->SwapBuffers();
```

#### SpriteRenderer Setup
```cpp
void SpriteRenderer::BeginFrame(int screenWidth, int screenHeight) {
    glDisable(GL_DEPTH_TEST);
    glEnable(GL_BLEND);
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    glViewport(0, 0, screenWidth, screenHeight);
    
    glMatrixMode(GL_PROJECTION);
    glLoadIdentity();
    glOrtho(0, screenWidth, screenHeight, 0, -1, 1);  // Top-left origin, pixel coordinates
    
    glMatrixMode(GL_MODELVIEW);
    glLoadIdentity();
    
    glClearColor(0.0f, 0.0f, 0.0f, 1.0f);
    glClear(GL_COLOR_BUFFER_BIT);
}
```

### Debug Quad (Not Yet Tested)
We have commented-out debug code to draw the entire atlas as a test quad:
```cpp
// DEBUG: Draw the whole atlas as a test quad
glEnable(GL_TEXTURE_2D);
glBindTexture(GL_TEXTURE_2D, s_atlasTexture);
glTexEnvi(GL_TEXTURE_ENV, GL_TEXTURE_ENV_MODE, GL_MODULATE);
glColor4f(1.0f, 0.0f, 0.0f, 1.0f); // Red tint
glBegin(GL_QUADS);
    glTexCoord2f(0.0f, 0.0f); glVertex2f(100.0f, 100.0f);
    glTexCoord2f(1.0f, 0.0f); glVertex2f(600.0f, 100.0f);
    glTexCoord2f(1.0f, 1.0f); glVertex2f(600.0f, 600.0f);
    glTexCoord2f(0.0f, 1.0f); glVertex2f(100.0f, 600.0f);
glEnd();
```

### Questions for Gemini
1. **What else could cause invisible text despite correct OpenGL setup?**
   - Byte alignment: Fixed ✅
   - Texture environment: Fixed ✅
   - Atlas population: Done ✅
   - Texture binding: Verified ✅
   - What are we missing?

2. **Could SpriteRenderer be interfering with TextRenderer state?** 
   - `SpriteRenderer::DrawQuad()` uses `glDisable(GL_TEXTURE_2D)` at the end
   - TextRenderer re-enables it, but could there be state leakage?

3. **Should we test the debug quad first, or is there another diagnostic step?**
   - What should we look for in the debug quad output?

4. **Could the texture atlas be all zeros/empty?** 
   - How can we verify the atlas actually contains glyph data?
   - Should we dump the atlas bitmap to a file for inspection?

5. **Coordinate system issue?**
   - TextRenderer uses `glVertex2f(x, y)` with screen pixel coordinates
   - SpriteRenderer sets `glOrtho(0, width, height, 0, -1, 1)`
   - Could text be rendering off-screen or behind something?

---

## Issue 3: Editor Buttons Not Functional

### Current Symptoms
- ✅ Buttons render (colored rectangles)
- ❌ No text on buttons (related to Issue 2)
- ❌ Clicking buttons does nothing
- ✅ Keyboard shortcuts work (1-5 for tools, Space for play/pause)

### Code Analysis

#### Button Rendering
```cpp
void EditorManager::RenderToolbar(int width, int height) {
    // Tool buttons
    const char* tools[] = { "Select (1)", "Circle (2)", "Slider (3)", "Spinner (4)", "Hold (5)" };
    float toolY = 40.0f;
    for (int i = 0; i < 5; ++i) {
        bool isActive = (static_cast<int>(state.currentTool) == i);
        float r = isActive ? 0.4f : 0.2f;
        float g = isActive ? 0.4f : 0.2f;
        float b = isActive ? 0.6f : 0.3f;
        SpriteRenderer::DrawQuad(5, toolY, sidebarWidth - 10, 25.0f, r, g, b, 1.0f);
        
        if (TextRenderer::IsInitialized()) {
            TextRenderer::RenderText(10, toolY + 5, tools[i], 1.0f, 1.0f, 1.0f, 1.0f);
        }
        toolY += 30.0f;
    }
}
```

#### Mouse Click Handler
```cpp
void EditorManager::OnMouseClick(int screenX, int screenY, bool leftButton) {
    if (!s_editorActive) return;
    
    // Check if clicking on timeline
    if (leftButton && screenY >= s_timelineStartY && ...) {
        HandleTimelineClick(screenX, screenY);
        return;
    }
    
    // Convert screen to chart coordinates
    ChartArea chartArea = Renderer::GetChartArea();
    int chartX, chartY;
    chartArea.ScreenToChart(screenX, screenY, chartX, chartY);
    
    // Handle tool placement (CIRCLE, SLIDER, etc.)
    // BUT: No handler for toolbar button clicks!
}
```

### Problem Identified
**Buttons are rendered but have NO click handlers!** The `OnMouseClick()` function only handles:
- Timeline clicks
- Chart area clicks (for placing notes)
- **Missing**: Toolbar button click detection

### Questions for Gemini
1. **Should we implement button click handlers, or is there a reason they're keyboard-only?**
   - The buttons are clearly meant to be clickable (they highlight when active)
   - But there's no code to detect clicks on them

2. **Is this a design decision or missing implementation?**
   - Keyboard shortcuts work, so functionality exists
   - Just need to add click detection for the button rectangles

---

## System Information
- **OS**: Windows 10/11
- **Compiler**: MSVC 2019 (Visual Studio 16 2019)
- **Architecture**: x64
- **OpenGL**: Legacy immediate mode (not core profile)
- **Audio API**: Windows MCI
- **Build System**: CMake
- **Font Rendering**: stb_truetype library
- **Texture Atlas**: 1024x1024 RGBA bitmap

## What We Need From Gemini

### Priority 1: Audio
1. **Why is the restart loop still happening?** The debounce flag should prevent it, but console shows `StartMusic()` called twice.
2. **Why does MCI report success but play no audio?** Works in gameplay, not in editor.
3. **Should we switch to miniaudio/SDL_mixer?** Is MCI fundamentally broken for this use case?

### Priority 2: Text Rendering
1. **What diagnostic steps should we take next?** Test the debug quad? Dump the atlas to a file?
2. **What else could cause invisible text?** We've fixed byte alignment, texture environment, and verified binding.
3. **Could there be a state conflict between SpriteRenderer and TextRenderer?**

### Priority 3: Button Functionality
1. **Should we implement click handlers, or is keyboard-only intentional?**
2. **This is lower priority - can be fixed after audio/text work.**

## Recommended Next Steps
1. **Audio**: Add detailed logging to track exactly when/why `StartMusic()` is called multiple times. Consider switching to miniaudio if MCI proves intractable.
2. **Text**: Uncomment and test the debug quad to see what the atlas texture contains. If needed, dump the atlas bitmap to a file for inspection.
3. **Buttons**: Implement click handlers for toolbar buttons (lower priority, can wait).

## Files to Review
- `src/audio/AudioSystem.cpp` - Audio playback implementation
- `src/audio/AudioSystem.h` - Audio system interface
- `src/editor/EditorManager.cpp` - Editor logic, PlayPause(), SeekTo()
- `src/graphics/opengl/TextRenderer.cpp` - Text rendering implementation
- `src/graphics/opengl/TextRenderer.h` - Text renderer interface
- `src/gameplay/GameplayManager.cpp` - Working audio implementation (for comparison)




