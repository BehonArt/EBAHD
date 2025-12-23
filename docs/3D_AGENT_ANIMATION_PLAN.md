# 3D Agent Animation Integration Plan

## Prototype Focus: Cruisin' Walkie Talkie Man

**Strategy**: Perfect one song (Walkie Talkie Man on Cruisin'/Normal difficulty) as the complete prototype, then expand to other songs and difficulties.

---

## Phase 1: Foundation (Current State)

### 1.1 Gameplay Refinement
- ✅ Core rhythm gameplay working
- ✅ Approach ring system (needs timing calibration from analysis)
- ✅ Note hit detection and scoring
- ✅ Combo and health systems
- ⚠️ **TODO**: Calibrate timing windows using analysis data
- ⚠️ **TODO**: Perfect approach ring preempt timing for Walkie Talkie Man

### 1.2 Asset Pipeline
- ✅ Background images (`bg0_m.png`)
- ✅ Note textures and effects
- ✅ Audio system (music + hitsounds)
- ⚠️ **TODO**: Verify all Walkie Talkie Man assets are in place

---

## Phase 2: 3D Rendering Infrastructure

### 2.1 3D Engine Integration
**Decision Point**: Choose 3D rendering library
- **Option A**: DirectX 11/12 (Windows native, good performance)
- **Option B**: OpenGL (cross-platform, but Windows-focused project)
- **Option C**: Minimal 3D via GDI+ extensions (not recommended for 3D models)

**Recommendation**: DirectX 11 for Windows-native performance

### 2.2 Model Loading System
```cpp
// New files to add:
src/graphics/ModelLoader.h/cpp      // Load FBX/glTF models
src/graphics/ModelRenderer.h/cpp     // Render 3D models
src/graphics/AnimationSystem.h/cpp  // Handle skeletal animations
```

**Dependencies**:
- Assimp library for model loading (FBX, glTF support)
- Or: DirectXMesh/DirectXTex for native DirectX loading

### 2.3 Integration with Existing Storyboard System
Extend `StoryboardElementType` enum:
```cpp
enum class StoryboardElementType {
    IMAGE,
    VIDEO,
    TEXT,
    ANIMATION,
    TRANSITION,
    ANIMATED_3D_MODEL  // NEW
};
```

---

## Phase 3: Agent Model Setup (Walkie Talkie Man)

### 3.1 Model Preparation
- **Agent**: Agent J (Cruisin'/Normal difficulty)
- **Location**: Background of gameplay area (top screen equivalent)
- **Rigging Requirements**:
  - Basic skeleton (no facial bones needed)
  - Root bone for positioning
  - Spine chain (pelvis → chest → head)
  - Arms (shoulder → elbow → wrist)
  - Legs (hip → knee → ankle)

### 3.2 Model Integration
```cpp
struct AgentModel {
    std::string modelPath;           // Path to 3D model file
    std::string skeletonPath;        // Skeleton/rig data
    std::vector<AnimationClip> clips; // Dance animation clips
    float currentAnimationTime;
    int currentClipIndex;
    bool isVisible;
    float positionX, positionY;      // Screen position
    float scale;
};
```

### 3.3 Initial Placement
- Position Agent J in background area
- Start with idle/static pose
- Sync to music timeline

---

## Phase 4: Animation System

### 4.1 Animation Clip Structure
```cpp
struct AnimationClip {
    std::string name;                // "idle", "dance_beat", "dance_elite"
    float duration;                   // Duration in seconds
    std::vector<Keyframe> keyframes; // Bone transformations over time
    bool loops;
    float bpm;                       // BPM this animation is designed for
};
```

### 4.2 Animation Types for Walkie Talkie Man
1. **Idle Animation**: Subtle swaying/micro-movements
2. **Beat Animation**: Triggered on "Beat!" phrase outcomes
3. **Elite Beat Animation**: Triggered on "Elite Beat!" phrase outcomes
4. **Transition Animations**: Between states

### 4.3 Animation Triggering
```cpp
// In gameplay update loop:
void UpdateAgentAnimation(float chartTime, PhraseOutcome outcome) {
    if (outcome == PhraseOutcome::ELITE_BEAT) {
        PlayAgentAnimation("dance_elite", chartTime);
    } else if (outcome == PhraseOutcome::BEAT) {
        PlayAgentAnimation("dance_beat", chartTime);
    } else {
        PlayAgentAnimation("idle", chartTime);
    }
}
```

---

## Phase 5: AI Motion Capture/Replication

### 5.1 Motion Extraction from Original Game
**Tools/Approaches**:
1. **MediaPipe Pose**: Extract 2D pose from original game footage
2. **OpenPose**: Alternative 2D pose estimation
3. **Video Analysis**: Frame-by-frame pose tracking from Walkie Talkie Man gameplay

### 5.2 2D to 3D Conversion
- Use inverse kinematics (IK) to convert 2D poses to 3D skeleton
- Map MediaPipe/OpenPose keypoints to agent skeleton bones
- Smooth transitions between keyframes

### 5.3 AI Motion Synthesis (Alternative/Future)
- **MotionGPT**: Generate dance motions from text prompts
- **MotionDiffusion**: AI-generated rhythm game animations
- **Training Data**: Use extracted motions from original game as training set

### 5.4 Animation Workflow
```
Original Game Footage
    ↓
MediaPipe/OpenPose (2D pose extraction)
    ↓
IK Solver (2D → 3D skeleton)
    ↓
Keyframe Generation
    ↓
Animation Clip Export (FBX/glTF)
    ↓
Import into Game
```

---

## Phase 6: BPM Synchronization

### 6.1 Animation Speed Scaling
```cpp
float CalculateAnimationSpeed(float songBPM, float animationBPM) {
    return songBPM / animationBPM;  // Scale factor
}

void UpdateAgentAnimation(float deltaTime, float currentBPM) {
    float speedScale = CalculateAnimationSpeed(currentBPM, agentAnimation.bpm);
    agentAnimation.currentTime += deltaTime * speedScale;
}
```

### 6.2 Walkie Talkie Man Specifics
- **Song BPM**: 108.0 (from analysis)
- **Animation Clips**: Designed for 108 BPM or made BPM-agnostic
- **Sync Points**: Align animation beats with music beats

---

## Phase 7: Integration with Existing Systems

### 7.1 Storyboard Integration
```cpp
// Add to StoryboardElement
struct StoryboardElement {
    // ... existing fields ...
    AgentModel* agentModel;  // Optional: 3D agent for this element
    bool showAgent;
};
```

### 7.2 Gameplay Integration
- Agent reacts to phrase outcomes
- Agent position/visibility controlled by storyboard
- Agent animations sync with music timeline

### 7.3 Rendering Pipeline
```cpp
void RenderGame(HDC hdc) {
    // Existing 2D rendering (GDI+)
    RenderBackground();
    RenderNotes();
    RenderUI();
    
    // NEW: 3D rendering (DirectX)
    if (g_agentModel && g_agentModel->isVisible) {
        RenderAgent3D(g_agentModel, g_currentChartTime);
    }
}
```

---

## Phase 8: Walkie Talkie Man Prototype Checklist

### 8.1 Core Gameplay ✅/⚠️
- [x] Note hit detection
- [x] Scoring system
- [x] Combo tracking
- [ ] **Calibrate timing windows** (from analysis data)
- [ ] **Perfect approach ring timing** (from analysis data)

### 8.2 Visual Assets
- [x] Background image
- [x] Note textures
- [x] Hit effects
- [ ] **Agent J 3D model** (rigged and imported)

### 8.3 Audio
- [x] Music playback
- [x] Hitsounds
- [ ] **Phrase outcome audio** ("Beat!", "Elite Beat!")

### 8.4 3D Agent System
- [ ] 3D rendering infrastructure
- [ ] Model loading system
- [ ] Agent J model in scene
- [ ] Idle animation
- [ ] Beat animation (from motion capture)
- [ ] Elite Beat animation (from motion capture)
- [ ] BPM synchronization
- [ ] Phrase outcome triggering

### 8.5 Polish
- [ ] Smooth animation transitions
- [ ] Agent positioning/lighting
- [ ] Performance optimization
- [ ] Visual effects integration (combo bursts, etc.)

---

## Phase 9: Expansion Strategy

### 9.1 After Walkie Talkie Man is Perfect
1. **Add more Cruisin' songs** (reuse Agent J, new animations per song)
2. **Add other difficulties**:
   - Breezin' (Easy) → Agent Spin
   - Sweatin' (Hard) → Agent Chieftain
   - Hard ROCK! (Insane) → Elite Beat Divas (3 agents)

### 9.2 Per-Song Customization
- Unique dance moves per song
- Song-specific agent positioning
- Difficulty-specific animation intensity

### 9.3 Agent-Specific Features
- **Agent J**: Standard animations
- **Agent Spin**: More energetic, faster movements
- **Agent Chieftain**: Powerful, dramatic movements
- **Elite Beat Divas**: Synchronized group choreography

---

## Technical Considerations

### Performance
- 3D rendering should not impact 60 FPS target
- Consider LOD (Level of Detail) for agent models
- Animation blending for smooth transitions

### Memory
- Load animations on-demand per song
- Cache frequently used animation clips
- Optimize model geometry

### Compatibility
- Ensure DirectX 11 support (Windows 10+)
- Fallback to 2D sprites if 3D unavailable
- Graceful degradation

---

## File Structure (Proposed)

```
src/
├── graphics/
│   ├── ModelLoader.h/cpp          (NEW)
│   ├── ModelRenderer.h/cpp         (NEW)
│   ├── AnimationSystem.h/cpp       (NEW)
│   └── GridSystem.h/cpp            (existing)
├── gameplay/
│   ├── GameplayManager.h/cpp       (existing)
│   └── AgentController.h/cpp       (NEW - agent animation logic)
└── main.cpp                        (existing - integrate 3D rendering)
```

---

## Next Steps (Immediate)

1. **Complete analysis calibration** - Use overnight analysis data to perfect timing
2. **Choose 3D library** - DirectX 11 vs OpenGL decision
3. **Set up model loading** - Integrate Assimp or DirectX loading
4. **Import Agent J model** - Get rigged model into project
5. **Create basic idle animation** - Manual keyframes or simple procedural
6. **Integrate with rendering** - Add 3D pass to existing render loop

---

**Status**: Planning phase
**Prototype Target**: Cruisin' Walkie Talkie Man
**Timeline**: TBD based on model availability and 3D library integration










