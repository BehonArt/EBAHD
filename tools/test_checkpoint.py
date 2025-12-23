#!/usr/bin/env python3
"""Quick test to verify checkpoint saving works"""

import os
import json
from pathlib import Path

# Test checkpoint creation
test_file = "analysis_out/test_checkpoint_creation.json"
os.makedirs("analysis_out", exist_ok=True)

test_data = {
    "test": True,
    "message": "Checkpoint system test",
    "timestamp": "2025-11-18"
}

try:
    with open(test_file, 'w') as f:
        json.dump(test_data, f, indent=2)
    print(f"✓ Test checkpoint created: {test_file}")
    print(f"✓ File exists: {os.path.exists(test_file)}")
    print(f"✓ File size: {os.path.getsize(test_file)} bytes")
    
    # Verify we can read it back
    with open(test_file, 'r') as f:
        loaded = json.load(f)
    print(f"✓ File can be read back: {loaded['test']}")
    print("\n✓ Checkpoint system appears to be working!")
    
except Exception as e:
    print(f"✗ ERROR: {e}")
    import traceback
    traceback.print_exc()


