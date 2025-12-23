# Analysis Tools Guide

## Overview

The analysis tools have been improved with better progress reporting, error handling, and batch processing capabilities.

## Tools

### analyze_chapter_improved.py

Enhanced version of the chapter analysis tool with:
- Progress bars and ETA calculations
- Comprehensive error handling
- Batch processing support
- JSON output with timestamps
- Summary statistics

### Usage

#### Single File Analysis

```bash
# Analyze a single video file
python tools/analyze_chapter_improved.py path/to/video.mp4

# Save results to JSON
python tools/analyze_chapter_improved.py path/to/video.mp4 -o results.json
```

#### Batch Analysis

```bash
# Analyze all videos in a directory
python tools/analyze_chapter_improved.py analysis_out/chapters/ -o analysis_results/

# This will:
# - Process all .mp4 files in the directory
# - Save individual analysis files (chapter_analysis.json)
# - Create a summary file (analysis_summary.json)
```

### Output Format

#### Individual Chapter Results

```json
{
  "video_file": "01_walkie_talkie_man.mp4",
  "video_path": "analysis_out/chapters/01_walkie_talkie_man.mp4",
  "analysis_timestamp": "2025-11-18T12:34:56",
  "duration_seconds": 330.5,
  "fps": 30.0,
  "total_frames": 9915,
  "estimated_bpm": 108.0,
  "approach_rings_detected": 52,
  "note_hit_times": [1.3, 1.5, 1.7, ...],
  "analysis_time_seconds": 45.2,
  "success": true
}
```

#### Summary Results

```json
{
  "analysis_timestamp": "2025-11-18T12:34:56",
  "total_chapters": 17,
  "chapters": [...],
  "summary": {
    "successful": 17,
    "failed": 0,
    "total_duration": 5610.5,
    "total_analysis_time": 768.3
  }
}
```

## Features

### Progress Reporting

- Real-time progress bars
- ETA calculations
- Frame-by-frame progress
- Time elapsed tracking

### Error Handling

- File existence checks
- Video validation
- Exception handling with context
- Graceful failure recovery

### Batch Processing

- Automatic file discovery
- Parallel processing ready (can be extended)
- Summary statistics
- Individual result files

## Integration with Existing Tools

The improved tool is designed to work alongside existing tools:

- `analyze_chapter.py` - Original analysis script
- `analyze_first_four.py` - Quick test script
- `split_chapters.ps1` - Video splitting script

## Future Improvements

- [ ] Parallel processing for batch analysis
- [ ] More detailed approach ring detection
- [ ] Life bar analysis
- [ ] Phrase grade detection
- [ ] Slider/spinner specific analysis
- [ ] BPM variation detection

## Example Workflow

```bash
# 1. Split full playthrough into chapters
powershell -ExecutionPolicy Bypass -File tools\split_chapters.ps1

# 2. Analyze all chapters
python tools/analyze_chapter_improved.py analysis_out/chapters/ -o analysis_out/results/

# 3. Review summary
cat analysis_out/results/analysis_summary.json
```

## Troubleshooting

### Common Issues

1. **"File not found"**
   - Check file paths are correct
   - Ensure video files exist
   - Verify file permissions

2. **"Cannot open video file"**
   - Check video file format (should be .mp4)
   - Verify OpenCV can read the file
   - Check file isn't corrupted

3. **"No video files found"**
   - Verify directory path
   - Check file extensions (.mp4)
   - Ensure files aren't hidden

### Error Messages

All errors are logged with:
- Error type
- Context information
- File/line information (where applicable)

Check the console output for detailed error messages.

---

**For more information**, see the source code in `tools/analyze_chapter_improved.py`.


