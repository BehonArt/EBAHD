#!/usr/bin/env python3
"""
Generate a complete chart JSON file from video analysis data.
Converts note hit times to chart format with reasonable position distribution.
"""

import json
import math
import sys
import os

# Chart dimensions (EBA uses 640x480)
CHART_WIDTH = 640
CHART_HEIGHT = 480
NOTE_RADIUS = 32

# Position generation patterns
def generate_position_pattern(index, total_notes):
    """Generate note positions using a variety of patterns for visual interest."""
    
    # Use different patterns based on note index to create variety
    pattern_type = (index // 20) % 4
    
    if pattern_type == 0:
        # Circular pattern around center
        angle = (index * 2 * math.pi / 30) % (2 * math.pi)
        radius = 80 + (index % 3) * 40
        x = CHART_WIDTH // 2 + int(radius * math.cos(angle))
        y = CHART_HEIGHT // 2 + int(radius * math.sin(angle))
        
    elif pattern_type == 1:
        # Grid pattern
        grid_size = 8
        col = index % grid_size
        row = (index // grid_size) % grid_size
        x = int((col + 1) * CHART_WIDTH / (grid_size + 1))
        y = int((row + 1) * CHART_HEIGHT / (grid_size + 1))
        
    elif pattern_type == 2:
        # Diagonal lines
        diagonal = index % 5
        progress = (index // 5) % 20
        if diagonal < 3:
            x = int(CHART_WIDTH * 0.2 + progress * CHART_WIDTH * 0.6 / 20)
            y = int(CHART_HEIGHT * 0.2 + diagonal * CHART_HEIGHT * 0.6 / 3)
        else:
            x = int(CHART_WIDTH * 0.8 - (progress - 10) * CHART_WIDTH * 0.6 / 20)
            y = int(CHART_HEIGHT * 0.2 + (diagonal - 2) * CHART_HEIGHT * 0.6 / 3)
            
    else:  # pattern_type == 3
        # Spiral pattern
        angle = index * 0.3
        radius = 30 + (index % 10) * 5
        x = CHART_WIDTH // 2 + int(radius * math.cos(angle))
        y = CHART_HEIGHT // 2 + int(radius * math.sin(angle))
    
    # Clamp to valid chart coordinates
    x = max(NOTE_RADIUS, min(CHART_WIDTH - NOTE_RADIUS, x))
    y = max(NOTE_RADIUS, min(CHART_HEIGHT - NOTE_RADIUS, y))
    
    return x, y

def generate_chart_from_analysis(analysis_file, output_file):
    """Generate a complete chart JSON from analysis data."""
    
    print(f"Loading analysis data from: {analysis_file}")
    with open(analysis_file, 'r', encoding='utf-8') as f:
        analysis = json.load(f)
    
    # Extract data
    note_hit_times = analysis.get('note_hit_times', [])
    estimated_bpm = analysis.get('estimated_bpm', 96.39)
    total_notes = len(note_hit_times)
    
    print(f"Found {total_notes} notes in analysis")
    print(f"BPM: {estimated_bpm}")
    
    # Create chart structure
    chart = {
        "title": "Walkie Talkie Man",
        "artist": "Steriogram",
        "creator": "EBA HD Remaster (Video Analysis)",
        "version": "Normal",
        "bpm": estimated_bpm,
        "beatmapID": 1,
        "previewTime": 0.0,
        "audioFile": "assets/music/walkie_talkie_man.wav",
        "backgroundFile": "assets/textures/backgrounds/bg0_m.png",
        "offset": 0.0,
        "stackLeniency": 0.7,
        "difficulties": [
            {
                "name": "Normal",
                "starRating": 2.5,
                "circleSize": 4.0,
                "approachRate": 5.0,
                "overallDifficulty": 5.0,
                "hpDrainRate": 4.0,
                "sliderMultiplier": 1.4,
                "sliderTickRate": 1.0
            }
        ],
        "notes": []
    }
    
    # Generate notes from hit times
    print("Generating notes...")
    for i, hit_time_sec in enumerate(note_hit_times):
        # Convert seconds to milliseconds
        hit_time_ms = int(hit_time_sec * 1000)
        
        # Generate position
        x, y = generate_position_pattern(i, total_notes)
        
        # Create note object
        note = {
            "time": hit_time_ms,
            "x": x,
            "y": y,
            "type": "circle",
            "hitsound": "normal"
        }
        
        chart["notes"].append(note)
    
    # Sort notes by time (should already be sorted, but just in case)
    chart["notes"].sort(key=lambda n: n["time"])
    
    # Write output
    print(f"Writing chart to: {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(chart, f, indent=2, ensure_ascii=False)
    
    print(f"[OK] Generated chart with {len(chart['notes'])} notes")
    print(f"   Time range: {chart['notes'][0]['time']}ms - {chart['notes'][-1]['time']}ms")
    print(f"   Duration: {chart['notes'][-1]['time'] / 1000.0:.1f} seconds")
    
    return chart

if __name__ == "__main__":
    # Fix Windows console encoding
    import sys
    if sys.platform == 'win32':
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    
    # Default paths
    analysis_file = "analysis_out/01_walkie_talkie_man_analysis.json"
    output_file = "assets/charts/eba_walkie_talkie_man_remastered.json"
    
    # Allow command line overrides
    if len(sys.argv) > 1:
        analysis_file = sys.argv[1]
    if len(sys.argv) > 2:
        output_file = sys.argv[2]
    
    # Check if analysis file exists
    if not os.path.exists(analysis_file):
        print(f"Error: Analysis file not found: {analysis_file}")
        sys.exit(1)
    
    # Create output directory if needed
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    # Generate chart
    try:
        chart = generate_chart_from_analysis(analysis_file, output_file)
        print("\n[SUCCESS] Chart generation complete!")
    except Exception as e:
        print(f"\n[ERROR] Error generating chart: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

