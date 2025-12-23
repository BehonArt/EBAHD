# Elite Beat Agents Timing Strategy

**Date**: 2025-01-20  
**Goal**: Match original EBA timing (stricter than osu!) while using osu! structure

---

## 🎯 STRATEGY

### Phase 1: Use osu! Structure (Now)
- ✅ Adopt the **two-piece linear function** concept
- ✅ Use osu! as a **reference architecture**
- ✅ Make values **easily configurable**

### Phase 2: Analyze EBA Timing (Ongoing)
- ✅ Extract timing data from video analysis
- ✅ Measure actual hit windows from gameplay
- ✅ Compare to osu! values

### Phase 3: Customize for EBA (Iterative)
- ✅ Adjust AR/OD ranges to match EBA feel
- ✅ Tighten timing windows to match original
- ✅ Fine-tune based on player feedback

---

## 📊 CURRENT SITUATION

### osu! Timing (More Generous)
- Great (300): 20-80ms window (50ms at OD=5)
- Ok (100): 60-140ms window (100ms at OD=5)
- Meh (50): 100-200ms window (150ms at OD=5)

### EBA Timing (Stricter - Confirmed)
**User Observation**: "osu is MUCH more generous with its timing window for 300s"

**EBA Judgement System**:
- **300** (Perfect): Red-orange star - spot-on timing (stricter than osu!)
- **100** (Good): Green star - slightly off
- **50** (Okay): Teal star - noticeably off
- **X** (Miss): Red X - too early/late or missed

