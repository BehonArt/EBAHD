import json
import os
import sys
import time
from pathlib import Path

import cv2
import numpy as np


def analyze_approach_rings(cap: cv2.VideoCapture, fps: float, checkpoint_file: str = None, checkpoint_interval_sec: float = 60.0) -> dict:
    """Analyze approach ring behavior in a chapter video
    
    Args:
        cap: Video capture object
        fps: Frames per second
        checkpoint_file: Optional path to save periodic checkpoints
        checkpoint_interval_sec: How often to save checkpoints (in seconds)
    """
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration_sec = total_frames / fps if total_frames else 0
    
    # Sample frames more frequently to catch ring shrinking
    sample_interval = max(1, int(fps // 10))  # 10 samples per second
    
    ring_measurements = []
    note_hit_times = []  # Track when notes are hit (rings disappear)
    
    # Load checkpoint if exists
    start_frame = 0
    if checkpoint_file and os.path.exists(checkpoint_file):
        try:
            with open(checkpoint_file, 'r') as f:
                checkpoint_data = json.load(f)
                ring_measurements = checkpoint_data.get("ring_measurements", [])
                note_hit_times = checkpoint_data.get("note_hit_times", [])
                start_frame = checkpoint_data.get("last_frame", 0)
                print(f"  Resuming from checkpoint: frame {start_frame}/{total_frames}")
        except Exception as e:
            print(f"  Warning: Could not load checkpoint: {e}")
            start_frame = 0
    
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
    prev_frame = None
    last_checkpoint_frame = start_frame
    
    # Track real-world time for checkpoint saving
    analysis_start_time = time.time()  # Real-world start time
    last_checkpoint_real_time = analysis_start_time  # Last checkpoint in real-world time
    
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
            print(f"  [OK] Initial checkpoint created: {checkpoint_file}")
            print(f"  [OK] Checkpoint will update every 60 seconds of real-world time")
        except Exception as e:
            print(f"  [ERROR] Could not create initial checkpoint: {e}")
            import traceback
            traceback.print_exc()
    
    for frame_idx in range(start_frame, total_frames, sample_interval):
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
        
        # Save checkpoint periodically (every 60 seconds of REAL-WORLD time)
        current_real_time = time.time()
        elapsed_real_time = current_real_time - last_checkpoint_real_time
        
        if checkpoint_file and elapsed_real_time >= checkpoint_interval_sec:
            checkpoint_data = {
                "ring_measurements": ring_measurements,
                "note_hit_times": note_hit_times,
                "last_frame": frame_idx,
                "total_frames": total_frames,
                "fps": fps,
                "video_time_sec": time_sec,
                "checkpoint_timestamp": current_real_time,
                "elapsed_real_time_sec": current_real_time - analysis_start_time
            }
            try:
                # Ensure directory exists
                checkpoint_dir = os.path.dirname(checkpoint_file)
                if checkpoint_dir:
                    os.makedirs(checkpoint_dir, exist_ok=True)
                with open(checkpoint_file, 'w') as f:
                    json.dump(checkpoint_data, f, indent=2)
                last_checkpoint_real_time = current_real_time
                progress = (frame_idx / total_frames) * 100 if total_frames > 0 else 0
                elapsed_min = elapsed_real_time / 60.0
                print(f"\n  Progress: {progress:.1f}% - Checkpoint saved!")
                print(f"    Video time: {time_sec:.1f}s | Real time elapsed: {elapsed_min:.1f} min")
                print(f"    Checkpoint file: {checkpoint_file}")
            except Exception as e:
                print(f"\n  [WARNING] Could not save checkpoint: {e}")
                import traceback
                traceback.print_exc()
        
        # Progress indicator
        if frame_idx % (sample_interval * 100) == 0:
            progress = (frame_idx / total_frames) * 100 if total_frames > 0 else 0
            print(f"  Progress: {progress:.1f}%", end='\r')
    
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
            print(f"  [OK] Final checkpoint saved (total time: {total_elapsed/60:.1f} min)")
        except Exception as e:
            print(f"  [WARNING] Could not save final checkpoint: {e}")
            import traceback
            traceback.print_exc()
    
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
    
    print(f"Analyzing: {song_name}")
    print(f"  Duration: {duration_sec:.1f}s")
    
    # Set up checkpoint file
    os.makedirs("analysis_out", exist_ok=True)  # Ensure directory exists
    checkpoint_file = f"analysis_out/{filename}_checkpoint.json"
    
    print(f"  Checkpoint file: {checkpoint_file}")
    print(f"  Checkpoints will save every 60 seconds")
    
    # Analyze approach rings (with checkpoint saving every 60 seconds)
    ring_data = analyze_approach_rings(cap, fps, checkpoint_file=checkpoint_file, checkpoint_interval_sec=60.0)
    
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
    print(f"  Approach preempt: {ring_data['approach_ring_preempt_ms']:.1f}ms")
    print(f"  Ring samples: {ring_data['ring_samples']}")
    print()
    
    return result


def main():
    if len(sys.argv) > 1:
        # Single file mode
        video_path = sys.argv[1]
        result = analyze_chapter(video_path)
        
        output_file = f"analysis_out/{Path(video_path).stem}_analysis.json"
        os.makedirs("analysis_out", exist_ok=True)
        with open(output_file, "w") as f:
            json.dump(result, f, indent=2)
        
        # Clean up checkpoint file after successful completion
        checkpoint_file = f"analysis_out/{Path(video_path).stem}_checkpoint.json"
        if os.path.exists(checkpoint_file):
            try:
                os.remove(checkpoint_file)
                print(f"Checkpoint file cleaned up")
            except:
                pass
        
        print(f"Results saved to {output_file}")
    else:
        # Batch mode - analyze all chapters
        chapters_dir = Path("analysis_out/chapters")
        if not chapters_dir.exists():
            print(f"Chapters directory not found: {chapters_dir}")
            return
        
        chapter_files = sorted(chapters_dir.glob("*.mp4"))
        if not chapter_files:
            print(f"No chapter files found in {chapters_dir}")
            return
        
        print(f"Found {len(chapter_files)} chapter files")
        print("="*60)
        
        results = []
        for chapter_file in chapter_files:
            result = analyze_chapter(str(chapter_file))
            if "error" not in result:
                results.append(result)
        
        # Save combined results
        output = {
            "analysis_date": "2025-11-18",
            "source_video": "reference/eba_normal__fullplaythrough.mp4",
            "total_chapters": len(results),
            "chapters": results
        }
        
        os.makedirs("analysis_out", exist_ok=True)
        output_file = "analysis_out/fullplaythrough_analysis.json"
        with open(output_file, "w") as f:
            json.dump(output, f, indent=2)
        
        print("="*60)
        print(f"Batch analysis complete! Results saved to {output_file}")
        print(f"Analyzed {len(results)} chapters")


if __name__ == "__main__":
    main()

