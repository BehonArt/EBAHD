# Timing & Formula Research Plan

**Date**: 2025-01-20  
**Goal**: Extract exact timing windows, formulas, and game mechanics from EBA decompilation

---

## 🎯 Why This Matters

Understanding the original game's exact formulas will:
1. **Improve remaster accuracy** - Match original game feel
2. **Enable ROM hacking** - Recreate exact timing behavior
3. **Debug issues** - Compare your implementation vs. original
4. **Preserve authenticity** - Maintain original game experience

---

## 🔍 Key Formulas to Research

### 1. Timing Windows ⭐ HIGHEST PRIORITY

**What to Find**:
- Exact timing thresholds for Perfect/Great/Good/Miss
- Whether windows are symmetric or asymmetric
- Frame-based vs. millisecond-based timing
- Difficulty scaling (do windows change per difficulty?)

**Where to Look**:
- Judgement/Scoring functions in decompiled code
- Constants defining timing thresholds
- Input handling code (when notes are checked)

**Expected Structure**:
```cpp
// Hypothetical timing constants
const int PERFECT_WINDOW_MS = 50;  // ±50ms for Perfect
const int GREAT_WINDOW_MS = 100;   // ±100ms for Great
const int GOOD_WINDOW_MS = 150;    // ±150ms for Good
// Outside these = Miss
```

**Your Current Values** (from codebase):
- Need to check what you're using vs. what original uses

### 2. Approach Circle Timing

**What to Find**:
- How long before hit time does circle appear?
- Does preempt time scale with BPM?
- Is it constant or variable?
- Does difficulty affect approach time?

**Where to Look**:
- Note spawning/rendering code
- Approach circle animation code
- BPM calculation functions

**Expected Formula**:
```cpp
// Hypothetical approach timing
float approachTime = baseApproachTime;
if (bpm > 120) {
    approachTime *= (120.0f / bpm);  // Faster songs = shorter approach
}
```

**Your Current Issue** (from analysis):
- Analysis showing 81+ seconds instead of expected 1-2 seconds
- This suggests formula mismatch!

### 3. Score Calculation

**What to Find**:
- Base score per note
- Combo multiplier formula
- Perfect vs. Great vs. Good score differences
- Maximum possible score

**Where to Look**:
- Scoring functions
- Combo calculation code
- Score display/update code

**Expected Structure**:
```cpp
// Hypothetical scoring
int baseScore = 300;  // Perfect
if (judgement == GREAT) baseScore = 100;
if (judgement == GOOD) baseScore = 50;

int finalScore = baseScore * comboMultiplier;
```

### 4. Combo System

**What to Find**:
- How combo increments
- Combo break conditions
- Visual combo display timing
- Combo multiplier thresholds

**Where to Look**:
- Combo tracking code
- Miss handling (combo break)
- UI update code

### 5. Health/HP System

**What to Find**:
- HP drain rate per difficulty
- HP gain on hit (if any)
- HP loss on miss
- Game over threshold

**Where to Look**:
- HP update functions
- Difficulty settings
- Game over conditions

### 6. Note Spawning & Timing

**What to Find**:
- When notes spawn relative to hit time
- Spawn offset calculation
- Note lifetime management
- Cleanup timing

**Where to Look**:
- Note creation/spawning code
- Game loop timing code
- Note removal/cleanup code

### 7. Slider/Spinner Mechanics

**What to Find**:
- Slider follow timing
- Tick spacing calculation
- Spinner rotation requirements
- Hold note timing

**Where to Look**:
- Slider update code
- Spinner rotation code
- Input tracking for holds

### 8. BPM & Timing Changes

**What to Find**:
- How BPM changes are handled
- Timing offset calculations
- Audio sync compensation
- Frame rate independence

**Where to Look**:
- BPM calculation code
- Audio sync code
- Timing update functions

---

## 🛠️ Research Methodology

### Method 1: Decompilation Analysis

**Using `dsd` (DS Decompiler)**:

```bash
# Decompile EBA ROM
dsd-windows-x86_64.exe "reference/roms/Elite Beat Agents.nds" output/

# Search for timing-related code
grep -r "timing\|window\|judge\|score" output/
grep -r "50\|100\|150\|300" output/  # Common timing values
```

**What to Look For**:
- Constants with timing values
- Function names like `JudgeNote`, `CalculateScore`, `CheckTiming`
- Comparison operations (`if (diff < threshold)`)

### Method 2: Hex Pattern Search

