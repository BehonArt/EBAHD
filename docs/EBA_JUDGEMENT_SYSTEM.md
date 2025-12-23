# Elite Beat Agents Judgement System

**Date**: 2025-01-20  
**Source**: User clarification from gameplay experience

---

## 🎯 JUDGEMENT TYPES

### Individual Note Judgements

| Judgement | Visual | osu! Equivalent | Timing Quality |
|-----------|--------|-----------------|----------------|
| **300** | Red-orange star with "300" | Great (Perfect) | Spot-on timing |
| **100** | Green star with "100" | Ok (Good) | Slightly off |
| **50** | Teal/green star with "50" | Meh (Okay) | Noticeably off |
| **X** | Red X | Miss | Too early/late or missed |

### Combo End Judgements

| Judgement | Condition | Meaning |
|-----------|-----------|---------|
| **Beat** | Last note = 100 | Last hit was Good, regardless of prior notes |
| **Beat 300** | Last note = 300, but at least one prior note was 100 or 50 | Last hit was Perfect, but combo wasn't flawless |
| **Elite Beat** | All notes in combo = 300 | Perfect combo (all Perfect hits) |

---

## 🔍 KEY INSIGHTS

### 1. EBA Uses Stricter Timing Than osu!

**User Observation**: "osu is MUCH more generous with its timing window for 300s"

This means:
- EBA's 300 window is **tighter** than osu!'s Great window (20-80ms)
- EBA's 100 window is likely **tighter** than osu!'s Ok window (60-140ms)
- EBA's 50 window may also be **tighter** than osu!'s Meh window (100-200ms)

### 2. Judgement Hierarchy

```
300 (Perfect) > 100 (Good) > 50 (Okay) > X (Miss)
```

This matches osu!'s structure but with different names and likely different timing windows.

### 3. Combo System

EBA tracks combo quality:
- **Elite Beat** = All 300s (flawless combo)
- **Beat 300** = Last 300, but some 100/50s in combo
- **Beat** = Last 100 (combo broken)

This is more nuanced than osu!'s simple combo counter.

---

## 📊 TIMING WINDOW ANALYSIS PLAN

### Goal
Extract actual timing windows from EBA gameplay videos by analyzing when each judgement appears.

### Method

1. **Detect Judgement Graphics**
   - Red-orange "300" star
   - Green "100" star
   - Teal "50" star
   - Red "X"

2. **Measure Timing**
   - When does each judgement appear relative to note hit time?
   - What's the time difference between 300 and 100?
   - What's the time difference between 100 and 50?
   - When does X appear (miss window)?

3. **Extract Windows**
   - 300 window: Time range where 300 appears
   - 100 window: Time range where 100 appears (outside 300)
   - 50 window: Time range where 50 appears (outside 100)
   - Miss window: Time range where X appears

### Expected Results

Based on user's observation that osu! is more generous:

| Judgement | osu! Window (OD=5) | EBA Window (Estimated) | Difference |
|-----------|-------------------|------------------------|------------|
| 300 | 50ms | **~30-40ms** (tighter) | -10-20ms |
| 100 | 100ms | **~70-80ms** (tighter) | -20-30ms |
| 50 | 150ms | **~100-120ms** (tighter) | -30-50ms |
| Miss | 400ms | **~300-350ms** (tighter?) | -50-100ms |

**Note**: These are estimates - need actual analysis to confirm.

---

## 🔧 IMPLEMENTATION STRATEGY

### Phase 1: Build Configurable System

Use osu! structure but make values easily adjustable:

```cpp
// src/utils/DifficultyCalculations.h
namespace Difficulty {
    struct TimingConfig {
        // EBA-specific naming
        double perfect300;  // 300 window (was "great" in osu!)
        double good100;    // 100 window (was "ok" in osu!)
        double okay50;     // 50 window (was "meh" in osu!)
        double missX;       // Miss window
        
        // AR preempt (may also differ from osu!)
        double preemptMin;
        double preemptMid;
        double preemptMax;
    };
    
    // Start with osu! values as placeholder
    extern TimingConfig EBA_CONFIG;
    
    // Will be updated based on analysis
}
```

### Phase 2: Enhanced Video Analysis

Create tool to detect and measure judgement graphics:

```python
# tools/analyze_judgement_timing.py
def detect_judgement_graphics(frame):
    # Detect red-orange "300" star
    # Detect green "100" star
    # Detect teal "50" star
    # Detect red "X"
    
def measure_timing_windows(video_path):
    # For each note hit:
    #   - Find when judgement appears
    #   - Measure time offset from note hit time
    #   - Categorize by judgement type
    #   - Extract timing windows
```

### Phase 3: Iterative Tuning

1. Extract initial values from video analysis
2. Test in gameplay
3. Adjust based on feel
4. Compare to original EBA
5. Fine-tune

---

## 📝 CURRENT EBAHD IMPLEMENTATION

### Current Constants
```cpp
// From Constants.h
constexpr int JUDGE_300_MS = 50;   // Perfect window
constexpr int JUDGE_100_MS = 100;  // Good window
constexpr int JUDGE_50_MS = 150;   // Okay window
```

### Comparison

| Judgement | Current EBAHD | osu! (OD=5) | EBA Target (Estimated) |
|-----------|---------------|-------------|------------------------|
| 300/Perfect | 50ms | 50ms | **30-40ms** (tighter) |
| 100/Good | 100ms | 100ms | **70-80ms** (tighter) |
| 50/Okay | 150ms | 150ms | **100-120ms** (tighter) |

**Current values match osu! OD=5, but EBA is likely stricter!**

---

## 🎯 RECOMMENDATION

### Immediate Actions

1. **Keep osu! structure** (two-piece linear, variable difficulty)
2. **Make values configurable** (easy to adjust)
3. **Start with tighter estimates** (30/70/100ms instead of 50/100/150ms)
4. **Enhance analysis tools** to extract actual timing from videos
5. **Iterate based on findings**

### Analysis Priority

1. **High**: Extract 300 window (most important - "spot-on timing")
2. **High**: Extract 100 window (good timing)
3. **Medium**: Extract 50 window (okay timing)
4. **Medium**: Extract miss window
5. **Low**: Extract preempt timing (already have 1000ms from analysis)

---

## 🔍 NEXT STEPS

1. ✅ **Document EBA judgement system** (this document)
2. ⏳ **Enhance video analysis** to detect judgement graphics
3. ⏳ **Extract timing windows** from gameplay videos
4. ⏳ **Implement configurable system** with EBA-specific values
5. ⏳ **Test and tune** based on findings

---

## 💡 KEY TAKEAWAY

**EBA timing is STRICTER than osu!**

- Use osu! for **structure** (proven system)
- Use EBA for **values** (authentic timing)
- Extract actual values from **analysis**
- Iterate based on **gameplay feel**

---

**This gives us the best approach: osu!'s proven architecture + EBA's authentic, stricter timing!** 🎮






