# GDI+ to OpenGL Migration Plan

## Decision: Migrate to OpenGL

**Reason**: GDI+ is fundamentally broken on Windows 11 build 26200 (Insider Preview). Even with proper Flush and double buffering, nothing renders.

**Benefits**:
- ✅ Cross-platform (Linux, Android, iOS)
- ✅ Needed for 3D agent models anyway
- ✅ Modern, well-supported
- ✅ Good performance for 60 FPS
- ✅ Can render 2D and 3D in same pipeline

## Migration Strategy

### Phase 1: Basic OpenGL Setup (Current)
- Set up OpenGL context
- Create basic 2D rendering system
- Replace GDI+ image loading with OpenGL textures
- Render background image
- Render UI text (using texture atlas or FreeType)

### Phase 2: Gameplay Rendering
- Render notes (circles, sprites)
- Render approach rings
- Render feedback effects
- Render combo/score UI

### Phase 3: 3D Integration
- Add 3D agent models (already planned)
- Render 3D in same OpenGL context
- Composite 2D UI over 3D

## Implementation Plan

### Step 1: OpenGL Context Creation
- Use WGL (Windows OpenGL) to create context
- Or use GLFW for cross-platform window management (future)

### Step 2: Texture Loading
- Replace GDI+ `Image` class with OpenGL texture loading
- Use stb_image or similar for image loading
- Create texture manager

### Step 3: 2D Rendering
- Create 2D sprite renderer
- Use orthographic projection
- Render quads with textures

### Step 4: Text Rendering
- Option A: Texture atlas with pre-rendered text
- Option B: FreeType for dynamic text rendering
- Start with Option A (simpler)

## File Structure

```
src/graphics/
├── opengl/
│   ├── OpenGLContext.h/cpp      (NEW - OpenGL context management)
│   ├── OpenGLRenderer.h/cpp     (NEW - 2D rendering)
│   ├── TextureLoader.h/cpp     (NEW - Image loading)
│   ├── Shader.h/cpp             (NEW - Shader management)
│   └── SpriteRenderer.h/cpp     (NEW - 2D sprite rendering)
├── Renderer.h/cpp               (MODIFY - Switch to OpenGL backend)
└── GraphicsAssets.h/cpp         (MODIFY - Load OpenGL textures)
```

## Dependencies

- **OpenGL**: Usually included with Windows
- **GLAD**: OpenGL loader (generates function pointers)
- **stb_image**: Image loading (header-only, easy to integrate)
- **GLM**: Math library (optional, but helpful)

## Timeline

- **Week 1**: OpenGL context + basic 2D rendering
- **Week 2**: Texture loading + background rendering
- **Week 3**: UI rendering + note rendering
- **Week 4**: Polish + performance optimization

## Backward Compatibility

- Keep GDI+ code commented/disabled for reference
- Can switch back if needed (though unlikely to work)
- Document what was tried






