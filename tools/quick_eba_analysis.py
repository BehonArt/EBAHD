import json
import os
from dataclasses import dataclass
from typing import List, Tuple

import cv2
import numpy as np


@dataclass
class SongSegment:
    name: str
    start_sec: float
    end_sec: float
    bpm: float  # Estimated BPM for each song


def get_song_segments() -> List[SongSegment]:
    """Return the four Normal difficulty songs with estimated BPMs"""
    return [
        SongSegment("Walkie Talkie Man", 0.0, 2 * 60 + 43, 108.0),
        SongSegment("I Was Born to Love You", 2 * 60 + 44, 5 * 60 + 31, 120.0),
        SongSegment("Sk8er Boi", 5 * 60 + 44, 8 * 60 + 26, 140.0),
        SongSegment("Makes No Difference", 8 * 60 + 29, 11 * 60 + 15, 130.0),
    ]


def analyze_approach_ring_timing(cap: cv2.VideoCapture, fps: float, segment: SongSegment) -> dict:
    """Analyze approach ring timing for a song segment"""
    start_frame = int(segment.start_sec * fps)
    end_frame = int(segment.end_sec * fps)
    
    # Sample frames at regular intervals to track approach ring behavior
    sample_interval = max(1, int(fps // 5))  # 5 samples per second
    
    ring_data = []
    motion_data = []
    
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
    
    prev_frame = None
    for frame_idx in range(start_frame, end_frame, sample_interval):
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        if not ret:
            break
            
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        time_sec = frame_idx / fps
        
        # Simple circle detection for approach rings
        circles = cv2.HoughCircles(
            gray,
            cv2.HOUGH_GRADIENT,
            dp=1.2,
            minDist=50,
            param1=100,
            param2=25,
            minRadius=15,
            maxRadius=100,
        )
        
        if circles is not None:
            circles = np.uint16(np.around(circles[0]))
            if len(circles) > 0:
                # Find the largest circle (likely the approach ring)
                largest_circle = max(circles, key=lambda x: x[2])
                x, y, r = largest_circle
                ring_data.append({
                    "time_sec": time_sec,
                    "radius_px": int(r),
                    "x": int(x),
                    "y": int(y)
                })
        
        # Simple motion detection between frames
        if prev_frame is not None:
            # Calculate frame difference for motion
            diff = cv2.absdiff(gray, prev_frame)
            motion_score = np.mean(diff)
            motion_data.append({
                "time_sec": time_sec,
                "motion_score": float(motion_score)
            })
        
        prev_frame = gray.copy()
    
    # Calculate approach ring timing metrics
    if ring_data:
        # Find approach ring preempt time (when ring starts appearing)
        ring_radii = [r["radius_px"] for r in ring_data]
        max_radius = max(ring_radii)
        min_radius = min(ring_radii)
        
        # Estimate preempt time based on ring growth
        preempt_samples = []
        for i, ring in enumerate(ring_data):
            if ring["radius_px"] > max_radius * 0.8:  # Ring is near full size
                preempt_samples.append(ring["time_sec"])
        
        avg_preempt = np.mean(preempt_samples) if preempt_samples else 1.0
    else:
        avg_preempt = 1.0
        max_radius = 0
        min_radius = 0
    
    return {
        "song": segment.name,
        "bpm": segment.bpm,
        "beat_duration_ms": (60.0 / segment.bpm) * 1000,
        "approach_ring_preempt_ms": avg_preempt * 1000,
        "max_ring_radius_px": max_radius,
        "min_ring_radius_px": min_radius,
        "ring_samples": len(ring_data),
        "motion_samples": len(motion_data)
    }


def main():
    video_path = "reference/eba_normal_bottom.mp4"
    
    if not os.path.exists(video_path):
        print(f"Video not found: {video_path}")
        return
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Failed to open video: {video_path}")
        return
    
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration_sec = total_frames / fps if total_frames else 0
    
    print(f"Video: {video_path}")
    print(f"FPS: {fps:.1f}")
    print(f"Duration: {duration_sec:.1f}s")
    print(f"Total frames: {total_frames}")
    print()
    
    segments = get_song_segments()
    results = []
    
    for segment in segments:
        print(f"Analyzing {segment.name} ({segment.start_sec:.1f}s - {segment.end_sec:.1f}s)...")
        result = analyze_approach_ring_timing(cap, fps, segment)
        results.append(result)
        print(f"  BPM: {result['bpm']:.1f}")
        print(f"  Beat duration: {result['beat_duration_ms']:.1f}ms")
        print(f"  Approach preempt: {result['approach_ring_preempt_ms']:.1f}ms")
        print(f"  Ring radius range: {result['min_ring_radius_px']} - {result['max_ring_radius_px']}px")
        print()
    
    cap.release()
    
    # Save results
    output = {
        "video_info": {
            "path": video_path,
            "fps": fps,
            "duration_sec": duration_sec,
            "total_frames": total_frames
        },
        "analysis_notes": [
            "Bottom screen only - life bar and phrase grades not visible",
            "Focus on approach ring timing and motion patterns",
            "BPM estimates based on song characteristics"
        ],
        "songs": results
    }
    
    os.makedirs("analysis_out", exist_ok=True)
    with open("analysis_out/quick_analysis.json", "w") as f:
        json.dump(output, f, indent=2)
    
    print("Analysis complete! Results saved to analysis_out/quick_analysis.json")
    
    # Print summary for immediate use
    print("\n" + "="*60)
    print("QUICK SUMMARY FOR GAME IMPLEMENTATION")
    print("="*60)
    
    for result in results:
        print(f"\n{result['song']} (BPM: {result['bpm']:.1f}):")
        print(f"  Beat duration: {result['beat_duration_ms']:.1f}ms")
        print(f"  Approach preempt: {result['approach_ring_preempt_ms']:.1f}ms")
        print(f"  Ring scale: {result['min_ring_radius_px']}px to {result['max_ring_radius_px']}px")


if __name__ == "__main__":
    main()