**Search ROM for Known Values**:

```python
# tools/search_timing_values.py
import struct

def search_rom_for_timing_values(rom_path):
    """
    Search ROM for common timing values
    
    Look for:
    - 50 (Perfect window in ms)
    - 100 (Great window in ms)
    - 150 (Good window in ms)
    - 300 (Perfect score)
    - 100 (Great score)
    - 50 (Good score)
    """
    with open(rom_path, 'rb') as f:
        data = f.read()
    
    # Search for timing values as floats
    perfect_window = struct.pack('f', 50.0)
    great_window = struct.pack('f', 100.0)
    
    # Search for score values as integers
    perfect_score = struct.pack('I', 300)
    great_score = struct.pack('I', 100)
    
    # Find occurrences
    # ...
```

### Method 3: Comparative Testing

**Test in Emulator**:

1. **Frame-by-frame analysis**:
   - Record gameplay at exact frame rate
   - Measure timing windows by testing hit timing
   - Compare with your implementation

2. **Known song testing**:
   - Use songs with known BPM
   - Measure approach circle timing
   - Calculate formulas from measurements

3. **Difficulty comparison**:
   - Test same song on different difficulties
   - Compare timing windows
   - Identify scaling factors

### Method 4: Asset Analysis

**Extract and Analyze Data Files**:

- Chart data may contain timing information
- Config files may have timing constants
- Look for `.dat`, `.cfg`, `.ini` files in ROM

---

## 📊 Expected Findings

### Timing Windows (Hypothetical)

Based on rhythm game standards and your analysis:

```cpp
// Easy difficulty
const int EASY_PERFECT_MS = 60;   // ±60ms
const int EASY_GREAT_MS = 120;    // ±120ms
const int EASY_GOOD_MS = 180;     // ±180ms

// Normal difficulty
const int NORMAL_PERFECT_MS = 50;  // ±50ms
const int NORMAL_GREAT_MS = 100;   // ±100ms
const int NORMAL_GOOD_MS = 150;    // ±150ms

// Hard difficulty
const int HARD_PERFECT_MS = 40;   // ±40ms
const int HARD_GREAT_MS = 80;      // ±80ms
const int HARD_GOOD_MS = 120;      // ±120ms

// Insane difficulty
const int INSANE_PERFECT_MS = 30;  // ±30ms
const int INSANE_GREAT_MS = 60;    // ±60ms
const int INSANE_GOOD_MS = 90;     // ±90ms
```

### Approach Circle Timing

```cpp
// Base approach time (milliseconds)
const float BASE_APPROACH_TIME_MS = 1000.0f;

// BPM scaling
float approachTime = BASE_APPROACH_TIME_MS;
if (bpm > 0) {
    // Scale inversely with BPM
    approachTime = BASE_APPROACH_TIME_MS * (120.0f / bpm);
}

// Clamp to reasonable range
approachTime = clamp(approachTime, 500.0f, 2000.0f);
```

### Score Calculation

```cpp
// Base scores
const int SCORE_PERFECT = 300;
const int SCORE_GREAT = 100;
const int SCORE_GOOD = 50;
const int SCORE_MISS = 0;

// Combo multiplier (simplified)
int comboMultiplier = 1 + (combo / 10);  // +1 per 10 combo
comboMultiplier = min(comboMultiplier, 10);  // Cap at 10x

// Final score
int score = baseScore * comboMultiplier;
```

---

## 🔬 Research Tools

### 1. Decompilation Tools

**`dsd` (DS Decompiler)**:
- Decompile ARM code to C-like pseudocode
- Identify functions and data structures
- Find constants and formulas

**Usage**:
```bash
dsd-windows-x86_64.exe "Elite Beat Agents.nds" output/
```

### 2. Hex Editors

**HxD** (Free):
- Search for specific values
- View binary data
- Identify patterns

**010 Editor** (Paid, powerful):
- Template system for binary formats
- Scripting for pattern matching
- Advanced search

### 3. Emulator Tools

**DeSmuME** (with debugger):
- Frame advance
- Memory viewer
- Breakpoints
- Step through code execution

**No$GBA** (with debugger):
- Similar debugging features
- Good for DS development

### 4. Custom Analysis Scripts

**Create Python tools**:
```python
# tools/analyze_timing_code.py
# tools/search_constants.py
# tools/extract_formulas.py
```

---

## 📝 Documentation Template

### For Each Formula Found

