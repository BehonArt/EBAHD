# Gemini Pro 3 Architecture Recommendations

**Date**: 2025-01-20  
**Project**: Elite Beat Agents: Music LIVES!  
**Status**: ✅ Complete - Ready for Implementation

---

## 🎯 Executive Summary

Gemini Pro 3 provided comprehensive architectural guidance for the 5 most complex systems in the editor/gameplay implementation. All recommendations prioritize performance (60 FPS), memory efficiency, and maintainability.

---

## 1. 🛤️ Slider Path System Architecture

### **Decision: Cubic Bezier Curves with Arc Length Parameterization**

### Key Architectural Decisions

1. **Path Algorithm**: **Cubic Bezier Curves**
   - Industry standard for rhythm games (osu!, EBA-style)
   - Intuitive control points for map creators
   - Smooth C² continuity

2. **Storage Strategy**: **Pre-calculate & Cache Interpolated Points**
   - **Required for constant sliderball speed**
   - Calculate on load, not every frame
   - Store 100-200 interpolated points per slider

3. **Arc Length Parameterization**: **Critical for constant velocity**
   - Map time (linear) → distance (non-linear on curves)
   - Pre-calculate cumulative arc lengths
   - Look up position using arc length vector

### Data Structure

```cpp
struct SliderPath {
    std::vector<Vec2> curvePoints;    // 100-200 interpolated points (640x480 coords)
    std::vector<float> arcLengths;    // Cumulative distance to each point
    float totalLength = 0.0f;         // Total path length
};
```

### Sliderball Position Algorithm

1. **Calculate Desired Distance**: `D = (currentTime - noteStartTime) / sliderDuration * totalLength`
2. **Look Up Position**: Find index `i` where `arcLengths[i] <= D < arcLengths[i+1]`
3. **Linear Interpolate**: Between `curvePoints[i]` and `curvePoints[i+1]`

### Repeat Handling

```cpp
float repeatCycle = std::floor(progress);      // 0, 1, 2...
float localProgress = progress - repeatCycle;  // 0.0 to 1.0

// If repeat cycle is odd, reverse direction
if (std::fmod(repeatCycle, 2.0f) != 0.0f) {
    localProgress = 1.0f - localProgress;
}
```

### Path Rendering

- **Cache Render Data**: Generate vertex data on load, not every frame
- **Generate Quads**: Create quads for each segment (thick line rendering)
- **Calculate Perpendicular Vectors**: For quad width calculation

### Tick Calculation

- **Based on Distance**: `TickDistance = TotalPathLength / TotalTicks`
- **Iterate Along Arc Lengths**: Find positions where cumulative length equals tick intervals
- **Store Tick Positions**: Store (x, y) coordinates in `sliderTicks`

### Performance Requirements

- ✅ **Pre-calculate everything on load** (not at 60 FPS)
- ✅ **Work in float chart coordinates** (0.0-640.0, 0.0-480.0)
- ✅ **100-200 interpolated points** per slider (smooth enough)

---

## 2. 🔙 Undo/Redo System Design (Command Pattern)

### **Decision: Abstract Command with Delta State + Composite Pattern**

### Key Architectural Decisions

1. **Command Structure**: **Abstract base class with Execute()/Undo()**
   - Store minimal delta state (not full copies)
   - Memory efficient
   - Fast execution

2. **Memory Management**: **Smart Pointers (std::unique_ptr)**
   - Automatic cleanup
   - Delta state only (e.g., oldPos/newPos, not entire note)

3. **Compound Operations**: **Composite Command Pattern**
   - Group multiple commands together
   - Execute in order, undo in reverse

4. **History Management**: **Separate Undo/Redo Stacks**
   - New action clears redo stack
   - Limit history size (e.g., 100 commands)

### Command Structure

