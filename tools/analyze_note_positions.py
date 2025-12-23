#!/usr/bin/env python3
"""
Enhanced video analysis to extract note positions AND timing from gameplay video.
Uses approach ring detection to find note positions, and hit circle detection for timing.
"""

import cv2
import numpy as np
import json
import sys
from pathlib import Path
from typing import List, Tuple, Optional
import time

# Chart dimensions (EBA uses 640x480)
CHART_WIDTH = 640
CHART_HEIGHT = 480

def detect_approach_rings(frame: np.ndarray, prev_frame: Optional[np.ndarray] = None) -> List[Tuple[int, int, float]]:
    """
    Detect approach rings (circles) in the frame.
    Returns list of (x, y, radius) tuples.
    """
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Apply Gaussian blur to reduce noise
    blurred = cv2.GaussianBlur(gray, (9, 9), 2)
    
    # Use HoughCircles to detect circles (approach rings)
    circles = cv2.HoughCircles(
        blurred,
        cv2.HOUGH_GRADIENT,
        dp=1,
        minDist=50,
        param1=50,
        param2=30,
        minRadius=20,
        maxRadius=120
    )
    
    detections = []
    if circles is not None:
        circles = np.round(circles[0, :]).astype("int")
        for (x, y, r) in circles:
            detections.append((x, y, float(r)))
    
    return detections

def detect_hit_circles(frame: np.ndarray) -> List[Tuple[int, int]]:
    """
    Detect hit circles (smaller, filled circles) in the frame.
    These appear when notes are about to be hit.
    """
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Hit circles are smaller and more distinct
    circles = cv2.HoughCircles(
        gray,
        cv2.HOUGH_GRADIENT,
        dp=1,
        minDist=40,
        param1=50,
        param2=25,
        minRadius=15,
        maxRadius=50
    )
    
    detections = []
    if circles is not None:
        circles = np.round(circles[0, :]).astype("int")
        for (x, y, r) in circles:
            detections.append((x, y))
    
    return detections

def screen_to_chart_coords(screen_x: int, screen_y: int, screen_width: int, screen_height: int) -> Tuple[int, int]:
    """
    Convert screen coordinates to chart coordinates (640x480).
    Assumes 4:3 chart area centered in screen.
    """
    # Calculate 4:3 area
    screen_aspect = screen_width / screen_height
    target_aspect = 4.0 / 3.0
    
    if screen_aspect > target_aspect:
        # Screen is wider, fit height
        chart_height = screen_height
        chart_width = int(chart_height * target_aspect)
        offset_x = (screen_width - chart_width) // 2
        offset_y = 0
    else:
        # Screen is taller, fit width
        chart_width = screen_width
        chart_height = int(chart_width / target_aspect)
        offset_x = 0
        offset_y = (screen_height - chart_height) // 2
    
    # Convert to chart coordinates
    chart_x = int((screen_x - offset_x) * CHART_WIDTH / chart_width)
    chart_y = int((screen_y - offset_y) * CHART_HEIGHT / chart_height)
    
    # Clamp to valid range
    chart_x = max(0, min(CHART_WIDTH - 1, chart_x))
    chart_y = max(0, min(CHART_HEIGHT - 1, chart_y))
    
    return chart_x, chart_y

