# Elite Beat Agents Analysis Summary

## Current Status
- ✅ **Video Analysis Setup**: Created analysis tools in `tools/` directory
- ✅ **Song Data**: Added 4 Normal difficulty songs with BPM data
- ✅ **Game Updates**: Integrated song switching system (1-4 keys)
- ⚠️ **Approach Ring Timing**: Needs refinement (current values too high)
- ✅ **Full Playthrough Captured**: 1h42m Cruisin' difficulty walkthrough ready for analysis
- ✅ **Chapter Extraction Complete**: All 17 songs split into individual clips
- ✅ **Analysis Scripts Ready**: Batch processing tools ready for overnight run

## Difficulty Names & Agent Correspondence
- **Insane** = Hard ROCK! - Elite Beat Divas
- **Hard** = Sweatin' - Agent Chieftain
- **Normal** = Cruisin' - Agent J
- **Easy** = Breezin' - Agent Spin

## Song Data (Normal Difficulty)

| Song | BPM | Beat Duration | Estimated Preempt |
|------|-----|---------------|-------------------|
| Walkie Talkie Man | 108.0 | 555.6ms | ~1.0-1.2s |
| I Was Born to Love You | 120.0 | 500.0ms | ~0.9-1.1s |
| Sk8er Boi | 140.0 | 428.6ms | ~0.8-1.0s |
| Makes No Difference | 130.0 | 461.5ms | ~0.9-1.1s |

## What We Learned

### November 18, 2025 - Walkie Talkie Man Analysis (85.4% Complete)
- **Progress**: 17,112 / 20,041 frames analyzed (285.2 seconds of video)
- **Ring Measurements**: 2,854 samples collected
- **Note Hits Detected**: 216 (estimated ~252 total for full song)
- **Unique Positions**: 1,219 (diverse note placement confirmed)
- **BPM Estimate**: ~85.1 from note intervals (vs 108.0 chart BPM - discrepancy noted)
- **Note Density**: 0.76 notes/second, 45.4 notes/minute
- **Key Finding**: All rings detected at constant 119px radius (maximum size)
  - Suggests detection catching rings at max size only
  - Shrinking behavior may be too fast for 10 samples/sec sampling rate
  - Current APPROACH_PREEMPT_MS = 1150ms aligns with typical 1000-1500ms range

### Approach Ring Behavior
- **Current Issue**: Analysis showing 81+ seconds instead of expected 1-2 seconds
- **Likely Cause**: Circle detection algorithm needs tuning for EBA's specific visual style
- **Expected Behavior**: Rings should shrink from large to small over ~1-2 seconds
- **Nov 18 Update**: Rings detected at constant 119px - need higher sampling rate (30+ samples/sec) to capture shrinking

### BPM Scaling
- **Faster Songs**: Higher BPM = shorter beat duration = potentially faster slider speeds
- **osu! Confirmation**: In osu!, raising BPM automatically increases slider speed
- **EBA Hypothesis**: Likely follows same pattern - need to compare across all four difficulties (Breezin'/Easy, Cruisin'/Normal, Sweatin'/Hard, Hard ROCK!/Insane) to confirm
- **Current Implementation**: Your code already has `sliderMultiplier = 1.4f` which aligns with osu!-style behavior
- **Future Analysis**: Compare slider speeds across difficulty levels to determine if BPM directly affects slider velocity in EBA

### Visual Assets Needed
- **Backgrounds**: `bg1_m.png`, `bg2_m.png`, `bg3_m.png` for additional songs
- **Audio**: `.wav` files for the three new songs
- **Note**: Current `bg0_m.png` and `walkie_talkie_man.wav` work for first song

## Next Steps

### November 18, 2025 Session (Ready for Overnight Run)
- [x] Validate new 1h42m Cruisin' capture (`reference/eba_normal__fullplaythrough.mp4`)
- [x] Split per-song clips to `analysis_out/chapters/` via `tools/split_chapters.ps1` (all 17 songs extracted)
- [x] Created `tools/analyze_chapter.py` - full batch analysis script for all 17 songs
- [x] Created `tools/analyze_first_four.py` - focused analysis for first 4 songs (faster test)
- [x] Installed OpenCV dependencies (`opencv-python`, `numpy`)
- [ ] **READY**: Run analysis overnight (see `analysis_out/READY_FOR_OVERNIGHT_RUN.md`)
- [ ] Review analysis results and update timing values
- [ ] Extend analysis scripts to log life bar, phrase grades, sliders/spinners per clip
- [ ] **Future**: Add unlockable bonus stages (Survivor, ABC) when playthrough videos available

### Immediate (Next Session)
1. **Complete Walkie Talkie Man Analysis**: 
   - Finish remaining 14.6% (49 seconds) of video
   - Verify BPM discrepancy (85.1 vs 108.0) - may indicate tempo changes or analysis method limitations
   - Increase sampling rate to 30+ samples/sec to capture ring shrinking behavior

2. **Refine Approach Ring Analysis**: 
   - Tune circle detection parameters
   - Focus on ring shrinking sequences with higher sampling
   - Extract accurate preempt timing

3. **Add Missing Assets**:
   - Background images for songs 2-4
   - Audio files for songs 2-4

### Future Analysis
1. **Top Screen Capture**: For life bar drain/gain rates and "Beat/Elite Beat" thresholds
2. **Slider Speed Measurement**: Track ball movement speed vs BPM relationship across all four difficulties (Breezin'/Easy, Cruisin'/Normal, Sweatin'/Hard, Hard ROCK!/Insane) to confirm if BPM directly affects slider velocity (as in osu!)
3. **Combo System**: Analyze streak requirements and phrase evaluation
4. **Cross-Difficulty Comparison**: Compare timing windows, approach rates, and slider speeds across difficulty levels

## Current Game Features
- ✅ Song switching (1-4 keys)
- ✅ BPM-based timing calculations
- ✅ Approach ring system (needs timing calibration)
- ✅ Combo and health tracking
- ✅ Accessibility mode
- ✅ Fullscreen toggle

## Development Strategy
- **Prototype Focus**: Cruisin' Walkie Talkie Man (Agent J)
  - Perfect this one song as complete prototype
  - Calibrate all timing using analysis data
  - Add 3D agent animations (see `docs/3D_AGENT_ANIMATION_PLAN.md`)
  - Then expand to other Cruisin' songs and other difficulties

## Build Instructions
```bash
mkdir build
cd build
cmake .. -G "Visual Studio 16 2019" -A x64
cmake --build . --config Release
```

## Controls
- **1-4**: Switch between Normal difficulty songs
- **F11**: Toggle fullscreen
- **SPACE**: Play/Pause or note input (accessibility mode)
- **A**: Toggle accessibility mode
- **ESC**: Exit

## Notes
- Analysis tools are in `tools/` directory and won't affect game build
- Video analysis was interrupted but setup is complete for next session
- Game is fully functional with current song switching system