```cpp
class Command {
public:
    virtual ~Command() = default;
    virtual void Execute(EditorState& state) = 0;
    virtual void Undo(EditorState& state) = 0;
};

// Example: Move Note Command
class MoveNoteCommand : public Command {
private:
    size_t noteIndex;
    Vec2 oldPosition;
    Vec2 newPosition;
public:
    void Execute(EditorState& state) override {
        state.notes[noteIndex].x = newPosition.x;
        state.notes[noteIndex].y = newPosition.y;
    }
    void Undo(EditorState& state) override {
        state.notes[noteIndex].x = oldPosition.x;
        state.notes[noteIndex].y = oldPosition.y;
    }
};
```

### Compound Commands

```cpp
class CompoundCommand : public Command {
private:
    std::vector<std::unique_ptr<Command>> commands;
public:
    void AddCommand(std::unique_ptr<Command> cmd);
    void Execute(EditorState& state) override {
        for (const auto& cmd : commands) {
            cmd->Execute(state);
        }
    }
    void Undo(EditorState& state) override {
        // CRITICAL: Undo in reverse order
        for (auto it = commands.rbegin(); it != commands.rend(); ++it) {
            (*it)->Undo(state);
        }
    }
};
```

### Command Manager

```cpp
class CommandManager {
private:
    std::vector<std::unique_ptr<Command>> undoStack;
    std::vector<std::unique_ptr<Command>> redoStack;
    const size_t MAX_HISTORY = 100;
public:
    void ExecuteCommand(EditorState& state, std::unique_ptr<Command> cmd) {
        cmd->Execute(state);
        undoStack.push_back(std::move(cmd));
        redoStack.clear(); // New action clears redo
        
        // Trim oldest if limit exceeded
        if (undoStack.size() > MAX_HISTORY) {
            undoStack.erase(undoStack.begin());
        }
    }
};
```

---

## 3. 🌀 Spinner Rotation Tracking Algorithm

### **Decision: atan2() with Delta Angle Accumulation**

### Key Architectural Decisions

1. **Angle Calculation**: **atan2(dy, dx)**
   - Handles all four quadrants correctly
   - Returns signed angle in [-π, π]

2. **Rotation Tracking**: **Accumulate Delta Angle**
   - Calculate delta between frames
   - Handle wrap-around automatically

3. **Direction**: **Allow Both Directions**
   - Count absolute cumulative rotation
   - Direction changes only affect RPM calculation

### Angle Calculation

```cpp
float CalculateAngle(int centerX, int centerY, int mouseX, int mouseY) {
    float dx = (float)mouseX - centerX;
    float dy = (float)mouseY - centerY;
    return std::atan2(dy, dx); // Returns [-PI, PI]
}
```

### Rotation Tracking

```cpp
void UpdateSpinner(float currentAngle, float prevAngle, float& cumulativeRotation) {
    float delta = currentAngle - prevAngle;
    
    // Handle wrap-around (e.g., +PI to -PI)
    if (delta > PI) {
        delta -= 2 * PI;  // Clockwise wrap
    } else if (delta < -PI) {
        delta += 2 * PI;  // Counter-clockwise wrap
    }
    
    cumulativeRotation += delta;
}
```

### Full Rotation Detection

- Track `std::abs(cumulativeRotation)`
- When it exceeds `2π`, a rotation is complete
- Count absolute rotation regardless of direction

### Performance

- ✅ `atan2()` is highly efficient
- ✅ No performance concerns at 60 FPS

---

## 4. ⏱️ Hold Note Timing Window System

### **Decision: Symmetric Windows with Binary Hold Judgement**

### Key Architectural Decisions

1. **Press/Release Windows**: **Symmetric (Same as Circle Notes)**
   - PERFECT: ±50ms
   - GREAT: ±100ms
   - GOOD: ±150ms
   - MISS: >±150ms

2. **Scoring**: **Binary Hold Judgement**
   - Initial press gets points (300/100/50/MISS)
   - Full hold → bonus points at release
   - Partial hold → no bonus

3. **State Machine**: **Clean State Transitions**
   - UNJUDGED → ACTIVE → JUDGED
   - Handle early release (DROPPED state)

### State Machine

