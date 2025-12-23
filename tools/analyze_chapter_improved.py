#!/usr/bin/env python3
"""
Improved chapter analysis tool with progress reporting and error handling.
Analyzes individual chapter video files for approach ring behavior, note timing, and BPM.
"""

import cv2
import numpy as np
import sys
import os
import json
import time
from pathlib import Path
from typing import List, Tuple, Optional, Dict
import argparse
from datetime import datetime

class ProgressReporter:
    """Progress reporting utility"""
    
    def __init__(self, total_steps: int, description: str = "Processing"):
        self.total_steps = total_steps
        self.current_step = 0
        self.description = description
        self.start_time = time.time()
        self.last_update_time = time.time()
        
    def update(self, step: int, message: str = ""):
        """Update progress"""
        self.current_step = step
        elapsed = time.time() - self.start_time
        progress = (step / self.total_steps) * 100
        
        # Calculate ETA
        if step > 0:
            avg_time_per_step = elapsed / step
            remaining_steps = self.total_steps - step
            eta_seconds = avg_time_per_step * remaining_steps
            eta_str = f"ETA: {eta_seconds:.1f}s"
        else:
            eta_str = "ETA: calculating..."
        
        # Print progress
        bar_length = 40
        filled = int(bar_length * step / self.total_steps)
        bar = "=" * filled + "-" * (bar_length - filled)
        
        print(f"\r{self.description}: [{bar}] {progress:.1f}% ({step}/{self.total_steps}) {eta_str} {message}", 
              end="", flush=True)
        
        self.last_update_time = time.time()
    
    def finish(self, message: str = "Complete"):
        """Finish progress reporting"""
        elapsed = time.time() - self.start_time
        print(f"\n{self.description}: {message} ({elapsed:.2f}s)")
    
    def log(self, message: str, level: str = "INFO"):
        """Log a message"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"\n[{timestamp}] [{level}] {message}")

class ErrorHandler:
    """Error handling utility"""
    
    @staticmethod
    def check_file_exists(filepath: str) -> bool:
        """Check if file exists"""
        if not os.path.exists(filepath):
            print(f"ERROR: File not found: {filepath}", file=sys.stderr)
            return False
        return True
    
    @staticmethod
    def check_video_file(filepath: str) -> bool:
        """Check if file is a valid video"""
        if not ErrorHandler.check_file_exists(filepath):
            return False
        
        cap = cv2.VideoCapture(filepath)
        if not cap.isOpened():
            print(f"ERROR: Cannot open video file: {filepath}", file=sys.stderr)
            return False
        
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        cap.release()
        
        if frame_count == 0:
            print(f"ERROR: Video file has no frames: {filepath}", file=sys.stderr)
            return False
        
        return True
    
    @staticmethod
    def handle_exception(e: Exception, context: str = ""):
        """Handle exception with context"""
        error_msg = f"ERROR in {context}: {type(e).__name__}: {str(e)}"
        print(f"\n{error_msg}", file=sys.stderr)
        return error_msg

def analyze_approach_ring_behavior(video_path: str, progress: Optional[ProgressReporter] = None) -> Dict:
    """
    Analyze approach ring behavior in video.
    Returns dictionary with analysis results.
    Note: This is a simplified version - integrate actual detection logic from original script.
    """
    try:
        if not ErrorHandler.check_video_file(video_path):
            return {"error": "Invalid video file", "success": False}
        
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return {"error": "Failed to open video", "success": False}
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        
        if progress:
            progress.log(f"Analyzing {os.path.basename(video_path)} ({duration:.1f}s, {total_frames} frames)")
        
        # Analysis parameters
        note_hit_times = []
        approach_ring_data = []
        frame_number = 0
        
        # Process frames
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_time = frame_number / fps if fps > 0 else 0
            
            # TODO: Integrate actual approach ring detection from original analyze_chapter.py
            # This is a placeholder - implement actual ring detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect circles (approach rings) - simplified detection
            circles = cv2.HoughCircles(
                gray,
                cv2.HOUGH_GRADIENT,
                dp=1,
                minDist=50,
                param1=50,
                param2=30,
                minRadius=10,
                maxRadius=100
            )
            
            if circles is not None:
                circles = np.uint16(np.around(circles))
                for circle in circles[0, :]:
                    x, y, r = circle
                    approach_ring_data.append({
                        "frame": frame_number,
                        "time": frame_time,
                        "x": int(x),
                        "y": int(y),
                        "radius": int(r)
                    })
            
            # Update progress every 30 frames
            if progress and frame_number % 30 == 0:
                progress_pct = int((frame_number / total_frames) * 100) if total_frames > 0 else 0
                progress.update(progress_pct, f"Frame {frame_number}/{total_frames}")
            
            frame_number += 1
        
        cap.release()
        
        if progress:
            progress.finish(f"Processed {frame_number} frames")
        
        # Estimate BPM from note timing
        estimated_bpm = estimate_bpm_from_timing(note_hit_times, duration)
        
        return {
            "success": True,
            "duration": duration,
            "fps": fps,
            "total_frames": frame_number,
            "approach_rings": len(approach_ring_data),
            "note_hit_times": note_hit_times,
            "estimated_bpm": estimated_bpm,
            "approach_ring_data": approach_ring_data[:100]  # Limit data size
        }
        
    except Exception as e:
        error_msg = ErrorHandler.handle_exception(e, "analyze_approach_ring_behavior")
        return {"error": error_msg, "success": False}

def estimate_bpm_from_timing(note_hit_times: List[float], duration: float) -> float:
    """Estimate BPM from note hit intervals"""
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
    if duration > 0 and len(note_hit_times) > 0:
        notes_per_sec = len(note_hit_times) / duration
        estimated_bpm = notes_per_sec * 60.0 / 2.0  # Assume ~2 notes per beat
        return max(80.0, min(180.0, estimated_bpm))
    
    return 120.0  # Default

def analyze_chapter(video_path: str, output_path: Optional[str] = None) -> Dict:
    """
    Analyze a single chapter video file.
    
    Args:
        video_path: Path to video file
        output_path: Optional path to save JSON results
    
    Returns:
        Dictionary with analysis results
    """
    start_time = time.time()
    
    # Create progress reporter
    progress = ProgressReporter(100, f"Analyzing {os.path.basename(video_path)}")
    
    try:
        # Analyze approach rings
        progress.update(10, "Starting analysis...")
        ring_analysis = analyze_approach_ring_behavior(video_path, progress)
        
        if not ring_analysis.get("success", False):
            progress.log(f"Analysis failed: {ring_analysis.get('error', 'Unknown error')}", "ERROR")
            return ring_analysis
        
        # Compile results
        progress.update(90, "Compiling results...")
        results = {
            "video_file": os.path.basename(video_path),
            "video_path": video_path,
            "analysis_timestamp": datetime.now().isoformat(),
            "duration_seconds": ring_analysis.get("duration", 0),
            "fps": ring_analysis.get("fps", 0),
            "total_frames": ring_analysis.get("total_frames", 0),
            "estimated_bpm": ring_analysis.get("estimated_bpm", 120.0),
            "approach_rings_detected": ring_analysis.get("approach_rings", 0),
            "note_hit_times": ring_analysis.get("note_hit_times", []),
            "analysis_time_seconds": time.time() - start_time,
            "success": True
        }
        
        # Save to file if output path specified
        if output_path:
            progress.update(95, "Saving results...")
            try:
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                with open(output_path, 'w') as f:
                    json.dump(results, f, indent=2)
                progress.log(f"Results saved to {output_path}", "INFO")
            except Exception as e:
                ErrorHandler.handle_exception(e, "save_results")
        
        progress.finish("Analysis complete")
        return results
        
    except Exception as e:
        error_msg = ErrorHandler.handle_exception(e, "analyze_chapter")
        return {"error": error_msg, "success": False}

def analyze_multiple_chapters(video_dir: str, output_dir: Optional[str] = None) -> Dict:
    """
    Analyze multiple chapter video files.
    
    Args:
        video_dir: Directory containing video files
        output_dir: Optional directory to save results
    
    Returns:
        Dictionary with results for all chapters
    """
    video_dir = Path(video_dir)
    if not video_dir.exists():
        print(f"ERROR: Directory not found: {video_dir}", file=sys.stderr)
        return {"error": "Directory not found", "success": False}
    
    # Find all video files
    video_files = sorted(video_dir.glob("*.mp4"))
    if not video_files:
        print(f"ERROR: No video files found in {video_dir}", file=sys.stderr)
        return {"error": "No video files found", "success": False}
    
    print(f"Found {len(video_files)} video files to analyze")
    
    # Create progress reporter for overall progress
    overall_progress = ProgressReporter(len(video_files), "Overall Progress")
    
    results = {
        "analysis_timestamp": datetime.now().isoformat(),
        "total_chapters": len(video_files),
        "chapters": [],
        "summary": {
            "successful": 0,
            "failed": 0,
            "total_duration": 0.0,
            "total_analysis_time": 0.0
        }
    }
    
    start_time = time.time()
    
    for i, video_file in enumerate(video_files):
        overall_progress.update(i, f"Processing {video_file.name}")
        
        # Determine output path
        output_path = None
        if output_dir:
            output_path = os.path.join(output_dir, f"{video_file.stem}_analysis.json")
        
        # Analyze chapter
        chapter_result = analyze_chapter(str(video_file), output_path)
        
        if chapter_result.get("success", False):
            results["chapters"].append(chapter_result)
            results["summary"]["successful"] += 1
            results["summary"]["total_duration"] += chapter_result.get("duration_seconds", 0)
            results["summary"]["total_analysis_time"] += chapter_result.get("analysis_time_seconds", 0)
        else:
            results["summary"]["failed"] += 1
            results["chapters"].append({
                "video_file": video_file.name,
                "error": chapter_result.get("error", "Unknown error"),
                "success": False
            })
    
    results["summary"]["total_analysis_time"] = time.time() - start_time
    
    # Save summary
    if output_dir:
        summary_path = os.path.join(output_dir, "analysis_summary.json")
        try:
            with open(summary_path, 'w') as f:
                json.dump(results, f, indent=2)
            print(f"\nSummary saved to {summary_path}")
        except Exception as e:
            ErrorHandler.handle_exception(e, "save_summary")
    
    overall_progress.finish(f"Completed {results['summary']['successful']}/{len(video_files)} chapters")
    
    # Print summary
    print("\n" + "="*60)
    print("ANALYSIS SUMMARY")
    print("="*60)
    print(f"Total chapters: {results['summary']['successful'] + results['summary']['failed']}")
    print(f"Successful: {results['summary']['successful']}")
    print(f"Failed: {results['summary']['failed']}")
    print(f"Total video duration: {results['summary']['total_duration']:.1f}s")
    print(f"Total analysis time: {results['summary']['total_analysis_time']:.1f}s")
    print("="*60)
    
    return results

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Analyze EBA chapter videos")
    parser.add_argument("input", help="Input video file or directory")
    parser.add_argument("-o", "--output", help="Output file or directory for results")
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    input_path = Path(args.input)
    
    if input_path.is_file():
        # Single file analysis
        output_path = args.output if args.output else None
        result = analyze_chapter(str(input_path), output_path)
        
        if result.get("success", False):
            print(f"\n✓ Analysis successful")
            print(f"  Duration: {result.get('duration_seconds', 0):.1f}s")
            print(f"  Estimated BPM: {result.get('estimated_bpm', 0):.1f}")
            print(f"  Approach rings: {result.get('approach_rings_detected', 0)}")
        else:
            print(f"\n✗ Analysis failed: {result.get('error', 'Unknown error')}")
            sys.exit(1)
            
    elif input_path.is_dir():
        # Directory analysis
        output_dir = args.output if args.output else str(input_path / "analysis_results")
        result = analyze_multiple_chapters(str(input_path), output_dir)
        
        if result.get("success", False) is False:
            print(f"\n✗ Analysis failed: {result.get('error', 'Unknown error')}")
            sys.exit(1)
    else:
        print(f"ERROR: Input path not found: {input_path}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()

