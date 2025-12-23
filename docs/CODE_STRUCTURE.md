# Code Structure Reference

## Overview

This document provides a detailed reference for understanding the codebase structure and how different systems interact.

## Core Systems

### Constants (`src/core/Constants.h`)

Central location for all game constants:
- Window dimensions (WINDOWED_WIDTH, FULLSCREEN_WIDTH, etc.)
- Timing constants (FIXED_TIME_STEP, etc.)
- Gameplay constants (hit windows, approach ring settings, etc.)

**Usage**: Include in any file that needs constants.

### GameState (`src/core/GameState.h`)

Enumeration of game states:
- `MENU` - Main menu
- `PLAYING` - Active gameplay
- `PAUSED` - Game paused
- `RESULT` - Results screen

**Usage**: Track current game state globally.

### Window (`src/core/Window.h/cpp`)

Window management:
- Window creation and destruction
- Fullscreen toggle (F11)
- Window sizing
- Handle retrieval

**Key Methods**:
- `SetHandle(HWND)` - Set window handle
- `Show(int)` - Show window
- `ToggleFullscreen()` - Toggle fullscreen mode
- `GetWidth()/GetHeight()` - Get current dimensions

## Graphics Systems

### ChartArea (`src/graphics/ChartArea.h`)

Chart coordinate system calculations:
- 4:3 aspect ratio playfield
- Screen-to-chart coordinate conversion
- Chart-to-screen coordinate conversion
- Dynamic positioning based on window size

**Key Methods**:
- `CalculatePosition(int width, int height)` - Recalculate for new window size
- `ScreenToChart(int sx, int sy, int& cx, int& cy)` - Convert screen to chart coords
- `ChartToScreen(int cx, int cy, int& sx, int& sy)` - Convert chart to screen coords

### GraphicsAssets (`src/graphics/GraphicsAssets.h/cpp`)

Image loading and management:
- Load images from files
- Store image pointers
- Initialize/shutdown graphics resources

**Key Methods**:
- `Initialize()` - Load all images
- `Shutdown()` - Clean up resources
- Static image pointers for each asset

### Renderer (`src/graphics/Renderer.h/cpp`)

All rendering logic:
- Background rendering
- Note rendering (circles, sliders, spinners)
- UI rendering (combo, health, feedback)
- Chart area visualization
- Storyboard rendering

**Key Methods**:
- `Render(HDC)` - Main render function
- `SetChartArea(ChartArea)` - Update chart area
- `ToggleGrid()` - Toggle grid visibility

## Audio System

### AudioSystem (`src/audio/AudioSystem.h/cpp`)

Audio playback:
- Music playback
- Hitsound playback
- Volume control

**Key Methods**:
- `PlayMusic(const std::string&)` - Play background music
- `PlayHitsound(HitSound)` - Play hitsound
- `SetMusicVolume(float)` - Set music volume (0.0-1.0)
- `SetHitsoundVolume(float)` - Set hitsound volume (0.0-1.0)

## Input System

### InputSystem (`src/input/InputSystem.h`)

Input type definitions:
- `InputAction` enum (TAP, HOLD, SPINNER, etc.)
- `InputEvent` structure
- `AccessibilitySettings` structure

### InputManager (`src/input/InputManager.h/cpp`)

Input processing:
- Keyboard input handling
- Mouse input handling
- Touch input handling
- Accessibility mode support
- Event queue management

**Key Methods**:
- `Initialize()` - Initialize input system
- `HandleKeyboardInput(WPARAM, bool)` - Process keyboard
- `HandleMouseInput(int, int, bool)` - Process mouse
- `ProcessEvents()` - Process queued events
- Callback registration for chart actions

**Callbacks**:
- `SetChartStartCallback()` - Called when chart should start
- `SetChartTapCallback(int, int)` - Called on tap (screen coordinates)
- `SetSongSwitchCallback(int)` - Called when switching songs
- `SetQuitCallback()` - Called on exit

## Gameplay Systems

### Chart (`src/gameplay/Chart.h`)

Chart data structures:
- `Note` - Individual note data
- `ChartMetadata` - Song metadata
- `ChartDifficulty` - Difficulty settings
- `Chart` - Complete chart data

**Note Types**:
- `CIRCLE` - Tap note
- `SLIDER` - Slider note
- `SPINNER` - Spinner note
- `HOLD` - Hold note

### Judgement (`src/gameplay/Judgement.h`)

Judgement types:
- `PERFECT` (300)
- `GREAT` (100)
- `GOOD` (50)
- `MISS`

### Storyboard (`src/gameplay/Storyboard.h`)

