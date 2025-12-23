#!/usr/bin/env python3
"""
Convert a complete checkpoint file into an analysis JSON file
"""

import json
import sys
from pathlib import Path

def convert_checkpoint_to_analysis(checkpoint_file: str):
    """Convert a checkpoint file to analysis format"""
    with open(checkpoint_file, 'r') as f:
        checkpoint = json.load(f)
    
    if not checkpoint.get("complete", False):
        print(f"Error: Checkpoint is not marked as complete")
        return None
    
    # Extract data from checkpoint
    ring_measurements = checkpoint.get("ring_measurements", [])
    note_hit_times = checkpoint.get("note_hit_times", [])
    total_frames = checkpoint.get("total_frames", 0)
    fps = checkpoint.get("fps", 60.0)
    duration_sec = checkpoint.get("video_time_sec", total_frames / fps if fps > 0 else 0)
    
    # Calculate analysis metrics (similar to analyze_chapter.py)
    import numpy as np
    
    # Analyze ring shrinking sequences
    if len(ring_measurements) < 10:
        ring_samples = len(ring_measurements)
        max_radius = 0
        min_radius = 0
        shrinking_sequences = 0
        avg_preempt = 1000.0
    else:
        ring_measurements_sorted = sorted(ring_measurements, key=lambda x: x["time_sec"])
        radii = [r["radius_px"] for r in ring_measurements_sorted]
        max_radius = max(radii) if radii else 0
        min_radius = min(radii) if radii else 0
        
        # Find shrinking sequences
        shrinking_sequences = []
        current_sequence = []
        
        for measurement in ring_measurements_sorted:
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
        
        # Calculate average preempt time
        preempt_times = []
        for sequence in shrinking_sequences:
            if len(sequence) >= 3:
                time_span = sequence[-1]["time_sec"] - sequence[0]["time_sec"]
                if 0.1 < time_span < 5.0:
                    preempt_times.append(time_span)
        
        if preempt_times:
            avg_preempt = np.mean(preempt_times) * 1000
            avg_preempt = min(avg_preempt, 2000.0)  # Cap at 2 seconds
        else:
            avg_preempt = 1000.0
        
        ring_samples = len(ring_measurements)
    
    # Estimate BPM
    if len(note_hit_times) >= 2:
        intervals = []
        for i in range(1, len(note_hit_times)):
            interval = note_hit_times[i] - note_hit_times[i-1]
            if 0.1 < interval < 2.0:
                intervals.append(interval)
        
        if intervals:
            avg_interval = np.mean(intervals)
            estimated_bpm = 60.0 / avg_interval
            estimated_bpm = max(60.0, min(200.0, estimated_bpm))
        else:
            estimated_bpm = 120.0
    elif duration_sec > 0 and len(note_hit_times) > 0:
        notes_per_sec = len(note_hit_times) / duration_sec
        estimated_bpm = notes_per_sec * 60.0 / 2.0
        estimated_bpm = max(80.0, min(180.0, estimated_bpm))
    else:
        estimated_bpm = 120.0
    
    # Extract song name from filename
    filename = Path(checkpoint_file).stem
    song_name = filename.split('_', 1)[1].replace('_', ' ').title() if '_' in filename else filename
    
    # Create analysis result
    result = {
        "song": song_name,
        "filename": filename,
        "duration_sec": duration_sec,
        "fps": fps,
        "total_frames": total_frames,
        "estimated_bpm": estimated_bpm,
        "beat_duration_ms": (60.0 / estimated_bpm) * 1000 if estimated_bpm > 0 else 500.0,
        "ring_samples": ring_samples,
        "note_hit_times": note_hit_times,
        "note_hits_detected": len(note_hit_times),
        "approach_ring_preempt_ms": avg_preempt,
        "max_ring_radius_px": max_radius,
        "min_ring_radius_px": min_radius,
        "ring_behavior": f"found_{len(shrinking_sequences)}_shrinking_sequences",
        "shrinking_sequences": len(shrinking_sequences)
    }
    
    return result


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python convert_checkpoint_to_analysis.py <checkpoint_file>")
        sys.exit(1)
    
    checkpoint_file = sys.argv[1]
    
    if not Path(checkpoint_file).exists():
        print(f"Error: Checkpoint file not found: {checkpoint_file}")
        sys.exit(1)
    
    result = convert_checkpoint_to_analysis(checkpoint_file)
    
    if result:
        # Save analysis file
        filename = Path(checkpoint_file).stem
        # Remove "_checkpoint" suffix if present
        if filename.endswith("_checkpoint"):
            filename = filename[:-10]
        output_file = f"analysis_out/{filename}_analysis.json"
        
        import os
        os.makedirs("analysis_out", exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump(result, f, indent=2)
        
        print(f"[OK] Converted checkpoint to analysis file")
        print(f"  Input:  {checkpoint_file}")
        print(f"  Output: {output_file}")
        print(f"\nSummary:")
        print(f"  Song: {result['song']}")
        print(f"  Duration: {result['duration_sec']:.1f}s")
        print(f"  Estimated BPM: {result['estimated_bpm']:.1f}")
        print(f"  Approach preempt: {result['approach_ring_preempt_ms']:.1f}ms")
        print(f"  Ring samples: {result['ring_samples']}")
        print(f"  Note hits: {result['note_hits_detected']}")
    else:
        print("Failed to convert checkpoint")
        sys.exit(1)