def analyze_video_for_notes(video_path: str, output_file: str):
    """
    Analyze video to extract note positions and timing.
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error: Could not open video: {video_path}")
        return
    
    fps = cap.get(cv2.CAP_PROP_FPS) or 60.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 1920)
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 1080)
    
    print(f"Analyzing video: {Path(video_path).name}")
    print(f"  FPS: {fps:.1f}")
    print(f"  Resolution: {width}x{height}")
    print(f"  Total frames: {total_frames}")
    print(f"  Duration: {total_frames/fps:.1f} seconds")
    
    # Track notes: (time_ms, chart_x, chart_y, radius)
    notes = []
    prev_frame = None
    
    # Track approach rings over time to find when they shrink to hit size
    ring_tracking = {}  # (x, y) -> list of (time, radius)
    
    frame_idx = 0
    last_progress = 0
    
    print("Processing frames...")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        time_sec = frame_idx / fps
        time_ms = int(time_sec * 1000)
        
        # Detect approach rings
        rings = detect_approach_rings(frame, prev_frame)
        
        # Track rings and detect when they shrink (note hit time)
        for x, y, radius in rings:
            # Convert to chart coordinates
            chart_x, chart_y = screen_to_chart_coords(x, y, width, height)
            
            # Track this ring
            key = (chart_x, chart_y)
            if key not in ring_tracking:
                ring_tracking[key] = []
            ring_tracking[key].append((time_ms, radius))
            
            # If ring is small (near hit size), this might be a note hit
            if radius < 35:  # Approaching hit size
                # Check if this ring was larger before (shrinking)
                if len(ring_tracking[key]) > 5:
                    prev_radius = ring_tracking[key][-5][1]
                    if prev_radius > radius + 10:  # Ring is shrinking
                        # This is likely a note hit
                        notes.append({
                            "time": time_ms,
                            "x": chart_x,
                            "y": chart_y,
                            "radius": radius
                        })
        
        # Also detect hit circles directly (when rings are gone)
        hit_circles = detect_hit_circles(frame)
        for x, y in hit_circles:
            chart_x, chart_y = screen_to_chart_coords(x, y, width, height)
            # Check if we already have a note near this position
            nearby = False
            for note in notes[-10:]:  # Check last 10 notes
                dist = ((note["x"] - chart_x)**2 + (note["y"] - chart_y)**2)**0.5
                if dist < 50:  # Within 50 pixels
                    nearby = True
                    break
            if not nearby:
                notes.append({
                    "time": time_ms,
                    "x": chart_x,
                    "y": chart_y,
                    "radius": 32  # Default note radius
                })
        
        prev_frame = frame
        frame_idx += 1
        
        # Progress update
        progress = int((frame_idx / total_frames) * 100)
        if progress != last_progress:
            print(f"  Progress: {progress}% ({len(notes)} notes detected)", end='\r')
            last_progress = progress
    
    cap.release()
    print(f"\n  Complete! Detected {len(notes)} notes")
    
    # Remove duplicates (notes at same position within 200ms)
    print("Removing duplicates...")
    unique_notes = []
    for note in notes:
        is_duplicate = False
        for existing in unique_notes:
            time_diff = abs(note["time"] - existing["time"])
            pos_diff = ((note["x"] - existing["x"])**2 + (note["y"] - existing["y"])**2)**0.5
            if time_diff < 200 and pos_diff < 50:
                is_duplicate = True
                break
        if not is_duplicate:
            unique_notes.append(note)
    
    print(f"  After deduplication: {len(unique_notes)} notes")
    
    # Sort by time
    unique_notes.sort(key=lambda n: n["time"])
    
    # Save results
    result = {
        "video_path": str(video_path),
        "fps": fps,
        "resolution": f"{width}x{height}",
        "total_frames": total_frames,
        "duration_sec": total_frames / fps,
        "notes": unique_notes,
        "note_count": len(unique_notes)
    }
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print(f"\nResults saved to: {output_file}")
    print(f"  Notes: {len(unique_notes)}")
    print(f"  Time range: {unique_notes[0]['time']}ms - {unique_notes[-1]['time']}ms")
    
    return result

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python analyze_note_positions.py <video_path> [output_file]")
        print("\nExample:")
        print('  python analyze_note_positions.py "C:\\Users\\behon\\Videos\\NVIDIA\\Desktop\\Desktop 2025.11.19 - 16.34.30.01.mp4"')
        sys.exit(1)
    
    video_path = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "analysis_out/note_positions_analysis.json"
    
    if not Path(video_path).exists():
        print(f"Error: Video file not found: {video_path}")
        sys.exit(1)
    
    # Create output directory
    Path(output_file).parent.mkdir(parents=True, exist_ok=True)
    
    analyze_video_for_notes(video_path, output_file)






