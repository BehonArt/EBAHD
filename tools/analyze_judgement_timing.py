#!/usr/bin/env python3
"""
Enhanced video analysis tool to extract EBA timing windows by detecting
judgement graphics (300, 100, 50, X) and measuring their timing relative to note hits.
"""

import cv2
import numpy as np
import json
import sys
from pathlib import Path
from typing import List, Tuple, Optional
import time

# EBA Judgement Graphics Colors (approximate)
# 300: Red-orange star
# 100: Green star
# 50: Teal/green star
# X: Red X

def detect_judgement_300(frame: np.ndarray) -> List[Tuple[int, int]]:
    """Detect red-orange '300' star graphics"""
    # Convert to HSV for better color detection
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    # Red-orange range (adjust based on actual colors)
    # Red: 0-10, 160-180
    # Orange: 10-25
    lower_red = np.array([0, 100, 100])
    upper_red = np.array([25, 255, 255])
    
    mask = cv2.inRange(hsv, lower_red, upper_red)
    
    # Find contours
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Filter by size (stars should be reasonably sized)
    detections = []
    for contour in contours:
        area = cv2.contourArea(contour)
        if 500 < area < 50000:  # Reasonable size for judgement graphics
            M = cv2.moments(contour)
            if M["m00"] != 0:
                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])
                detections.append((cx, cy))
    
    return detections

def detect_judgement_100(frame: np.ndarray) -> List[Tuple[int, int]]:
    """Detect green '100' star graphics"""
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    # Green range
    lower_green = np.array([40, 100, 100])
    upper_green = np.array([80, 255, 255])
    
    mask = cv2.inRange(hsv, lower_green, upper_green)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    detections = []
    for contour in contours:
        area = cv2.contourArea(contour)
        if 500 < area < 50000:
            M = cv2.moments(contour)
            if M["m00"] != 0:
                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])
                detections.append((cx, cy))
    
    return detections

def detect_judgement_50(frame: np.ndarray) -> List[Tuple[int, int]]:
    """Detect teal '50' star graphics"""
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    # Teal/cyan range
    lower_teal = np.array([80, 100, 100])
    upper_teal = np.array([100, 255, 255])
    
    mask = cv2.inRange(hsv, lower_teal, upper_teal)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    detections = []
    for contour in contours:
        area = cv2.contourArea(contour)
        if 500 < area < 50000:
            M = cv2.moments(contour)
            if M["m00"] != 0:
                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])
                detections.append((cx, cy))
    
    return detections

def detect_judgement_x(frame: np.ndarray) -> List[Tuple[int, int]]:
    """Detect red 'X' miss graphics"""
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    # Red range (for X)
    lower_red = np.array([0, 100, 100])
    upper_red = np.array([10, 255, 255])
    lower_red2 = np.array([170, 100, 100])
    upper_red2 = np.array([180, 255, 255])
    
    mask1 = cv2.inRange(hsv, lower_red, upper_red)
    mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
    mask = cv2.bitwise_or(mask1, mask2)
    
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    detections = []
    for contour in contours:
        area = cv2.contourArea(contour)
        if 500 < area < 50000:
            M = cv2.moments(contour)
            if M["m00"] != 0:
                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])
                detections.append((cx, cy))
    
    return detections

