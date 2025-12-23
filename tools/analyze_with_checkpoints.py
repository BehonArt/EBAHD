#!/usr/bin/env python3
"""
Analysis script with checkpoint saving - saves progress every 60 seconds
and can resume from interruptions.
"""

import sys
import os
from pathlib import Path

# Add parent directory to path to import analyze_chapter
sys.path.insert(0, str(Path(__file__).parent.parent))

from tools.analyze_chapter import analyze_chapter

if __name__ == "__main__":
    if len(sys.argv) > 1:
        video_path = sys.argv[1]
        print("="*60)
        print("ANALYSIS WITH CHECKPOINT SAVING")
        print("="*60)
        print(f"Video: {video_path}")
        print(f"Checkpoints will be saved every 60 seconds")
        print(f"Progress can be resumed if interrupted")
        print("="*60)
        print()
        
        result = analyze_chapter(video_path)
        
        if "error" not in result:
            print("\n" + "="*60)
            print("ANALYSIS COMPLETE!")
            print("="*60)
        else:
            print(f"\nError: {result['error']}")
    else:
        print("Usage: python analyze_with_checkpoints.py <video_file>")
        print("Example: python analyze_with_checkpoints.py analysis_out/chapters/01_walkie_talkie_man.mp4")


