import json
import os
from pathlib import Path

import cv2
import numpy as np


def analyze_approach_rings(cap: cv2.VideoCapture, fps: float) -> dict:
    """Analyze approach ring behavior in a chapter video"""
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration_sec = total_frames / fps if total_frames else 0
    
    # Sample frames more frequently to catch ring shrinking
    sample_interval = max(1, int(fps // 10))  # 10 samples per second
    
    ring_measurements = []
    note_hit_times = []  # Track when notes are hit (rings disappear)
    
    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
    prev_frame = None
    
    print(f"  Processing {total_frames} frames (sampling every {sample_interval} frames)...")
    
    for frame_idx in range(0, total_frames, sample_interval):
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        if not ret:
            break
            
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        time_sec = frame_idx / fps
        
        # Look for approach rings (larger circles)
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
        
        # Detect note hits (sudden disappearance of rings)
        if prev_frame is not None:
            diff = cv2.absdiff(gray, prev_frame)
            motion_score = np.mean(diff)
            if motion_score > 15:  # Significant change might indicate note hit
                note_hit_times.append(time_sec)
        
        prev_frame = gray.copy()
        
        # Progress indicator
        if frame_idx % (sample_interval * 100) == 0:
            progress = (frame_idx / total_frames) * 100
            print(f"  Progress: {progress:.1f}%", end='\r')
    
    print(f"  Progress: 100.0% - Complete!")
    
    # Analyze ring shrinking sequences
    if len(ring_measurements) < 10:
        return {
            "ring_samples": len(ring_measurements),
            "note_hit_times": note_hit_times,
            "note_hits_detected": len(note_hit_times),
            "approach_ring_preempt_ms": 1000.0,  # Default
            "max_ring_radius_px": 0,
            "min_ring_radius_px": 0,
            "ring_behavior": "insufficient_data",
            "shrinking_sequences": 0
        }
    
    # Sort by time
    ring_measurements.sort(key=lambda x: x["time_sec"])
    
    # Find shrinking sequences
    radii = [r["radius_px"] for r in ring_measurements]
    max_radius = max(radii) if radii else 0
    min_radius = min(radii) if radii else 0
    
    shrinking_sequences = []
    current_sequence = []
    
    for measurement in ring_measurements:
        if not current_sequence:
            current_sequence = [measurement]
        else:
            if measurement["radius_px"] < current_sequence[-1]["radius_px"]:
                current_sequence.append(measurement)
            else:
                if len(current_sequence) > 2:
                    shrinking_sequences.append(current_sequence)
                current_sequence = [measurement]
    
    if len(current_sequence) > 2:
        shrinking_sequences.append(current_sequence)
    
    # Calculate average preempt time from shrinking sequences
    preempt_times = []
    for sequence in shrinking_sequences:
        if len(sequence) >= 3:
            time_span = sequence[-1]["time_sec"] - sequence[0]["time_sec"]
            if time_span > 0.1 and time_span < 5.0:
                preempt_times.append(time_span)
    
    if preempt_times:
        avg_preempt = np.mean(preempt_times)
        avg_preempt = min(avg_preempt, 2.0)  # Cap at 2 seconds
    else:
        avg_preempt = 1.0  # Default
    
    return {
        "ring_samples": len(ring_measurements),
        "note_hit_times": note_hit_times,
        "note_hits_detected": len(note_hit_times),
        "approach_ring_preempt_ms": avg_preempt * 1000,
        "max_ring_radius_px": max_radius,
        "min_ring_radius_px": min_radius,
        "ring_behavior": f"found_{len(shrinking_sequences)}_shrinking_sequences",
        "shrinking_sequences": len(shrinking_sequences)
    }


def estimate_bpm_from_timing(note_hit_times: list, duration_sec: float) -> float:
    """Estimate BPM from note hit intervals or duration"""
    if len(note_hit_times) >= 2:
        intervals = []
        for i in range(1, len(note_hit_times)):
            interval = note_hit_times[i] - note_hit_times[i-1]
            if 0.1 < interval < 2.0:  # Reasonable beat intervals
                intervals.append(interval)
        
        if intervals:
            avg_interval = np.mean(intervals)
            bpm = 60.0 / avg_interval
            return max(60.0, min(200.0, bpm))  # Clamp to reasonable range
    
    # Fallback: estimate from note density
    if duration_sec > 0 and len(note_hit_times) > 0:
        notes_per_sec = len(note_hit_times) / duration_sec
        estimated_bpm = notes_per_sec * 60.0 / 2.0  # Assume ~2 notes per beat
        return max(80.0, min(180.0, estimated_bpm))
    
    return 120.0  # Default


def analyze_chapter(video_path: str) -> dict:
    """Analyze a single chapter video file"""
    if not os.path.exists(video_path):
        return {"error": f"Video not found: {video_path}"}
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return {"error": f"Failed to open video: {video_path}"}
    
    fps = cap.get(cv2.CAP_PROP_FPS) or 60.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration_sec = total_frames / fps if total_frames else 0
    
    # Extract song name from filename
    filename = Path(video_path).stem
    song_name = filename.split('_', 1)[1].replace('_', ' ').title() if '_' in filename else filename
    
    print(f"\nAnalyzing: {song_name}")
    print(f"  Duration: {duration_sec:.1f}s ({total_frames} frames @ {fps:.1f} fps)")
    
    # Analyze approach rings
    ring_data = analyze_approach_rings(cap, fps)
    
    cap.release()
    
    # Estimate BPM (rough estimate)
    note_hit_times = ring_data.get("note_hit_times", [])
    estimated_bpm = estimate_bpm_from_timing(note_hit_times, duration_sec)
    
    result = {
        "song": song_name,
        "filename": filename,
        "duration_sec": duration_sec,
        "fps": fps,
        "total_frames": total_frames,
        "estimated_bpm": estimated_bpm,
        "beat_duration_ms": (60.0 / estimated_bpm) * 1000 if estimated_bpm > 0 else 500.0,
        **ring_data
    }
    
    print(f"  Estimated BPM: {estimated_bpm:.1f}")
    print(f"  Beat duration: {result['beat_duration_ms']:.1f}ms")
    print(f"  Approach preempt: {ring_data['approach_ring_preempt_ms']:.1f}ms")
    print(f"  Ring samples: {ring_data['ring_samples']}")
    print(f"  Shrinking sequences: {ring_data['shrinking_sequences']}")
    print(f"  Note hits detected: {ring_data['note_hits_detected']}")
    
    return result


def main():
    # Analyze first 4 songs only
    first_four = [
        "analysis_out/chapters/01_walkie_talkie_man.mp4",
        "analysis_out/chapters/02_i_was_born_to_love_you.mp4",
        "analysis_out/chapters/03_sk8er_boi.mp4",
        "analysis_out/chapters/04_makes_no_difference.mp4"
    ]
    
    print("="*60)
    print("ANALYZING FIRST 4 SONGS")
    print("="*60)
    
    results = []
    for chapter_file in first_four:
        if not os.path.exists(chapter_file):
            print(f"Warning: {chapter_file} not found, skipping...")
            continue
        
        result = analyze_chapter(chapter_file)
        if "error" not in result:
            results.append(result)
    
    # Save results
    output = {
        "analysis_date": "2025-11-18",
        "source_video": "reference/eba_normal__fullplaythrough.mp4",
        "analysis_scope": "first_4_songs",
        "total_chapters": len(results),
        "chapters": results
    }
    
    os.makedirs("analysis_out", exist_ok=True)
    output_file = "analysis_out/first_four_analysis.json"
    with open(output_file, "w") as f:
        json.dump(output, f, indent=2)
    
    print("\n" + "="*60)
    print("ANALYSIS COMPLETE!")
    print("="*60)
    print(f"Results saved to {output_file}")
    print(f"\nSummary:")
    for result in results:
        print(f"  {result['song']}:")
        print(f"    BPM: {result['estimated_bpm']:.1f}")
        print(f"    Approach preempt: {result['approach_ring_preempt_ms']:.1f}ms")
        print(f"    Ring radius: {result['min_ring_radius_px']}-{result['max_ring_radius_px']}px")


if __name__ == "__main__":
    main()

