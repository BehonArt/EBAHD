#!/usr/bin/env python3
"""
Check if SEQ files are compressed

Looks for compression signatures (LZ77, Huffman, etc.)
"""

import sys
from pathlib import Path

def read_file(file_path: str) -> bytes:
    with open(file_path, 'rb') as f:
        return f.read()


def check_compression(data: bytes):
    """Check for compression signatures."""
    print("="*60)
    print("COMPRESSION CHECK")
    print("="*60)
    
    # LZ77 signatures
    if len(data) >= 4:
        # LZ77 0x10 (uncompressed size in header)
        if data[0] == 0x10:
            uncompressed_size = int.from_bytes(data[1:4], 'little')
            print(f"\n[!] Possible LZ77 compression:")
            print(f"    Signature: 0x10")
            print(f"    Uncompressed size: {uncompressed_size} bytes")
            print(f"    File size: {len(data)} bytes")
            if uncompressed_size > len(data):
                print(f"    [OK] Compressed (would expand to {uncompressed_size} bytes)")
            else:
                print(f"    [!] Uncompressed size <= file size (unlikely)")
    
    # Huffman signature
    if len(data) >= 4:
        if data[0] == 0x20 or data[0] == 0x24:
            print(f"\n[!] Possible Huffman compression:")
            print(f"    Signature: 0x{data[0]:02x}")
    
    # RL (Run-Length) signature
    if len(data) >= 4:
        if data[0] == 0x30:
            print(f"\n[!] Possible RL compression:")
            print(f"    Signature: 0x30")
    
    # Check entropy (compressed data has high entropy)
    byte_freq = {}
    for b in data:
        byte_freq[b] = byte_freq.get(b, 0) + 1
    
    # Calculate entropy (simplified)
    import math
    entropy = 0
    for count in byte_freq.values():
        p = count / len(data)
        if p > 0:
            entropy -= p * math.log2(p)
    
    print(f"\nEntropy analysis:")
    print(f"  Unique bytes: {len(byte_freq)}")
    print(f"  Most common byte: 0x{max(byte_freq.items(), key=lambda x: x[1])[0]:02x} ({max(byte_freq.values())} times)")
    print(f"  High entropy = likely compressed or encrypted")
    print(f"  Low entropy = likely uncompressed or structured data")
    
    # Check for repeating patterns (low entropy = structured)
    if len(byte_freq) < 50:
        print(f"  [OK] Low byte diversity - likely UNCOMPRESSED structured data")
    else:
        print(f"  [!] High byte diversity - might be compressed")


def main():
    if len(sys.argv) < 2:
        print("Usage: python check_compression.py <seq_file>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    data = read_file(file_path)
    
    print(f"File: {file_path}")
    print(f"Size: {len(data)} bytes")
    
    check_compression(data)


if __name__ == '__main__':
    main()