```markdown
## [Formula Name]

**Location**: `[file/function name]` (line X)

**Original Code**:
```cpp
// Decompiled code snippet
```

**Formula**:
```
[Mathematical formula or pseudocode]
```

**Constants**:
- `CONSTANT_NAME = value` (description)

**Your Implementation**:
```cpp
// Your current code
```

**Differences**:
- [What's different and why it matters]

**Impact**:
- [How this affects gameplay]
```

---

## 🎯 Priority Research Order

### Phase 1: Critical Timing (Week 1)
1. **Timing Windows** - Perfect/Great/Good thresholds
2. **Approach Circle Timing** - Fix your current issue!
3. **Basic Score Calculation** - Understand scoring

### Phase 2: Gameplay Mechanics (Week 2)
4. **Combo System** - Multiplier calculations
5. **Note Spawning** - Timing and offsets
6. **HP System** - Drain rates

### Phase 3: Advanced Features (Week 3)
7. **Slider Mechanics** - Follow timing, ticks
8. **Spinner Mechanics** - Rotation requirements
9. **BPM Changes** - Handling tempo changes

---

## 🔄 Integration with Remaster

### Apply Findings to Your Code

**Example: Fix Approach Circle Timing**

```cpp
// Current (broken)
const float APPROACH_PREEMPT_MS = 1150.0f;  // Too long!

// After research (fixed)
const float BASE_APPROACH_TIME_MS = 1000.0f;
float approachTime = BASE_APPROACH_TIME_MS * (120.0f / chart.bpm);
approachTime = clamp(approachTime, 500.0f, 2000.0f);
```

### Update Your Constants

Create `src/core/GameConstants.h`:

```cpp
// Extracted from EBA decompilation
namespace EBAConstants {
    // Timing windows (milliseconds)
    const int PERFECT_WINDOW_MS = 50;
    const int GREAT_WINDOW_MS = 100;
    const int GOOD_WINDOW_MS = 150;
    
    // Approach circle
    const float BASE_APPROACH_TIME_MS = 1000.0f;
    const float MIN_APPROACH_TIME_MS = 500.0f;
    const float MAX_APPROACH_TIME_MS = 2000.0f;
    const float REFERENCE_BPM = 120.0f;
    
    // Scoring
    const int SCORE_PERFECT = 300;
    const int SCORE_GREAT = 100;
    const int SCORE_GOOD = 50;
    
    // Combo
    const int COMBO_MULTIPLIER_INTERVAL = 10;
    const int MAX_COMBO_MULTIPLIER = 10;
}
```

---

## 📚 Research Log Template

### Daily Research Log

```markdown
## [Date] - [Research Focus]

### What I Did
- [Action 1]
- [Action 2]

### What I Found
- [Finding 1]
- [Finding 2]

### Code Locations
- `[file]` - [description]
- `[function]` - [description]

### Formulas Discovered
```cpp
// Code snippet
```

### Questions/Next Steps
- [Question 1]
- [Next action]
```

---

## 🚀 Quick Start Guide

### Step 1: Decompile ROM
```bash
dsd-windows-x86_64.exe "reference/roms/Elite Beat Agents.nds" decompiled/
```

### Step 2: Search for Timing Code
```bash
# Search for common timing-related terms
grep -r "judge\|timing\|window\|score" decompiled/
```

### Step 3: Identify Key Functions
- Look for function names like:
  - `JudgeNote`, `CheckTiming`, `CalculateScore`
  - `SpawnNote`, `UpdateApproachCircle`
  - `UpdateCombo`, `UpdateHP`

### Step 4: Extract Constants
- Look for magic numbers (50, 100, 150, 300)
- Check if they're timing-related
- Document their usage

### Step 5: Test in Your Remaster
- Update your code with found values
- Test and compare with original
- Iterate until match!

---

## 💡 Pro Tips

1. **Start with known values**: You know BPMs, use those to find related code
2. **Compare multiple songs**: Patterns become clear across songs
3. **Use emulator debugging**: Step through code to see values
4. **Document everything**: You'll forget details later
5. **Test incrementally**: Change one value at a time, test, repeat

---

## 🎯 Success Metrics

### Research Complete When:
- [ ] All timing windows identified and documented
- [ ] Approach circle formula extracted and tested
- [ ] Score calculation understood
- [ ] Combo system documented
- [ ] Your remaster matches original timing behavior
- [ ] ROM hacking tools can use exact formulas

---

**This research will make your remaster more accurate AND enable ROM hacking!** 🎉