**Estimated EBA Windows** (to be verified):
- 300: ~30-40ms (tighter than osu!'s 50ms)
- 100: ~70-80ms (tighter than osu!'s 100ms)
- 50: ~100-120ms (tighter than osu!'s 150ms)
- X: ~300-350ms (may be tighter than osu!'s 400ms)

---

## 🔧 IMPLEMENTATION APPROACH

### 1. Make Values Configurable

Instead of hardcoding osu! values, create a **configurable system**:

```cpp
// src/utils/DifficultyCalculations.h
namespace Difficulty {
    // Configurable ranges (can be adjusted per game)
    struct TimingConfig {
        // AR ranges
        double preemptMin;  // AR=10
        double preemptMid;  // AR=5
        double preemptMax;  // AR=0
        
        // OD ranges for Great (300)
        double greatMin;    // OD=0
        double greatMid;    // OD=5
        double greatMax;    // OD=10
        
        // OD ranges for Ok (100)
        double okMin;       // OD=0
        double okMid;       // OD=5
        double okMax;       // OD=10
        
        // OD ranges for Meh (50)
        double mehMin;      // OD=0
        double mehMid;      // OD=5
        double mehMax;      // OD=10
    };
    
    // Default: osu! values (starting point)
    constexpr TimingConfig OSU_CONFIG = {
        .preemptMin = 450.0,
        .preemptMid = 1200.0,
        .preemptMax = 1800.0,
        .greatMin = 80.0,
        .greatMid = 50.0,
        .greatMax = 20.0,
        .okMin = 140.0,
        .okMid = 100.0,
        .okMax = 60.0,
        .mehMin = 200.0,
        .mehMid = 150.0,
        .mehMax = 100.0
    };
    
    // EBA config (to be determined from analysis)
    extern TimingConfig EBA_CONFIG;  // Will be set based on analysis
    
    // Use configurable system
    double CalculatePreemptTime(double ar, const TimingConfig& config = EBA_CONFIG);
    TimingWindows CalculateTimingWindows(double od, const TimingConfig& config = EBA_CONFIG);
}
```

### 2. Start with osu! Values, Mark as Placeholder

```cpp
// src/utils/DifficultyCalculations.cpp
namespace Difficulty {
    // TODO: Tune these values based on EBA video analysis
    // Current values are from osu! (more generous) - will be tightened
    TimingConfig EBA_CONFIG = OSU_CONFIG;  // Start with osu!, adjust later
}
```

### 3. Analysis-Driven Tuning

As we analyze more songs, we can:
1. Extract timing data from video
2. Measure hit windows from gameplay
3. Adjust `EBA_CONFIG` values
4. Test and iterate

---

## 📈 ANALYSIS PLAN

### What to Extract from Video Analysis

1. **Approach Ring Timing**
   - How long before hit does ring appear?
   - How fast does it shrink?
   - Compare to osu! preempt times

2. **Hit Window Analysis**
   - From video: when do "Perfect" vs "Good" vs "OK" appear?
   - Measure time differences
   - Extract actual timing windows

3. **Difficulty Scaling**
   - Do different difficulties have different timing?
   - How does EBA scale difficulty?

### Tools Needed

1. **Enhanced Video Analysis**
   - Detect judgement text ("Perfect", "Good", "OK", "Miss")
   - Measure timing relative to note hit time
   - Extract timing window data

2. **Gameplay Testing**
   - Play songs and record hit timing
   - Measure actual windows
   - Compare to video analysis

---

## 🎮 RECOMMENDED APPROACH

### Step 1: Implement Structure (Now)
- ✅ Use osu! formulas as **template**
- ✅ Make values **configurable**
- ✅ Start with osu! values as **placeholder**
- ✅ Add comments: "TODO: Tune for EBA"

### Step 2: Initial Analysis (Short Term)
- ✅ Analyze existing video data for timing clues
- ✅ Look for judgement text timing
- ✅ Extract preliminary values

### Step 3: Iterative Tuning (Ongoing)
- ✅ Test with gameplay
- ✅ Adjust values based on feel
- ✅ Compare to original EBA
- ✅ Fine-tune per difficulty

---

## 💡 KEY INSIGHT

**Use osu! for STRUCTURE, not VALUES**

- ✅ **Structure**: Two-piece linear function (great concept)
- ✅ **Structure**: Variable AR/OD system (great concept)
- ✅ **Structure**: Easing functions (great concept)
- ❌ **Values**: osu! timing windows (too generous for EBA)
- ❌ **Values**: osu! preempt times (may need adjustment)

---

## 📝 EXAMPLE: Configurable System

```cpp
// Easy to adjust as we learn more
namespace Difficulty {
    // osu! values (reference)
    constexpr TimingConfig OSU_CONFIG = { /* ... */ };
    
    // EBA values (to be tuned)
    TimingConfig EBA_CONFIG = {
        // Start with osu! but mark for tuning
        .preemptMin = 450.0,   // TODO: Analyze EBA videos
        .preemptMid = 1200.0,  // TODO: May need adjustment
        .preemptMax = 1800.0,  // TODO: May need adjustment
        
        // Tighter windows (hypothesis - needs verification)
        .greatMin = 60.0,      // Tighter than osu! (80ms)
        .greatMid = 40.0,      // Tighter than osu! (50ms)
        .greatMax = 15.0,      // Tighter than osu! (20ms)
        
        // ... etc
    };
}
```

---

## ✅ RECOMMENDATION

**Yes, use osu! as starting point, then customize:**

1. ✅ **Implement now** with osu! structure + configurable values
2. ✅ **Mark clearly** that values are placeholders
3. ✅ **Analyze EBA** videos for actual timing data
4. ✅ **Iterate** based on findings
5. ✅ **Test** with gameplay to match original feel

**Benefits**:
- Get working system quickly
- Easy to adjust values later
- Clear separation: structure vs values
- Can A/B test osu! vs EBA values

---

## 🎯 NEXT STEPS

1. **Implement configurable system** (use osu! structure)
2. **Enhance video analysis** to extract timing windows
3. **Create tuning tool** to easily adjust values
4. **Test and iterate** based on EBA gameplay

---

**This approach gives us the best of both worlds: osu!'s proven structure + EBA's authentic timing!** 🎮

