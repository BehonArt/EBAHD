# Agent J Model Setup

## Current Status

✅ **Model Files Ready**:
- `assets/models/agentj/agentj.fbx` - Rigged 3D model
- `assets/models/agentj/agentjmtz_diffuseOriginal.png` - Diffuse texture
- `assets/models/agentj/agentjmtz_normal.png` - Normal map texture

✅ **Code Structure Created**:
- `src/graphics/ModelLoader.h/cpp` - Model loading infrastructure
- `src/graphics/AgentModel.h/cpp` - Agent model management

## Next Steps

### 1. Choose 3D Rendering Library

**✅ DECISION: Assimp + OpenGL** (Cross-platform support)
- **Windows**: OpenGL works natively
- **Linux/Steam Deck**: Native OpenGL support
- **Android**: OpenGL ES (subset of OpenGL)
- **iOS**: OpenGL ES (or Metal via abstraction layer)
- **Assimp**: Cross-platform FBX/model loading
- **Future-proof**: Can add Vulkan backend later if needed

**Alternative Considered: DirectX 11**
- ❌ Windows-only (blocks Linux/Android/iOS)
- ✅ Better Windows performance
- ❌ Not suitable for cross-platform goals

**Why OpenGL over Vulkan?**
- OpenGL is simpler to implement initially
- Better mobile support (OpenGL ES)
- Can migrate to Vulkan later if performance needs it
- More mature tooling and documentation

### 2. Integrate Model Loading

Currently, `ModelLoader::LoadFromFile()` is a placeholder. Need to implement:

```cpp
// Option A: Using Assimp
#include <assimp/Importer.hpp>
#include <assimp/scene.h>
#include <assimp/postprocess.h>

// Option B: Using DirectX FBX SDK
#include <fbxsdk.h>
```

### 3. Set Up 3D Rendering Context

Since we're currently using GDI+ for 2D rendering, we need to:

1. **Create DirectX/OpenGL context** alongside GDI+
2. **Render 3D agent to texture** (render target)
3. **Composite 3D texture with 2D GDI+ rendering**

OR

1. **Switch to DirectX 11 for all rendering** (2D + 3D)
2. **Use Direct2D for 2D UI** (notes, UI elements)
3. **Use DirectX 11 for 3D models**

### 4. Animation System

Once model loads, need to:
- Extract skeleton from FBX
- Load animation clips (idle, beat, elite beat)
- Implement bone transformation system
- Sync animations to BPM

### 5. Integration with Gameplay

```cpp
// In GameplayManager or new AgentController:
AgentModel* g_agentJ = nullptr;

void InitializeAgent() {
    g_agentJ = new AgentModel();
    g_agentJ->Initialize(
        "assets/models/agentj/agentj.fbx",
        "assets/models/agentj/agentjmtz_diffuseOriginal.png",
        "assets/models/agentj/agentjmtz_normal.png"
    );
}

void UpdateAgent(float deltaTime, float bpm, int phraseOutcome) {
    if (g_agentJ) {
        g_agentJ->Update(deltaTime, bpm, phraseOutcome);
    }
}
```

## File Structure

```
src/graphics/
├── ModelLoader.h/cpp          ✅ Created (needs implementation)
├── AgentModel.h/cpp            ✅ Created (needs implementation)
├── ModelRenderer.h/cpp         ⚠️ TODO: 3D rendering
└── AnimationSystem.h/cpp       ⚠️ TODO: Animation playback
```

## Dependencies Needed

### ✅ For Assimp (Cross-platform model loading):
- Download Assimp from: https://github.com/assimp/assimp
- Or use vcpkg: `vcpkg install assimp`
- Add to CMakeLists.txt:
  ```cmake
  find_package(assimp REQUIRED)
  target_link_libraries(EliteBeatAgentsRemastered assimp::assimp)
  ```

### ✅ For OpenGL (Cross-platform 3D rendering):
- **Windows**: Usually included with graphics drivers
- **Linux**: `sudo apt-get install libgl1-mesa-dev` (or equivalent)
- **Android**: OpenGL ES (included in NDK)
- **iOS**: OpenGL ES (included in SDK)
- Add to CMakeLists.txt:
  ```cmake
  if(WIN32)
      # OpenGL is usually available, but may need to link
  elseif(UNIX AND NOT APPLE)
      find_package(OpenGL REQUIRED)
      target_link_libraries(EliteBeatAgentsRemastered OpenGL::GL)
  elseif(APPLE)
      find_package(OpenGL REQUIRED)
      target_link_libraries(EliteBeatAgentsRemastered OpenGL::GL)
  endif()
  ```

### Optional: GLAD (OpenGL loader)
- Generates OpenGL function loaders
- Handles differences between OpenGL versions
- https://glad.dav1d.de/

## Testing Plan

1. **Phase 1**: Load model and display static mesh
2. **Phase 2**: Apply textures (diffuse + normal)
3. **Phase 3**: Display skeleton bones (debug visualization)
4. **Phase 4**: Play idle animation
5. **Phase 5**: Trigger beat/elite beat animations
6. **Phase 6**: Sync to BPM

## Current Limitations

- ModelLoader is placeholder (returns nullptr)
- No 3D rendering context yet
- No animation system yet
- Need to decide on rendering library

## Recommendations

1. **Start with DirectX 11** - Best performance for Windows, native support
2. **Use Assimp for loading** - Easier than FBX SDK, supports many formats
3. **Render 3D to texture** - Composite with existing GDI+ rendering initially
4. **Later migrate to full DirectX** - Replace GDI+ with Direct2D + DirectX 11

