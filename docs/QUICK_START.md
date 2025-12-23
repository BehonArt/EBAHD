# Quick Start Guide

## Getting Started

### 1. Build the Project

```powershell
# Create build directory
mkdir build
cd build

# Configure with CMake
cmake ..

# Build
cmake --build . --config Release
```

### 2. Run the Game

```powershell
# From build directory
.\bin\Release\EliteBeatAgentsRemastered.exe
```

Or double-click the executable in `build/bin/Release/`.

### 3. Controls

- **F11**: Toggle fullscreen
- **SPACE**: Toggle play/pause (or tap in accessibility mode)
- **A**: Toggle accessibility mode
- **G**: Toggle grid visibility
- **1-4**: Switch between songs
- **ESC**: Exit

## Adding Your First Song

### Quick Steps

1. **Place audio file**: `assets/music/my_song.wav`
2. **Place background**: `assets/textures/backgrounds/bg_my_song.png`
3. **Create chart JSON**: `assets/charts/my_song.json` (see format below)
4. **Add to code**: Update `GameplayManager.cpp` (see Development Guide)

### Minimal Chart JSON

```json
{
  "title": "My Song",
  "artist": "Artist Name",
  "bpm": 120,
  "audioFile": "assets/music/my_song.wav",
  "backgroundFile": "assets/textures/backgrounds/bg_my_song.png",
  "notes": [
    {
      "time": 1000,
      "x": 256,
      "y": 192,
      "type": "circle"
    }
  ]
}
```

## Common Tasks

### Test Chart Loading

1. Create a simple JSON chart file
2. Add song to `GameplayManager`
3. Build and run
4. Press number key to switch to your song

### Debug Issues

1. **Check console output** - Error messages appear in console
2. **Verify file paths** - Ensure all asset paths are correct
3. **Check JSON format** - Validate JSON syntax
4. **Test with existing song** - Compare with working chart

### Modify Gameplay

- **Timing windows**: Edit constants in `src/core/Constants.h`
- **Note rendering**: Edit `src/graphics/Renderer.cpp`
- **Judging logic**: Edit `src/gameplay/GameplayManager.cpp`

## Next Steps

- Read [Development Guide](DEVELOPMENT_GUIDE.md) for detailed instructions
- Read [Code Structure](CODE_STRUCTURE.md) to understand the architecture
- Check [Utilities Reference](UTILITIES_REFERENCE.md) for helper functions

---

**Need help?** Check the documentation files or review code comments.


