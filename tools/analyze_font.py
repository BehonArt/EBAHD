#!/usr/bin/env python3
"""
Analyze the extracted font10x11.bmp to determine character layout and mapping.
"""

import sys
from PIL import Image
import os

def analyze_font(font_path):
    """Analyze the font bitmap to determine layout."""
    if not os.path.exists(font_path):
        print(f"Error: Font file not found: {font_path}")
        return
    
    print(f"Loading font: {font_path}")
    img = Image.open(font_path)
    width, height = img.size
    print(f"Image size: {width}x{height} pixels")
    print(f"Image mode: {img.mode}")
    
    # Convert to RGBA if needed
    if img.mode != 'RGBA':
        img = img.convert('RGBA')
    
    # Based on name "font10x11", characters are likely 10 pixels wide, 11 pixels tall
    char_width = 10
    char_height = 11
    
    chars_per_row = width // char_width
    chars_per_col = height // char_height
    total_chars = chars_per_row * chars_per_col
    
    print(f"\nAssuming character size: {char_width}x{char_height}")
    print(f"Characters per row: {chars_per_row}")
    print(f"Characters per column: {chars_per_col}")
    print(f"Total character slots: {total_chars}")
    
    # Try to identify which characters are present
    # Common ASCII order: space, !, ", #, $, %, &, ', (, ), *, +, ,, -, ., /, 0-9, :, ;, <, =, >, ?, @, A-Z, [, \, ], ^, _, `, a-z, {, |, }, ~
    ascii_chars = " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~"
    
    print(f"\nAnalyzing character slots...")
    non_empty_chars = []
    
    for row in range(chars_per_col):
        for col in range(chars_per_row):
            char_index = row * chars_per_row + col
            x = col * char_width
            y = row * char_height
            
            # Check if this character slot has any non-transparent pixels
            has_content = False
            for py in range(char_height):
                for px in range(char_width):
                    if x + px < width and y + py < height:
                        pixel = img.getpixel((x + px, y + py))
                        if len(pixel) >= 4 and pixel[3] > 0:  # Has alpha > 0
                            has_content = True
                            break
                if has_content:
                    break
            
            if has_content:
                char_code = char_index
                if char_index < len(ascii_chars):
                    char_display = ascii_chars[char_index]
                else:
                    char_display = f"\\u{char_index:04X}"
                non_empty_chars.append((char_index, char_display, x, y))
    
    print(f"\nFound {len(non_empty_chars)} non-empty character slots:")
    for idx, (char_index, char_display, x, y) in enumerate(non_empty_chars[:50]):  # Show first 50
        print(f"  Slot {char_index:3d}: '{char_display}' at ({x:3d}, {y:3d})")
    if len(non_empty_chars) > 50:
        print(f"  ... and {len(non_empty_chars) - 50} more")
    
    # Save a preview image showing character grid
    preview_path = font_path.replace('.bmp', '_preview.png')
    preview = img.copy()
    from PIL import ImageDraw, ImageFont
    draw = ImageDraw.Draw(preview)
    
    # Draw grid lines
    for x in range(0, width, char_width):
        draw.line([(x, 0), (x, height)], fill=(255, 0, 0, 128), width=1)
    for y in range(0, height, char_height):
        draw.line([(0, y), (width, y)], fill=(255, 0, 0, 128), width=1)
    
    preview.save(preview_path)
    print(f"\nSaved preview with grid: {preview_path}")
    
    # Generate character mapping info
    print(f"\nCharacter mapping (for C++ code):")
    print("// Character to UV mapping")
    print("struct CharMapping {")
    print("    int codepoint;")
    print("    int x, y;  // Position in bitmap")
    print("};")
    print("")
    print("static const CharMapping char_map[] = {")
    for char_index, char_display, x, y in non_empty_chars[:100]:  # First 100
        if char_display == "'":
            char_display = "\\'"
        elif char_display == "\\":
            char_display = "\\\\"
        print(f"    {{ {char_index}, {x}, {y} }},  // '{char_display}'")
    print("};")

if __name__ == "__main__":
    font_path = "assets/fonts/original/font10x11.bmp"
    if len(sys.argv) > 1:
        font_path = sys.argv[1]
    
    analyze_font(font_path)



















