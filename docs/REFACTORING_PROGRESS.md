# Code Refactoring Progress

## Goal
Extract systems from monolithic `main.cpp` (1442 lines) into modular, maintainable files focused on EBA recreation.

## Completed ✅

### Core Headers
- ✅ `src/core/Constants.h` - All game constants (window sizes, timing windows, etc.)
- ✅ `src/core/GameState.h` - Game state enumeration

### Gameplay Headers
- ✅ `src/gameplay/Chart.h` - Chart data structures (Note, ChartMetadata, ChartDifficulty, Chart, SongID)
- ✅ `src/gameplay/Judgement.h` - Judgement enumeration
- ✅ `src/gameplay/Storyboard.h` - Storyboard system structures

### Graphics Headers
- ✅ `src/graphics/ChartArea.h` - Chart area calculation and coordinate conversion
- ✅ `src/graphics/GraphicsAssets.h/cpp` - Graphics asset loading and management

### Audio System
- ✅ `src/audio/AudioSystem.h/cpp` - Audio playback (hitsounds, music)

### Input System
- ✅ `src/input/InputSystem.h` - Input types, actions, events, and accessibility settings

## In Progress 🔄

### Window Management
- [x] `src/core/Window.h/cpp` - Window creation, fullscreen toggle, message handling

### Input Manager
- [x] `src/input/InputManager.h/cpp` - Input event processing, touch/controller support

### Gameplay Manager
- [x] `src/gameplay/GameplayManager.h/cpp` - Chart loading, note judging, combo/health tracking
- [x] `src/gameplay/FeedbackSprite.h` - Feedback sprite structure

### Renderer
- [x] `src/graphics/Renderer.h/cpp` - Rendering logic (notes, feedback, UI)

## Remaining Work

### Systems to Extract
1. **Window System** - WindowProc, ToggleFullscreen, window creation
2. **Input Manager** - HandleMenuInput, HandleGameplayInput, ProcessInputEvent
3. **Gameplay Manager** - LoadChart, JudgeTapAtChart, ApplyJudgement, chart timing
4. **Renderer** - RenderGame function (957+ lines)
5. **Storyboard Manager** - InitializeStoryboardSystem, UpdateStoryboard, PlayStoryboard
6. **Feedback System** - FeedbackSprite, SpawnFeedback, SpawnComboBurst

### Cleanup
- Update `main.cpp` to use new modular systems
- Remove duplicate definitions
- Update includes throughout
- Update CMakeLists.txt with all new source files

## File Structure (Target)

```
src/
├── core/
│   ├── Constants.h
│   ├── GameState.h
│   └── Window.h/cpp
├── graphics/
│   ├── ChartArea.h
│   ├── GraphicsAssets.h/cpp
│   └── Renderer.h/cpp
├── audio/
│   └── AudioSystem.h/cpp
├── input/
│   ├── InputSystem.h
│   └── InputManager.h/cpp
├── gameplay/
│   ├── Chart.h
│   ├── Judgement.h
│   ├── Storyboard.h
│   └── GameplayManager.h/cpp
└── main.cpp (simplified entry point)
```

## Notes

- Focus on EBA recreation first (no osu!/Ouendan support yet)
- Maintain existing functionality during refactor
- Each system should be self-contained with clear interfaces
- Use forward declarations to minimize includes

---

**Status**: Phase 4 Complete - main.cpp updated to use all modular systems
**Next**: Test compilation, fix any remaining integration issues, then move to task #2 (JSON parsing improvements)