def analyze_judgement_timing(video_path: str, note_hit_times: List[float]) -> dict:
    """Analyze video to extract timing windows from judgement graphics"""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return {"error": f"Failed to open video: {video_path}"}
    
    fps = cap.get(cv2.CAP_PROP_FPS) or 60.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    
    # Track judgements by type and timing
    judgements_300 = []  # (time_sec, offset_from_note_ms)
    judgements_100 = []
    judgements_50 = []
    judgements_x = []
    
    # For each note hit, look for judgements in a window around it
    search_window_ms = 500  # Look 500ms before and after each note
    
    print(f"Analyzing judgement timing...")
    print(f"  Video: {Path(video_path).name}")
    print(f"  FPS: {fps:.1f}")
    print(f"  Total notes: {len(note_hit_times)}")
    print(f"  Search window: ±{search_window_ms}ms per note")
    print()
    
    frame_idx = 0
    note_idx = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        time_sec = frame_idx / fps
        
        # Check if we're near any note hit time
        for note_time in note_hit_times:
            offset_ms = (time_sec - note_time) * 1000
            
            # Only process frames within search window
            if abs(offset_ms) <= search_window_ms:
                # Detect judgements
                detections_300 = detect_judgement_300(frame)
                detections_100 = detect_judgement_100(frame)
                detections_50 = detect_judgement_50(frame)
                detections_x = detect_judgement_x(frame)
                
                # Record detections with timing offset
                if detections_300:
                    judgements_300.append((time_sec, offset_ms, note_time))
                if detections_100:
                    judgements_100.append((time_sec, offset_ms, note_time))
                if detections_50:
                    judgements_50.append((time_sec, offset_ms, note_time))
                if detections_x:
                    judgements_x.append((time_sec, offset_ms, note_time))
        
        frame_idx += 1
        
        if frame_idx % (int(fps) * 10) == 0:  # Progress every 10 seconds
            progress = (frame_idx / total_frames) * 100
            print(f"  Progress: {progress:.1f}%", end='\r')
    
    cap.release()
    print(f"\n  Analysis complete!")
    
    # Analyze timing windows
    def extract_window(judgements: List[Tuple[float, float, float]]) -> dict:
        if not judgements:
            return {"count": 0, "min_offset": None, "max_offset": None, "mean_offset": None}
        
        offsets = [j[1] for j in judgements]
        return {
            "count": len(judgements),
            "min_offset_ms": min(offsets),
            "max_offset_ms": max(offsets),
            "mean_offset_ms": np.mean(offsets),
            "std_offset_ms": np.std(offsets)
        }
    
    result = {
        "video_path": video_path,
        "fps": fps,
        "total_frames": total_frames,
        "note_hit_times": note_hit_times,
        "judgements": {
            "300": extract_window(judgements_300),
            "100": extract_window(judgements_100),
            "50": extract_window(judgements_50),
            "x": extract_window(judgements_x)
        },
        "raw_detections": {
            "300": judgements_300,
            "100": judgements_100,
            "50": judgements_50,
            "x": judgements_x
        }
    }
    
    return result

def main():
    if len(sys.argv) < 2:
        print("Usage: python analyze_judgement_timing.py <video_file> [note_hit_times.json]")
        print("\nIf note_hit_times.json is not provided, will try to detect note hits from video.")
        sys.exit(1)
    
    video_path = sys.argv[1]
    
    # Try to load note hit times from analysis file
    note_hit_times = []
    if len(sys.argv) > 2:
        analysis_file = sys.argv[2]
        try:
            with open(analysis_file, 'r') as f:
                data = json.load(f)
                note_hit_times = data.get("note_hit_times", [])
                print(f"Loaded {len(note_hit_times)} note hit times from {analysis_file}")
        except Exception as e:
            print(f"Warning: Could not load note hit times: {e}")
            print("Will attempt to detect from video...")
    
    # If no note hit times, try to detect from video
    if not note_hit_times:
        print("Note: Need note hit times to analyze judgement timing.")
        print("Run analyze_chapter.py first to get note_hit_times, then use:")
        print(f"  python analyze_judgement_timing.py {video_path} analysis_out/XX_song_analysis.json")
        sys.exit(1)
    
    result = analyze_judgement_timing(video_path, note_hit_times)
    
    if "error" in result:
        print(f"Error: {result['error']}")
        sys.exit(1)
    
    # Save results
    output_file = f"analysis_out/{Path(video_path).stem}_judgement_timing.json"
    Path("analysis_out").mkdir(exist_ok=True)
    
    with open(output_file, 'w') as f:
        json.dump(result, f, indent=2)
    
    print(f"\nResults saved to: {output_file}")
    print("\nTiming Window Analysis:")
    print("=" * 60)
    
    for judgement_type in ["300", "100", "50", "x"]:
        data = result["judgements"][judgement_type]
        if data["count"] > 0:
            print(f"\n{judgement_type}:")
            print(f"  Detections: {data['count']}")
            print(f"  Offset range: {data['min_offset_ms']:.1f}ms to {data['max_offset_ms']:.1f}ms")
            print(f"  Mean offset: {data['mean_offset_ms']:.1f}ms")
            print(f"  Std dev: {data['std_offset_ms']:.1f}ms")
        else:
            print(f"\n{judgement_type}: No detections")
    
    print("\n" + "=" * 60)
    print("\nNote: These are preliminary results. Color detection may need tuning.")
    print("Review the raw_detections in the JSON file to verify accuracy.")

if __name__ == "__main__":
    main()






