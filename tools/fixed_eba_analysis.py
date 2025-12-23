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
    bpm: float


def get_song_segments() -> List[SongSegment]:
    """Return the four Normal difficulty songs with estimated BPMs"""
    return [
        SongSegment("Walkie Talkie Man", 0.0, 2 * 60 + 43, 108.0),
        SongSegment("I Was Born to Love You", 2 * 60 + 44, 5 * 60 + 31, 120.0),
        SongSegment("Sk8er Boi", 5 * 60 + 44, 8 * 60 + 26, 140.0),
        SongSegment("Makes No Difference", 8 * 60 + 29, 11 * 60 + 15, 130.0),
    ]


def analyze_approach_ring_behavior(cap: cv2.VideoCapture, fps: float, segment: SongSegment) -> dict:
    """Analyze approach ring shrinking behavior for a song segment"""
    start_frame = int(segment.start_sec * fps)
    end_frame = int(segment.end_sec * fps)
    
    # Sample more frequently to catch ring shrinking
    sample_interval = max(1, int(fps // 10))  # 10 samples per second
    
    ring_measurements = []
    
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
    
    for frame_idx in range(start_frame, end_frame, sample_interval):
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        if not ret:
            break
            
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        time_sec = frame_idx / fps
        
        # Look for approach rings (should be larger circles)
        circles = cv2.HoughCircles(
            gray,
            cv2.HOUGH_GRADIENT,
            dp=1.2,
            minDist=60,
            param1=80,
            param2=20,
            minRadius=20,
            maxRadius=120,
        )
        
        if circles is not None:
            circles = np.uint16(np.around(circles[0]))
            if len(circles) > 0:
                # Find the largest circle (likely the approach ring)
                largest_circle = max(circles, key=lambda x: x[2])
                x, y, r = largest_circle
                
                # Only record if it's a reasonable size for an approach ring
                if r > 30:  # Filter out small UI elements
                    ring_measurements.append({
                        "time_sec": time_sec,
                        "radius_px": int(r),
                        "x": int(x),
                        "y": int(y)
                    })
    
    # Analyze the ring shrinking pattern
    if len(ring_measurements) < 10:
        return {
            "song": segment.name,
            "bpm": segment.bpm,
            "beat_duration_ms": (60.0 / segment.bpm) * 1000,
            "approach_ring_preempt_ms": 1000.0,  # Default 1 second
            "ring_behavior": "insufficient_data",
            "ring_samples": len(ring_measurements)
        }
    
    # Sort by time to track shrinking
    ring_measurements.sort(key=lambda x: x["time_sec"])
    
    # Find when rings start appearing (large radius) and when they disappear (small radius)
    radii = [r["radius_px"] for r in ring_measurements]
    max_radius = max(radii)
    min_radius = min(radii)
    
    # Look for shrinking sequences (approach rings get smaller over time)
    shrinking_sequences = []
    current_sequence = []
    
    for i, measurement in enumerate(ring_measurements):
        if not current_sequence:
            current_sequence = [measurement]
        else:
            # Check if radius is decreasing (approaching the note)
            if measurement["radius_px"] < current_sequence[-1]["radius_px"]:
                current_sequence.append(measurement)
            else:
                # Radius increased, end this sequence
                if len(current_sequence) > 2:  # Need at least 3 points for a sequence
                    shrinking_sequences.append(current_sequence)
                current_sequence = [measurement]
    
    # Add the last sequence if it's long enough
    if len(current_sequence) > 2:
        shrinking_sequences.append(current_sequence)
    
    # Calculate approach ring preempt from shrinking sequences
    preempt_times = []
    for sequence in shrinking_sequences:
        if len(sequence) >= 3:
            # Estimate how long it takes for the ring to shrink from large to small
            start_radius = sequence[0]["radius_px"]
            end_radius = sequence[-1]["radius_px"]
            time_span = sequence[-1]["time_sec"] - sequence[0]["time_sec"]
            
            # Only count if it's a reasonable shrinking sequence
            if start_radius > end_radius and time_span > 0.1 and time_span < 5.0:
                preempt_times.append(time_span)
    
    # Calculate average preempt time
    if preempt_times:
        avg_preempt = np.mean(preempt_times)
        # Cap at reasonable values (approach rings shouldn't take more than 2 seconds)
        avg_preempt = min(avg_preempt, 2.0)
    else:
        # Default based on BPM (faster songs = shorter preempt)
        avg_preempt = max(0.8, min(1.5, 60.0 / segment.bpm))
    
    return {
        "song": segment.name,
        "bpm": segment.bpm,
        "beat_duration_ms": (60.0 / segment.bpm) * 1000,
        "approach_ring_preempt_ms": avg_preempt * 1000,
        "ring_behavior": f"found_{len(shrinking_sequences)}_shrinking_sequences",
        "max_ring_radius_px": max_radius,
        "min_ring_radius_px": min_radius,
        "ring_samples": len(ring_measurements),
        "shrinking_sequences": len(shrinking_sequences)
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
        result = analyze_approach_ring_behavior(cap, fps, segment)
        results.append(result)
        print(f"  BPM: {result['bpm']:.1f}")
        print(f"  Beat duration: {result['beat_duration_ms']:.1f}ms")
        print(f"  Approach preempt: {result['approach_ring_preempt_ms']:.1f}ms")
        print(f"  Ring behavior: {result['ring_behavior']}")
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
            "Focus on approach ring shrinking behavior and timing",
            "BPM estimates based on song characteristics",
            "Approach rings shrink from large to small as they approach notes"
        ],
        "songs": results
    }
    
    os.makedirs("analysis_out", exist_ok=True)
    with open("analysis_out/fixed_analysis.json", "w") as f:
        json.dump(output, f, indent=2)
    
    print("Fixed analysis complete! Results saved to analysis_out/fixed_analysis.json")
    
    # Print summary for immediate use
    print("\n" + "="*60)
    print("CORRECTED SUMMARY FOR GAME IMPLEMENTATION")
    print("="*60)
    
    for result in results:
        print(f"\n{result['song']} (BPM: {result['bpm']:.1f}):")
        print(f"  Beat duration: {result['beat_duration_ms']:.1f}ms")
        print(f"  Approach preempt: {result['approach_ring_preempt_ms']:.1f}ms")
        print(f"  Ring behavior: {result['ring_behavior']}")


if __name__ == "__main__":
    main()

