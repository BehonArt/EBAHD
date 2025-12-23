#!/usr/bin/env python3
"""
Sequential song analysis script - processes all songs in order,
resuming from checkpoints where available. Uses safeguards to prevent overload.
"""

import sys
import os
import json
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Use fast version for better performance
try:
    from tools.analyze_chapter_fast import analyze_chapter
except ImportError:
    from tools.analyze_chapter import analyze_chapter

def check_song_status(song_num: int) -> dict:
    """Check if a song is complete or has a checkpoint"""
    chapters_dir = Path("analysis_out/chapters")
    checkpoint_file = Path(f"analysis_out/{song_num:02d}_*_checkpoint.json")
    
    # Find checkpoint file
    checkpoint_files = list(Path("analysis_out").glob(f"{song_num:02d}_*_checkpoint.json"))
    analysis_files = list(Path("analysis_out").glob(f"{song_num:02d}_*_analysis.json"))
    
    # Check if analysis is complete
    if analysis_files:
        return {"status": "complete", "analysis_file": str(analysis_files[0])}
    
    # Check if checkpoint exists
    if checkpoint_files:
        try:
            with open(checkpoint_files[0], 'r') as f:
                checkpoint = json.load(f)
                if checkpoint.get("complete", False):
                    return {"status": "complete", "checkpoint_file": str(checkpoint_files[0])}
                else:
                    last_frame = checkpoint.get("last_frame", 0)
                    total_frames = checkpoint.get("total_frames", 1)
                    progress = (last_frame / total_frames * 100) if total_frames > 0 else 0
                    return {
                        "status": "in_progress",
                        "checkpoint_file": str(checkpoint_files[0]),
                        "progress": progress,
                        "last_frame": last_frame,
                        "total_frames": total_frames
                    }
        except Exception as e:
            print(f"  Warning: Could not read checkpoint: {e}")
            return {"status": "not_started"}
    
    return {"status": "not_started"}


def find_song_file(song_num: int) -> Path:
    """Find the video file for a song number"""
    chapters_dir = Path("analysis_out/chapters")
    pattern = f"{song_num:02d}_*.mp4"
    files = list(chapters_dir.glob(pattern))
    if files:
        return files[0]
    return None


def main():
    print("="*70)
    print("SEQUENTIAL SONG ANALYSIS - WITH SAFEGUARDS")
    print("="*70)
    print("Processing songs 01-17 in order")
    print("Checkpoints saved every 60 seconds")
    print("Can resume from interruptions")
    print("="*70)
    print()
    
    results = []
    total_songs = 17
    
    for song_num in range(1, total_songs + 1):
        print(f"\n{'='*70}")
        print(f"SONG {song_num:02d} / {total_songs}")
        print(f"{'='*70}")
        
        # Check current status
        status = check_song_status(song_num)
        print(f"Status: {status['status']}")
        
        if status['status'] == "complete":
            print(f"  ✓ Song {song_num:02d} already complete - skipping")
            # Try to load existing analysis
            if "analysis_file" in status:
                try:
                    with open(status["analysis_file"], 'r') as f:
                        result = json.load(f)
                        results.append(result)
                        print(f"  Loaded existing analysis")
                except:
                    pass
            continue
        
        # Find video file
        video_file = find_song_file(song_num)
        if not video_file:
            print(f"  ✗ Video file not found for song {song_num:02d}")
            continue
        
        print(f"  Video: {video_file.name}")
        
        if status['status'] == "in_progress":
            progress = status.get('progress', 0)
            print(f"  Resuming from {progress:.1f}% complete")
            print(f"  Last frame: {status.get('last_frame', 0)}/{status.get('total_frames', 0)}")
        
        # Analyze the song (will resume from checkpoint if exists)
        print(f"\n  Starting analysis...")
        result = analyze_chapter(str(video_file))
        
        if "error" in result:
            print(f"  ✗ Error analyzing song {song_num:02d}: {result['error']}")
            continue
        
        # Save analysis result
        output_file = f"analysis_out/{video_file.stem}_analysis.json"
        os.makedirs("analysis_out", exist_ok=True)
        with open(output_file, "w") as f:
            json.dump(result, f, indent=2)
        
        print(f"  ✓ Analysis complete!")
        print(f"  Results saved to: {output_file}")
        
        results.append(result)
        
        # Clean up checkpoint file after successful completion
        checkpoint_file = f"analysis_out/{video_file.stem}_checkpoint.json"
        if os.path.exists(checkpoint_file):
            try:
                os.remove(checkpoint_file)
                print(f"  Checkpoint file cleaned up")
            except:
                pass
        
        print(f"\n  Progress: {len(results)}/{total_songs} songs completed")
    
    # Save combined results
    if results:
        combined_output = {
            "analysis_date": "2025-01-20",
            "source_video": "reference/eba_normal__fullplaythrough.mp4",
            "total_songs": len(results),
            "songs": results
        }
        
        output_file = "analysis_out/all_songs_analysis.json"
        with open(output_file, "w") as f:
            json.dump(combined_output, f, indent=2)
        
        print(f"\n{'='*70}")
        print("BATCH ANALYSIS COMPLETE!")
        print(f"{'='*70}")
        print(f"Analyzed {len(results)} songs")
        print(f"Combined results saved to: {output_file}")
    else:
        print("\nNo songs were analyzed.")


if __name__ == "__main__":
    main()

