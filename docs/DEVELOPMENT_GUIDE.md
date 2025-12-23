# Development Guide

## Table of Contents
1. [Project Structure](#project-structure)
2. [Code Architecture](#code-architecture)
3. [Adding New Songs](#adding-new-songs)
4. [Building the Project](#building-the-project)
5. [Development Workflow](#development-workflow)
6. [Testing](#testing)

## Project Structure

```
EBAHD/
├── src/                    # Source code
│   ├── main.cpp            # Entry point
│   ├── core/               # Core systems
│   │   ├── Constants.h     # Game constants
│   │   ├── GameState.h     # Game state enum
│   │   └── Window.h/cpp     # Window management
│   ├── graphics/           # Graphics systems
│   │   ├── ChartArea.h      # Chart coordinate system
│   │   ├── GraphicsAssets.h/cpp  # Image loading
│   │   └── Renderer.h/cpp  # Rendering logic
│   ├── audio/              # Audio system
│   │   └── AudioSystem.h/cpp
│   ├── input/              # Input system
│   │   ├── InputSystem.h   # Input types
│   │   └── InputManager.h/cpp
│   ├── gameplay/           # Gameplay systems
│   │   ├── Chart.h         # Chart data structures
│   │   ├── Judgement.h     # Judgement enum
│   │   ├── Storyboard.h    # Storyboard structures
│   │   ├── FeedbackSprite.h
│   │   ├── GameplayManager.h/cpp
│   │   └── ChartLoader.h/cpp  # JSON chart loading
│   └── utils/              # Utility classes
│       ├── MathUtils.h
│       ├── StringUtils.h
│       ├── FileUtils.h
│       └── Utils.h         # Convenience header
├── assets/                 # Game assets
│   ├── charts/             # Chart JSON files
│   ├── music/              # Audio files
│   └── textures/           # Image files
├── tools/                  # Development tools
│   ├── analyze_chapter.py  # Video analysis
│   └── split_chapters.ps1  # Video splitting
├── docs/                   # Documentation
├── build/                  # Build output (generated)
└── CMakeLists.txt          # Build configuration
```

## Code Architecture

### Modular Design

The project follows a modular architecture where each system is self-contained:

- **Core Systems**: Window management, constants, game state
- **Graphics Systems**: Rendering, assets, chart area calculations
- **Audio System**: Music and hitsound playback
- **Input System**: Keyboard, mouse, touch, accessibility
- **Gameplay Systems**: Chart loading, note judging, scoring
- **Utilities**: Common helper functions

### System Dependencies

```
main.cpp
├── Window (core)
├── GraphicsAssets (graphics)
├── Renderer (graphics)
│   ├── GraphicsAssets
│   ├── GameplayManager
│   └── ChartArea
├── AudioSystem (audio)
├── InputManager (input)
│   └── GameplayManager (callbacks)
└── GameplayManager (gameplay)
    ├── ChartLoader
    ├── AudioSystem
    └── GraphicsAssets
```

### Key Design Principles

1. **Separation of Concerns**: Each system handles one responsibility
2. **Static Classes**: Systems use static methods for global access
3. **Callback Pattern**: Systems communicate via callbacks (Input → Gameplay)
4. **Header-Only Utils**: Utility classes are header-only for performance

## Adding New Songs

### Step 1: Prepare Assets

1. **Audio File**: Place your `.wav` file in `assets/music/`
   - Example: `assets/music/my_song.wav`

2. **Background Image**: Place your background in `assets/textures/backgrounds/`
   - Example: `assets/textures/backgrounds/bg_my_song.png`
   - Recommended: 1920x1080 or 1280x720

### Step 2: Create Chart JSON File

Create a JSON file in `assets/charts/` following this format:

```json
{
  "title": "Song Title",
  "artist": "Artist Name",
  "creator": "Your Name",
  "version": "Normal",
  "bpm": 120,
  "beatmapID": 1,
  "previewTime": 0.0,
  "audioFile": "assets/music/my_song.wav",
  "backgroundFile": "assets/textures/backgrounds/bg_my_song.png",
  "offset": 0.0,
  "stackLeniency": 0.7,
  "difficulties": [
    {
      "name": "Normal",
      "starRating": 2.5,
      "circleSize": 4,
      "approachRate": 5,
      "overallDifficulty": 5,
      "hpDrainRate": 4,
      "sliderMultiplier": 1.4,
      "sliderTickRate": 1.0
    }
  ],
  "notes": [
    {
      "time": 13000,
      "x": 256,
      "y": 192,
      "type": "circle",
      "hitsound": "normal"
    },
    {
      "time": 15000,
      "x": 384,
      "y": 192,
      "type": "slider",
      "hitsound": "normal",
      "sliderType": "linear",
      "sliderDuration": 1000,
      "sliderRepeatCount": 1,
      "sliderVelocity": 1.0
    },
    {
      "time": 291000,
      "x": 256,
      "y": 192,
      "type": "spinner",
      "hitsound": "spinner",
      "duration": 5000,
      "rotation": 6.28
    }
  ]
}
```

### Step 3: Add Song to Code

1. **Add SongID enum** in `src/gameplay/GameplayManager.h`:
```cpp
enum class SongID {
    WALKIE_TALKIE_MAN,
    I_WAS_BORN_TO_LOVE_YOU,
    SK8ER_BOI,
    MAKES_NO_DIFFERENCE,
    MY_NEW_SONG,  // Add here
    COUNT
};
```

2. **Add song name** in `GameplayManager.cpp`:
```cpp
const std::vector<std::string> GameplayManager::s_songNames = {
    "Walkie Talkie Man",
    "I Was Born to Love You",
    "Sk8er Boi",
    "Makes No Difference",
    "My New Song",  // Add here
};
```

3. **Add BPM** in `GameplayManager.cpp`:
```cpp
const std::vector<float> GameplayManager::s_songBPMs = {
    108.0f,
    120.0f,
    140.0f,
    150.0f,
    130.0f,  // Add here
};
```

4. **Add chart path** in `GameplayManager::LoadChart()`:
```cpp
case SongID::MY_NEW_SONG:
    chartPath = "assets/charts/my_new_song.json";
    break;
```

5. **Add audio/background** in fallback section:
```cpp
case SongID::MY_NEW_SONG:
    s_currentChart.metadata.audioFile = "assets/music/my_song.wav";
    s_currentChart.metadata.backgroundFile = "assets/textures/backgrounds/bg_my_song.png";
    break;
```

### Step 4: Test

1. Build the project
2. Run the game
3. Use number keys (1-4, etc.) to switch songs
4. Verify the chart loads correctly

## Building the Project

### Prerequisites

- **CMake** 3.10 or higher
- **Visual Studio** 2019 or later (or compatible C++ compiler)
- **Windows SDK** (for Windows-specific APIs)

### Build Steps

1. **Create build directory**:
```powershell
mkdir build
cd build
```

2. **Configure with CMake**:
```powershell
cmake ..
```

3. **Build**:
```powershell
cmake --build . --config Release
```

Or open the generated `.sln` file in Visual Studio and build from there.

### Build Output

- Executable: `build/bin/Release/EliteBeatAgentsRemastered.exe`
- Debug build: `build/bin/Debug/EliteBeatAgentsRemastered.exe`

## Development Workflow

### Making Changes

1. **Edit source files** in `src/`
2. **Rebuild** the project
3. **Test** your changes
4. **Commit** when working

### Adding New Features

1. **Identify the system** (graphics, gameplay, input, etc.)
2. **Add to appropriate module** or create new module if needed
3. **Update CMakeLists.txt** if adding new source files
4. **Update documentation** if adding major features

### Code Style

- **Indentation**: 4 spaces (tabs for C++, spaces for Python)
- **Naming**: 
  - Classes: `PascalCase` (e.g., `GameplayManager`)
  - Functions: `PascalCase` (e.g., `LoadChart`)
  - Variables: `camelCase` (e.g., `currentTime`)
  - Constants: `UPPER_SNAKE_CASE` (e.g., `WINDOWED_WIDTH`)
- **Headers**: Use `#pragma once` instead of include guards

## Testing

### Manual Testing

1. **Run the game** and test basic functionality:
   - Window creation
   - Input handling
   - Chart loading
   - Note hitting
   - Audio playback

2. **Test different scenarios**:
   - Window resize
   - Fullscreen toggle
   - Different songs
   - Accessibility mode

### Debugging

- Use Visual Studio debugger
- Check console output for error messages
- Verify asset paths are correct
- Check JSON file format

### Common Issues

1. **Chart not loading**: Check JSON file path and format
2. **Audio not playing**: Verify audio file exists and format is supported
3. **Images not showing**: Check image file paths and formats
4. **Build errors**: Check CMakeLists.txt includes all new files

## Next Steps

- Add error handling and logging system
- Improve JSON parsing (consider using a library like nlohmann/json)
- Add unit tests
- Create chart editor tool
- Add more analysis tools for video processing

---

**For questions or issues**, check the other documentation files or review the code comments.


