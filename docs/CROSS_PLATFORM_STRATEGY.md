# Cross-Platform Development Strategy

## Target Platforms

1. **Windows** (Current) - Primary development platform
2. **Linux/Steam Deck** - Steam Deck uses Linux
3. **Android** - Mobile gaming
4. **iOS** (Future) - Mobile gaming

## Rendering Architecture Decision

### ✅ Chosen: OpenGL + Assimp

**Reasoning:**
- **OpenGL** works on all target platforms:
  - Windows: Native OpenGL support
  - Linux: Native OpenGL support
  - Android: OpenGL ES 2.0/3.0
  - iOS: OpenGL ES 2.0/3.0 (or Metal via abstraction)
  
- **Assimp** is cross-platform:
  - Loads FBX, glTF, OBJ, DAE, and many other formats
  - Works on Windows, Linux, macOS, Android, iOS
  - No platform-specific dependencies

### Current Windows-Only Code

**Problem**: Current codebase uses:
- **GDI+** for 2D rendering (Windows-only)
- **Win32 API** for window management (Windows-only)
- **PlaySound** for audio (Windows-only)

**Solution**: Abstract rendering and platform layers

## Migration Strategy

### Phase 1: Add OpenGL for 3D (Windows)
- Keep GDI+ for 2D UI/notes
- Add OpenGL context for 3D agent rendering
- Render 3D to texture, composite with GDI+
- **Benefit**: Agent model works, minimal disruption

### Phase 2: Abstract Rendering Layer
- Create `IRenderer` interface
- Implement `GDIPlusRenderer` (Windows 2D)
- Implement `OpenGLRenderer` (3D + future 2D)
- **Benefit**: Can swap implementations

### Phase 3: Abstract Platform Layer
- Create `IWindow` interface
- Implement `Win32Window` (current)
- Implement `SDL2Window` (cross-platform)
- **Benefit**: Same code works on all platforms

### Phase 4: Full Cross-Platform
- Replace GDI+ with OpenGL-based 2D rendering
- Use SDL2 for window/input/audio
- **Benefit**: Single codebase for all platforms

## File Structure (Proposed)

```
src/
├── platform/
│   ├── IWindow.h              (Abstract interface)
│   ├── Win32Window.h/cpp       (Windows implementation)
│   ├── SDL2Window.h/cpp        (Cross-platform implementation)
│   ├── IAudio.h                (Abstract interface)
│   ├── Win32Audio.h/cpp        (Windows implementation)
│   └── SDL2Audio.h/cpp         (Cross-platform implementation)
├── graphics/
│   ├── IRenderer.h             (Abstract interface)
│   ├── GDIPlusRenderer.h/cpp   (Windows 2D - temporary)
│   ├── OpenGLRenderer.h/cpp     (3D + future 2D)
│   ├── ModelLoader.h/cpp       (Uses Assimp - cross-platform)
│   └── AgentModel.h/cpp         (Platform-agnostic)
└── core/
    └── Platform.h              (Platform detection macros)
```

## Dependencies

### Current (Windows-only)
- GDI+ (Windows)
- Win32 API (Windows)
- PlaySound (Windows)

### Future (Cross-platform)
- **SDL2**: Window management, input, audio
- **OpenGL**: 3D and 2D rendering
- **Assimp**: Model loading
- **GLM**: Math library (OpenGL-friendly)

## CMake Configuration

```cmake
# Platform detection
if(WIN32)
    # Windows-specific
    target_link_libraries(... gdiplus user32 ...)
elseif(UNIX AND NOT APPLE)
    # Linux
    target_link_libraries(... GL X11 ...)
elseif(APPLE)
    # macOS/iOS
    target_link_libraries(... OpenGL ...)
endif()

# Cross-platform libraries
find_package(assimp REQUIRED)
find_package(SDL2 REQUIRED)  # For future cross-platform support
target_link_libraries(... assimp::assimp SDL2::SDL2)
```

## Implementation Priority

1. **Now**: Add OpenGL + Assimp for 3D agent (Windows)
2. **Next**: Abstract rendering interface
3. **Later**: Add SDL2 for cross-platform window/input
4. **Future**: Full cross-platform build system

## Benefits of This Approach

✅ **Incremental Migration**: Don't break existing Windows build
✅ **Test on Windows First**: OpenGL works on Windows, test there
✅ **Future-Proof**: Easy to add new platforms
✅ **Performance**: OpenGL is fast on all platforms
✅ **Tooling**: Good cross-platform debugging tools

## OpenGL ES Considerations

For mobile (Android/iOS), we'll use **OpenGL ES**:
- Subset of OpenGL (simpler, mobile-optimized)
- Same API concepts, slightly different function names
- Can use wrapper library (like GLAD) to handle differences
- Or use abstraction layer to switch between desktop/mobile GL

## iOS Specific Notes

iOS uses **Metal** as primary graphics API, but:
- OpenGL ES still works (deprecated but functional)
- Can add Metal backend later if needed
- Or use abstraction layer (like bgfx) that supports both

## Next Steps

1. ✅ Set up Assimp + OpenGL for Windows
2. ⚠️ Implement model loading with Assimp
3. ⚠️ Create OpenGL rendering context
4. ⚠️ Render agent model to texture
5. ⚠️ Composite with existing GDI+ rendering
6. ⚠️ Test on Windows
7. ⚠️ Later: Add Linux build configuration
8. ⚠️ Later: Add Android build configuration






