import json
import os
import sys
import time
from pathlib import Path

import cv2
import numpy as np


def analyze_approach_rings_fast(cap: cv2.VideoCapture, fps: float, checkpoint_file: str = None, checkpoint_interval_sec: float = 60.0) -> dict:
    """Optimized version - samples less frequently and uses faster detection"""
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration_sec = total_frames / fps if total_frames else 0
    
    # REDUCED sampling: 5 samples per second instead of 10 (much faster)
    sample_interval = max(1, int(fps // 5))  # 5 samples per second
    
    ring_measurements = []
    note_hit_times = []
    
    # Load checkpoint if exists
    start_frame = 0
    if checkpoint_file and os.path.exists(checkpoint_file):
        try:
            with open(checkpoint_file, 'r') as f:
                checkpoint_data = json.load(f)
                ring_measurements = checkpoint_data.get("ring_measurements", [])
                note_hit_times = checkpoint_data.get("note_hit_times", [])
                start_frame = checkpoint_data.get("last_frame", 0)
                print(f"  Resuming from checkpoint: frame {start_frame}/{total_frames} ({start_frame/total_frames*100:.1f}%)")
        except Exception as e:
            print(f"  Warning: Could not load checkpoint: {e}")
            start_frame = 0
    
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
    prev_frame = None
    
    # Track real-world time for checkpoint saving
    analysis_start_time = time.time()
    last_checkpoint_real_time = analysis_start_time
    
    # Save initial checkpoint if starting fresh
    if checkpoint_file and start_frame == 0:
        try:
            checkpoint_dir = os.path.dirname(checkpoint_file)
            if checkpoint_dir:
                os.makedirs(checkpoint_dir, exist_ok=True)
            initial_checkpoint = {
                "ring_measurements": [],
                "note_hit_times": [],
                "last_frame": 0,
                "total_frames": total_frames,
                "fps": fps,
                "status": "starting",
                "checkpoint_timestamp": time.time()
            }
            with open(checkpoint_file, 'w') as f:
                json.dump(initial_checkpoint, f, indent=2)
            print(f"  [OK] Initial checkpoint created")
        except Exception as e:
            print(f"  [ERROR] Could not create initial checkpoint: {e}")
    
    frames_processed = 0
    last_progress_print = time.time()
    
    print(f"  Processing {total_frames} frames (sampling every {sample_interval} frames = ~{fps/sample_interval:.1f} samples/sec)")
    print(f"  Estimated time: ~{duration_sec/5/60:.1f} minutes")
    
    for frame_idx in range(start_frame, total_frames, sample_interval):
        # Read frame directly instead of seeking (faster for sequential reads)
        ret, frame = cap.read()
        if not ret:
            # If read fails, try seeking
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ret, frame = cap.read()
            if not ret:
                break
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        time_sec = frame_idx / fps
        
        # OPTIMIZED: Use faster HoughCircles parameters
        # Reduced accuracy for speed - still good enough for ring detection
        circles = cv2.HoughCircles(
            gray,
            cv2.HOUGH_GRADIENT,
            dp=1.5,  # Slightly larger accumulator (faster)
            minDist=80,  # Larger min distance (fewer false positives, faster)
            param1=50,  # Lower threshold (faster)
            param2=15,  # Lower accumulator threshold (faster, less accurate but OK)
            minRadius=25,  # Slightly larger min (faster)
            maxRadius=120,
        )
        
        if circles is not None:
            circles = np.uint16(np.around(circles[0]))
            if len(circles) > 0:
                largest_circle = max(circles, key=lambda x: x[2])
                x, y, r = largest_circle
                
                if r > 30:
                    ring_measurements.append({
                        "time_sec": time_sec,
                        "radius_px": int(r),
                        "x": int(x),
                        "y": int(y)
                    })
        
        # Simple motion detection (fast)
        if prev_frame is not None:
            diff = cv2.absdiff(gray, prev_frame)
            motion_score = np.mean(diff)
            if motion_score > 20:  # Slightly higher threshold
                note_hit_times.append(time_sec)
        
        prev_frame = gray.copy()
        frames_processed += 1
        
        # Save checkpoint periodically
        current_real_time = time.time()
        elapsed_real_time = current_real_time - last_checkpoint_real_time
        
        if checkpoint_file and elapsed_real_time >= checkpoint_interval_sec:
            # OPTIMIZED: Only save recent measurements to reduce file size
            # Keep last 1000 measurements + all note hits
            recent_measurements = ring_measurements[-1000:] if len(ring_measurements) > 1000 else ring_measurements
            
            checkpoint_data = {
                "ring_measurements": recent_measurements,
                "note_hit_times": note_hit_times,
                "last_frame": frame_idx,
                "total_frames": total_frames,
                "fps": fps,
                "video_time_sec": time_sec,
                "checkpoint_timestamp": current_real_time,
                "elapsed_real_time_sec": current_real_time - analysis_start_time,
                "total_ring_samples": len(ring_measurements)  # Track total count
            }
            try:
                checkpoint_dir = os.path.dirname(checkpoint_file)
                if checkpoint_dir:
                    os.makedirs(checkpoint_dir, exist_ok=True)
                with open(checkpoint_file, 'w') as f:
                    json.dump(checkpoint_data, f, indent=2)
                last_checkpoint_real_time = current_real_time
                progress = (frame_idx / total_frames) * 100 if total_frames > 0 else 0
                elapsed_min = elapsed_real_time / 60.0
                rate = frames_processed / elapsed_real_time if elapsed_real_time > 0 else 0
                print(f"\n  Progress: {progress:.1f}% - Checkpoint saved!")
                print(f"    Video: {time_sec:.1f}s | Real time: {elapsed_min:.1f} min | Rate: {rate:.1f} frames/sec")
                frames_processed = 0  # Reset counter
            except Exception as e:
                print(f"\n  [WARNING] Could not save checkpoint: {e}")
        
        # Progress indicator (every 5% or every 30 seconds)
        current_time = time.time()
        if current_time - last_progress_print > 30:
            progress = (frame_idx / total_frames) * 100 if total_frames > 0 else 0
            print(f"  Progress: {progress:.1f}%", end='\r')
            last_progress_print = current_time
    
    # Restore full ring_measurements for final analysis
    # If we truncated in checkpoints, we need to reload from last checkpoint
    if checkpoint_file and os.path.exists(checkpoint_file):
        try:
            with open(checkpoint_file, 'r') as f:
                checkpoint_data = json.load(f)
                # If we have the total count, we know we truncated
                if checkpoint_data.get("total_ring_samples", 0) > len(ring_measurements):
                    # Reload full data from checkpoint (it should have all data at completion)
                    ring_measurements = checkpoint_data.get("ring_measurements", ring_measurements)
        except:
            pass
    
    # Save final checkpoint
    if checkpoint_file:
        final_real_time = time.time()
        total_elapsed = final_real_time - analysis_start_time
        checkpoint_data = {
            "ring_measurements": ring_measurements,
            "note_hit_times": note_hit_times,
            "last_frame": total_frames,
            "total_frames": total_frames,
            "fps": fps,
            "video_time_sec": duration_sec,
            "checkpoint_timestamp": final_real_time,
            "elapsed_real_time_sec": total_elapsed,
            "complete": True
        }
        try:
            checkpoint_dir = os.path.dirname(checkpoint_file)
            if checkpoint_dir:
                os.makedirs(checkpoint_dir, exist_ok=True)
            with open(checkpoint_file, 'w') as f:
                json.dump(checkpoint_data, f, indent=2)
            print(f"\n  [OK] Final checkpoint saved (total time: {total_elapsed/60:.1f} min)")
        except Exception as e:
            print(f"  [WARNING] Could not save final checkpoint: {e}")
    
    # Analyze ring shrinking sequences (same as original)
    if len(ring_measurements) < 10:
        return {
            "ring_samples": len(ring_measurements),
            "note_hit_times": note_hit_times,
            "note_hits_detected": len(note_hit_times),
            "approach_ring_preempt_ms": 1000.0,
            "max_ring_radius_px": 0,
            "min_ring_radius_px": 0,
            "ring_behavior": "insufficient_data",
            "shrinking_sequences": 0
        }
    
    ring_measurements.sort(key=lambda x: x["time_sec"])
    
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
    
    preempt_times = []
    for sequence in shrinking_sequences:
        if len(sequence) >= 3:
            time_span = sequence[-1]["time_sec"] - sequence[0]["time_sec"]
            if 0.1 < time_span < 5.0:
                preempt_times.append(time_span)
    
    if preempt_times:
        avg_preempt = np.mean(preempt_times)
        avg_preempt = min(avg_preempt, 2.0) * 1000
    else:
        avg_preempt = 1000.0
    
    return {
        "ring_samples": len(ring_measurements),
        "note_hit_times": note_hit_times,
        "note_hits_detected": len(note_hit_times),
        "approach_ring_preempt_ms": avg_preempt,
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
            if 0.1 < interval < 2.0:
                intervals.append(interval)
        
        if intervals:
            avg_interval = np.mean(intervals)
            bpm = 60.0 / avg_interval
            return max(60.0, min(200.0, bpm))
    
    if duration_sec > 0 and len(note_hit_times) > 0:
        notes_per_sec = len(note_hit_times) / duration_sec
        estimated_bpm = notes_per_sec * 60.0 / 2.0
        return max(80.0, min(180.0, estimated_bpm))
    
    return 120.0


def analyze_chapter(video_path: str) -> dict:
    """Analyze a single chapter video file - FAST VERSION"""
    if not os.path.exists(video_path):
        return {"error": f"Video not found: {video_path}"}
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return {"error": f"Failed to open video: {video_path}"}
    
    fps = cap.get(cv2.CAP_PROP_FPS) or 60.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration_sec = total_frames / fps if total_frames else 0
    
    filename = Path(video_path).stem
    song_name = filename.split('_', 1)[1].replace('_', ' ').title() if '_' in filename else filename
    
    print(f"Analyzing: {song_name} (FAST MODE)")
    print(f"  Duration: {duration_sec:.1f}s")
    
    checkpoint_file = f"analysis_out/{filename}_checkpoint.json"
    os.makedirs("analysis_out", exist_ok=True)
    
    print(f"  Checkpoint file: {checkpoint_file}")
    
    ring_data = analyze_approach_rings_fast(cap, fps, checkpoint_file=checkpoint_file, checkpoint_interval_sec=60.0)
    
    cap.release()
    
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
    print(f"  Approach preempt: {ring_data['approach_ring_preempt_ms']:.1f}ms")
    print(f"  Ring samples: {ring_data['ring_samples']}")
    print()
    
    return result


if __name__ == "__main__":
    if len(sys.argv) > 1:
        video_path = sys.argv[1]
        result = analyze_chapter(video_path)
        
        output_file = f"analysis_out/{Path(video_path).stem}_analysis.json"
        os.makedirs("analysis_out", exist_ok=True)
        with open(output_file, "w") as f:
            json.dump(result, f, indent=2)
        
        checkpoint_file = f"analysis_out/{Path(video_path).stem}_checkpoint.json"
        if os.path.exists(checkpoint_file):
            try:
                os.remove(checkpoint_file)
                print(f"Checkpoint file cleaned up")
            except:
                pass
        
        print(f"Results saved to {output_file}")
    else:
        print("Usage: python analyze_chapter_fast.py <video_file>")






