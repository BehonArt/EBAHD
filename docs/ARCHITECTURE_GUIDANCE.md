# Architecture Guidance for Elite Beat Agents HD

## Project Context: Elite Beat Agents - "Music LIVES!"

### Current Phase: 1.0 - The Faithful Remake

**Goal**: Achieve parity with the original NDS game (Gameplay, Visuals, Audio, Campaign).

**Non-Goals (For Now)**:
- Custom generic story systems
- Editor tools
- External song loading

These are planned for Phase 2 but should not block Phase 1 development.

## Technical Stack & Status

### Engine
- **Custom C++ Game Engine**

### Rendering
- **OpenGL 1.1+ (Immediate Mode)** with stb_image
- **Status**: Conversion from GDI+ complete
- **Immediate Fixes Needed**:
  - Replace GL_LINE_LOOP approach rings with textured quads
  - Implement OpenGL text rendering (Texture Atlas)

### Audio
- FMOD/OpenAL integration pending (currently preparing high-res stems externally)

## Architecture Constraints (For Future Phase 2 Expansion)

While we are only building EBA right now, code must remain **Modular** to eventually support:

### Multi-Game Support
The engine will eventually host:
- **Osu! Tatakae! Ouendan 1**
- **Osu! Tatakae! Ouendan 2**

**Implication**: Avoid hardcoding "EBA" specific UI elements or terminology in core classes. Use `SkinManager` or `Theme` classes to define visual styles.

### Unicode Support
Future Japanese tracklists require **UTF-8 support** in the text renderer.

### Legacy Asset Support
The engine should process standard `.osz` or JSON beatmaps, but currently focuses on EBA-specific chart parsing.

## Immediate Action Items

1. **Rendering**: Fix invisible Approach Rings (Switch from primitives to textures)
2. **UI**: Restore Debug Console/Text visibility via OpenGL
3. **Gameplay**: Verify 60FPS loop and timing windows with the new OpenGL backend

## Future-Proofing Tips for Ouendan

### 1. Special Note Types

**Note**: All three games (EBA, Ouendan 1, Ouendan 2) use the same core mechanics - there is no "shake" mechanic. The differences are purely visual/UI skinning.

**Tip**: The current `NoteType::SPINNER` in the codebase is fine as-is. The visual representation (how the spinner looks) should be handled by the theme system, not by different input mechanics.

### 2. The "Kiai" vs. "Go-Go" Time (Visual Effects Only)

The mechanics are identical, but the visual effects are different:
- **Ouendan**: Fire/flames effects
- **EBA**: Disco/pop effects

**Tip**: Define these effects in a `Theme` config file rather than hardcoding `ShowDiscoBall()`.

### 3. UTF-8 Text Rendering

When implementing the OpenGL Text Renderer (to fix UI bug), make sure it supports **UTF-8 right now**.

**Why**: If you build a text system that only supports ASCII (English) now, you will have to rewrite the entire rendering subsystem when you try to import the Japanese songs from Ouendan.

## Implementation Notes

- Keep core gameplay logic game-agnostic
- Use configuration files for game-specific content (themes, UI text, assets)
- Abstract special note types early
- Plan for UTF-8 from the start

