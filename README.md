# Elite Beat Agents: Music LIVES!

A modern recreation of the classic Nintendo DS rhythm game, featuring enhanced graphics, improved audio, and expanded gameplay features.

## 🎵 Project Overview

Elite Beat Agents: Music LIVES! is a C++ game engine project that recreates the beloved Elite Beat Agents rhythm game with modern technology. The project features:

- **Modern Graphics**: GDI+ rendering with double buffering for smooth visuals
- **Enhanced Audio**: Integrated audio system with hitsounds and background music
- **osu!-Style Grid System**: Precise note placement with 4 resolution levels
- **Chart System**: JSON-based beatmap format for easy chart creation
- **Input System**: Mouse-based controls with precise timing
- **Gameplay Features**: Combo system, accuracy tracking, and statistics

## 🎯 Key Features

### ✅ Working Systems
- **Audio System**: Background music and hitsound playback
- **Chart Loading**: JSON-based chart format with full parsing
- **Visual Rendering**: Smooth graphics with double buffering
- **Input Handling**: Mouse-based input system for tapping and holding
- **Game Loop**: Stable 60 FPS gameplay loop with proper timing
- **Grid System**: osu!-style coordinate system (512x384 playfield)
- **Note System**: Approach circles, hit circles, and timing windows

### 🎮 Gameplay Features
- **Rhythm Gameplay**: Tap notes in time with the music
- **Timing Windows**: Perfect (300), Great (100), Good (50), Miss
- **Combo System**: Build combos for higher scores
- **Accuracy Tracking**: Real-time accuracy calculation
- **Statistics**: Score, combo, and performance tracking

## 🏗️ Project Structure

```
EliteBeatAgentsRemastered/
├── src/                          # Source code
│   ├── core/                     # Core engine systems
│   │   ├── GameEngine.h/cpp      # Main game engine
│   │   └── Window.h/cpp          # Window management
│   ├── input/                    # Input handling
│   │   └── InputManager.h/cpp    # Mouse and keyboard input
│   ├── audio/                    # Audio systems
│   │   └── HitsoundSystem.h/cpp  # Sound effects and hitsounds
│   ├── gameplay/                 # Gameplay logic
│   │   └── GameplayManager.h/cpp # Gameplay state and logic
│   ├── graphics/                 # Graphics and rendering
│   │   └── GridSystem.h/cpp      # osu!-style grid system
│   └── ui/                       # User interface
│       └── MenuSystem.h/cpp      # Menu and UI systems
├── build/                        # Build outputs
│   └── Release/                  # Release build
│       └── assets/               # Game assets (placed directly here)
│           ├── charts/           # Beatmap files (JSON)
│           ├── music/            # Audio tracks
│           ├── sounds/           # Sound effects
│           └── textures/         # Images and textures
└── docs/                         # Documentation
```

## 🎵 Chart Format

The project uses a JSON-based chart format compatible with osu! coordinates:

```json
{
  "metadata": {
    "title": "Walkie Talkie Man",
    "artist": "Steriogram",
    "bpm": 108,
    "difficulty": "Normal"
  },
  "notes": [
    {
      "time": 2000,
      "x": 256,
      "y": 192,
      "type": "normal",
      "hitsound": "normal"
    }
  ]
}
```

### Coordinate System
- **Playfield**: 512x384 pixels (4:3 aspect ratio)
- **Display**: 16:9 aspect ratio with 4:3 playfield centered
- **Grid Resolutions**: 4x3, 8x6, 16x12, 32x24

## 🚀 Getting Started

### Prerequisites
- **Windows 10/11**: Primary development platform
- **Visual Studio 2019/2022**: C++ development tools
- **CMake 3.15+**: Build system
- **Git**: Version control

### Building the Project

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd EliteBeatAgentsRemastered
   ```

2. **Create build directory**:
   ```bash
   mkdir build
   cd build
   ```

3. **Configure with CMake**:
   ```bash
   cmake .. -G "Visual Studio 16 2019" -A x64
   ```

4. **Build the project**:
   ```bash
   cmake --build . --config Release
   ```

5. **Place assets in build directory**:
   ```bash
   # Copy or place all game assets in:
   # build/Release/assets/
   # This includes:
   # - charts/ (JSON beatmap files)
   # - music/ (audio tracks)
   # - sounds/ (sound effects)
   # - textures/ (images and graphics)
   ```

6. **Run the game**:
   ```bash
   cd Release
   EliteBeatAgentsRemastered.exe
   ```

## 🎮 Controls

- **Mouse Click**: Tap notes
- **Mouse Hold**: Hold notes (future feature)
- **ESC**: Exit game
- **ENTER**: Start gameplay (when in menu)

## 🎵 Audio System

### Supported Formats
- **Background Music**: MP3, WAV
- **Hitsounds**: WAV
- **Audio Engine**: Windows multimedia (winmm)

### Audio Features
- **Background Music**: Seamless looping and timing
- **Hitsound Feedback**: Immediate audio response to note hits
- **Volume Control**: Master volume and individual sound control
- **HD Quality**: Enhanced audio processing

## 🎨 Graphics System

### Rendering Features
- **Double Buffering**: Smooth rendering without flickering
- **GDI+ Integration**: Modern graphics with anti-aliasing
- **Asset Loading**: PNG textures and backgrounds
- **Visual Effects**: Hit effects and animations

### Visual Assets
- **Backgrounds**: High-quality background images
- **Note Textures**: Hit circles and approach circles
- **Effect Textures**: Hit effects and visual feedback
- **UI Elements**: Menu and interface graphics

## 🔧 Development

### Code Style
- **C++17/20**: Modern C++ features
- **RAII**: Resource management
- **Smart Pointers**: Memory management
- **Consistent Naming**: camelCase for variables, PascalCase for classes

### Architecture
- **Modular Design**: Systems can be easily extended
- **Component-Based**: Reusable components
- **Event-Driven**: Callback-based input and rendering
- **Performance-Oriented**: Optimized for 60 FPS

## 🎯 Roadmap

### Phase 1: Core Systems ✅
- [x] Basic game engine
- [x] Audio system
- [x] Graphics rendering
- [x] Input handling
- [x] Chart loading

### Phase 2: Gameplay Features
- [ ] Advanced note types (hold, spinner)
- [ ] Multiple difficulty levels
- [ ] Campaign mode
- [ ] Menu system

### Phase 3: Enhanced Features
- [ ] Visual effects system
- [ ] Storyboard support
- [ ] Character animations
- [ ] Multiplayer support

### Phase 4: Polish
- [ ] UI improvements
- [ ] Accessibility features
- [ ] Performance optimization
- [ ] Mobile support

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is a fan recreation of Elite Beat Agents. All original game content belongs to Nintendo and iNiS.

## 🙏 Acknowledgments

- **Nintendo**: Original Elite Beat Agents game
- **iNiS**: Original game development
- **osu!**: Coordinate system inspiration
- **Community**: Testing and feedback

---

**Status**: ✅ **FULLY FUNCTIONAL** - Core systems working in new location
**Last Updated**: Current Session - Project moved to F:\EliteBeatAgentsRemastered