Storyboard/cutscene system:
- `StoryboardElement` - Individual element
- `Storyboard` - Complete storyboard
- Element types: IMAGE, VIDEO, TEXT, ANIMATION, TRANSITION

### FeedbackSprite (`src/gameplay/FeedbackSprite.h`)

Visual feedback for note hits:
- Position (chart coordinates)
- Expiry time
- Image pointer

### GameplayManager (`src/gameplay/GameplayManager.h/cpp`)

Core gameplay logic:
- Chart loading and management
- Note judging
- Combo tracking
- Health/score calculation
- Feedback sprite management

**Key Methods**:
- `Initialize()` - Initialize gameplay system
- `LoadChart(SongID)` - Load chart for song
- `StartChart()` - Start playing chart
- `Update(float deltaTime)` - Update gameplay
- `JudgeTapAtChart(int x, int y)` - Judge tap at chart coordinates
- `GetCurrentSong()` - Get current song ID
- `SetCurrentSong(SongID)` - Set current song

**Song Management**:
- `s_songNames` - Array of song names
- `s_songBPMs` - Array of song BPMs
- `SongID` enum - Song identifiers

### ChartLoader (`src/gameplay/ChartLoader.h/cpp`)

JSON chart loading:
- Load charts from JSON files
- Parse metadata, difficulties, notes
- Save charts to JSON
- Fallback to hardcoded data

**Key Methods**:
- `LoadFromFile(path, chart)` - Load chart from file
- `LoadFromString(json, chart)` - Load chart from JSON string
- `SaveToFile(path, chart)` - Save chart to file
- `ToString(chart)` - Convert chart to JSON string

## Utility Classes

### MathUtils (`src/utils/MathUtils.h`)

Mathematical operations:
- Clamp, Lerp, Distance calculations
- Point-in-shape checks
- Angle conversions
- Easing functions
- Range mapping

### StringUtils (`src/utils/StringUtils.h`)

String manipulation:
- Trim, case conversion
- Split, join operations
- Replace, contains checks
- Number conversion

### FileUtils (`src/utils/FileUtils.h`)

File operations:
- File/directory existence
- Path manipulation
- File I/O
- Directory creation

## Main Entry Point

### main.cpp

Application entry point:
- Window creation
- System initialization
- Game loop
- Message handling
- System shutdown

**Key Functions**:
- `WinMain()` - Windows entry point
- `WindowProc()` - Window message handler
- `UpdateGame()` - Game update logic
- `GameLoop()` - Main game loop

## Data Flow

### Input → Gameplay Flow

```
User Input (Keyboard/Mouse/Touch)
    ↓
InputManager::Handle*Input()
    ↓
Queue InputEvent
    ↓
InputManager::ProcessEvents()
    ↓
Callback to GameplayManager
    ↓
GameplayManager::JudgeTapAtChart()
    ↓
Update combo, score, health
    ↓
Create FeedbackSprite
```

### Rendering Flow

```
GameLoop()
    ↓
UpdateGame() (updates gameplay state)
    ↓
Renderer::Render(HDC)
    ↓
RenderBackground()
    ↓
RenderNotes() (from GameplayManager)
    ↓
RenderUI() (combo, health, feedback)
    ↓
Present to screen
```

### Chart Loading Flow

```
GameplayManager::LoadChart(SongID)
    ↓
ChartLoader::LoadFromFile(path)
    ↓
Parse JSON (metadata, difficulty, notes)
    ↓
Populate Chart structure
    ↓
GameplayManager stores chart
    ↓
Ready for gameplay
```

## Global State

### Current State Variables

- `g_currentState` - Current game state (GameState enum)
- `g_shouldQuit` - Quit flag
- `g_isRunning` - Game loop running flag
- `g_deltaTime` - Time since last frame
- `g_gdiplusToken` - GDI+ token for graphics

### System State

Each system maintains its own static state:
- `Window::s_hwnd` - Window handle
- `GameplayManager::s_currentChart` - Current chart
- `Renderer::s_chartArea` - Chart area
- `GraphicsAssets::s_img*` - Image pointers

## Extension Points

### Adding New Note Types

1. Add to `NoteType` enum in `Chart.h`
2. Add rendering logic in `Renderer::RenderNotes()`
3. Add judging logic in `GameplayManager::JudgeTapAtChart()`
4. Update `ChartLoader` to parse new type

### Adding New Input Methods

1. Add input handling in `InputManager`
2. Queue appropriate `InputEvent`
3. Process in `ProcessEvents()`
4. Call appropriate callback

### Adding New Rendering Features

1. Add rendering function in `Renderer`
2. Call from `Renderer::Render()`
3. Use `GraphicsAssets` for images
4. Use `ChartArea` for coordinate conversion

---

**For specific implementation details**, refer to the source code comments and headers.


