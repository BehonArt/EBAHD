# Configurable Timing System Implementation

**Date**: 2025-01-20  
**Status**: ✅ Complete

---

## 🎯 OVERVIEW

Implemented a configurable timing system based on osu!'s formulas, allowing dynamic adjustment of:
- **Approach Rate (AR)**: Controls how long approach rings are visible
- **Overall Difficulty (OD)**: Controls timing windows for judgements (300/100/50/X)

The system uses osu!'s two-piece linear difficulty range function, but can be tuned with EBA-specific values based on video analysis.

---

## 📁 NEW FILES

### 1. `src/utils/DifficultyCalculations.h/cpp`
- **Purpose**: Core timing calculations
- **Key Functions**:
  - `CalculatePreemptTime(approachRate)`: Calculates approach ring preempt time from AR
  - `CalculateTimingWindows(overallDifficulty)`: Calculates judgement timing windows from OD
  - `DifficultyRange()`: Two-piece linear function (from osu!)
- **Configuration**: `TimingConfig` structure allows tuning all timing values

### 2. `src/utils/Easing.h/cpp`
- **Purpose**: Smooth animation curves for approach rings
- **Key Functions**:
  - `ApplyEasing(type, time)`: Applies easing function to time value (0.0-1.0)
  - `Lerp(start, end, time, easing)`: Interpolates with easing
- **Easing Types**: OutQuad (default), InQuad, OutCubic, OutSine, etc.
- **Ported from**: osu!framework `DefaultEasingFunction.cs`

---

## 🔧 UPDATED FILES

### 1. `src/graphics/Renderer.cpp`
**Changes**:
- ✅ Uses `Difficulty::CalculatePreemptTime()` instead of fixed `APPROACH_PREEMPT_MS`
- ✅ Applies `Easing::OutQuad` to approach ring shrinking for smooth animation
- ✅ **NEW**: Debug visualization for approach rings (F2 key)
  - Red boxes around expected ring positions
  - Green dots at note centers
  - Yellow circle outlines at ring positions
- ✅ **NEW**: Coordinate logging (when debug mode enabled)

**Key Code**:
```cpp
// Get AR from chart difficulty
double approachRate = chart.difficulties[0].approachRate;
double preemptTimeMs = Difficulty::CalculatePreemptTime(approachRate);

// Apply easing for smooth animation
double easedT = Easing::ApplyEasing(Easing::OutQuad, t);
float ringScale = 1.0f + (float)easedT * 0.6f;
```

### 2. `src/gameplay/GameplayManager.cpp`
**Changes**:
- ✅ Uses `Difficulty::CalculateTimingWindows()` instead of fixed `JUDGE_*_MS` constants
- ✅ Dynamic timing windows based on chart's OD value
- ✅ Auto-miss uses configurable miss window

**Key Code**:
```cpp
// Get OD from chart difficulty
double overallDifficulty = chart.difficulties[0].overallDifficulty;
Difficulty::TimingWindows windows = Difficulty::CalculateTimingWindows(overallDifficulty);

// Use dynamic windows for judging
if (bestAbsDt <= windows.perfect300) j = Judgement::HIT300;
else if (bestAbsDt <= windows.good100) j = Judgement::HIT100;
```

### 3. `src/core/Constants.h`
**Changes**:
- ✅ Added deprecation comments for old timing constants
- ✅ Kept constants as fallbacks for backwards compatibility

### 4. `src/input/InputManager.cpp`
**Changes**:
- ✅ Added F2 key binding to toggle approach ring debug visualization

---

## 🎮 USAGE

### Default Behavior
- Charts with `approachRate` and `overallDifficulty` values will use those
- Defaults to AR=5.0, OD=5.0 if not specified
- Uses osu! formulas with osu! default values (starting point)

### Tuning for EBA
To match EBA's stricter timing, modify `EBA_CONFIG` in `DifficultyCalculations.cpp`:

```cpp
// Example: Stricter timing windows (smaller = harder)
TimingConfig EBA_CONFIG;
EBA_CONFIG.perfect300Min = 40.0;  // Was 80.0 (osu!)
EBA_CONFIG.perfect300Mid = 35.0;  // Was 50.0
EBA_CONFIG.perfect300Max = 15.0;  // Was 20.0
// ... etc
```

### Debug Visualization
- **F9**: Toggle note debug boxes (existing)
- **F2**: Toggle approach ring debug visualization (NEW)
  - Shows red boxes, green dots, yellow outlines
  - Logs coordinates to console (once per second)

---

## 📊 FORMULAS

### Approach Rate (AR) → Preempt Time
```
AR 0:  1800ms (slowest)
AR 5:  1200ms (medium)
AR 10: 450ms  (fastest)
```

Uses two-piece linear function:
- AR < 5: Linear from 1200ms to 1800ms
- AR > 5: Linear from 1200ms to 450ms

### Overall Difficulty (OD) → Timing Windows
```
OD 0:  Perfect=80ms,  Good=140ms,  Okay=200ms
OD 5:  Perfect=50ms,  Good=100ms,  Okay=150ms
OD 10: Perfect=20ms,  Good=60ms,   Okay=100ms
```

Uses two-piece linear function for each window.

---

## 🔄 NEXT STEPS

1. **Tune EBA_CONFIG**: Adjust values based on video analysis
2. **Test with different AR/OD**: Verify behavior matches expectations
3. **Extract EBA timing**: Use `analyze_judgement_timing.py` to get real EBA values
4. **Iterate**: Fine-tune until it feels like original EBA

---

## ✅ COMPLETED TASKS

- [x] Create configurable timing system (DifficultyCalculations.h/cpp)
- [x] Port easing functions from osu!framework
- [x] Update Constants.h with deprecation comments
- [x] Update Renderer.cpp to use variable preempt time and easing
- [x] Update GameplayManager.cpp to use dynamic timing windows
- [x] Add debug visualization for approach rings
- [x] Add coordinate logging
- [x] Add debug mode toggle (F2 key)

---

**The system is ready to use! Tune `EBA_CONFIG` values based on analysis to match original game timing.**