| State | Trigger | Outcome |
|-------|---------|---------|
| **UNJUDGED** | Press within window | → **ACTIVE** (Apply Press Judgement) |
| **UNJUDGED** | Press outside window | → **MISSED** (Apply MISS) |
| **ACTIVE** | Release OR duration expires | → **JUDGED** (Apply Release Judgement) |
| **ACTIVE** | Input UP detected | → **DROPPED** (Apply Penalty) |

### Scoring Logic

1. **Initial Press Judgement**: Apply timing judgement (300/100/50/MISS)
2. **Hold Tracking**: Monitor input throughout duration
3. **Release Judgement**: 
   - Full hold → bonus points (e.g., +100)
   - Early release → no bonus (keep press score)
   - Late release → no penalty (apply release judgement late)

### Early Release Handling

- If player releases before release window → **DROPPED** state
- Score: Keep initial press score, but no bonus points
- Most faithful approach: **No bonus if dropped early**

---

## 5. 🖱️ Multi-Select Box Algorithm

### **Decision: Spatial Position Only with Brute Force**

### Key Architectural Decisions

1. **Selection Criteria**: **Spatial Position (x, y) ONLY**
   - Ignore note time during box selection
   - Only notes with (x, y) inside box are selected

2. **Algorithm**: **Brute Force (Initial)**
   - For ≤1000 notes, O(N) is perfectly acceptable
   - Simple, no complex data structures needed
   - Can optimize later if needed (spatial hashing)

3. **Rectangle Representation**: **Normalized (minX, minY, maxX, maxY)**
   - Handles dragging from any corner
   - Easy point-in-rectangle checks

### Data Structure

```cpp
struct ChartRect {
    int minX;
    int minY;
    int maxX;
    int maxY;
};
```

### Point-in-Rectangle Check

```cpp
bool IsNoteInRect(const EditorNote& note, const ChartRect& rect) {
    return note.x >= rect.minX && note.x <= rect.maxX &&
           note.y >= rect.minY && note.y <= rect.maxY;
}
```

### Coordinate Conversion

1. **Store Screen Coords**: Mouse drag start/end in screen coordinates
2. **Convert to Chart Coords**: Use `ChartArea::ScreenToChart()` to get `ChartRect`
3. **Perform Check**: Use converted `ChartRect` with note's chart coordinates

### Multi-Select Logic

| Action | Result | UX Standard |
|--------|--------|-------------|
| **LMB Drag** | **REPLACE** selection | Standard |
| **Shift + LMB Drag** | **ADD** to selection | Standard |
| **Ctrl + LMB Drag** | **TOGGLE** selection | Standard |

### Performance

- ✅ Check every frame while dragging is fine for ≤1000 notes
- ✅ Can optimize by checking only on mouse release
- ✅ For ≥5000 notes, consider spatial partitioning (fixed grid or quadtree)

---

## 📋 Implementation Priority

### Phase 1: Core Slider System (Highest Priority)
1. Bezier curve path calculation
2. Arc length parameterization
3. Pre-calculation on note load
4. Sliderball position lookup
5. Basic path rendering

### Phase 2: Slider Polish
1. Repeat handling
2. Tick calculation
3. Repeat arrow rendering
4. Cached render data

### Phase 3: Editor Tools
1. Undo/Redo system (command pattern)
2. Multi-select box
3. Hold note gameplay
4. Spinner rotation tracking

### Phase 4: Advanced Features
1. Slider tool in editor
2. Spinner tool in editor
3. Hold tool in editor
4. Editor QOL improvements

---

## ✅ Key Takeaways

1. **Pre-calculation is KING**: All heavy math (paths, arc lengths, ticks) must happen on load, not at 60 FPS
2. **Arc Length Parameterization**: Essential for constant sliderball speed
3. **Delta State**: Store minimal data in undo/redo commands
4. **Brute Force is Fine**: For ≤1000 notes, simple O(N) algorithms are sufficient
5. **Smart Pointers**: Use `std::unique_ptr` for automatic memory management
6. **State Machines**: Clean state transitions for complex behaviors (hold notes)

---

**Status**: All architectural decisions documented and ready for implementation! 🚀


