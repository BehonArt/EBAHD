#!/usr/bin/env python3
"""
Generate a simple white approach ring texture.
This creates a PNG with a white circle outline on transparent background.
"""

from PIL import Image, ImageDraw
import os

def generate_approach_ring(output_path, size=256, line_width=8):
    """Generate a white circle outline texture"""
    # Create RGBA image with transparent background
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Draw white circle outline
    # Leave some padding to avoid edge clipping
    padding = line_width
    center = size // 2
    radius = center - padding
    
    # Draw filled circle for the ring (thick outline effect)
    # We'll draw a large circle and then erase the center
    outer_radius = radius
    inner_radius = radius - line_width
    
    # Draw outer circle
    draw.ellipse(
        (center - outer_radius, center - outer_radius,
         center + outer_radius, center + outer_radius),
        fill=(255, 255, 255, 255)
    )
    
    # Erase inner circle to create ring
    if inner_radius > 0:
        draw.ellipse(
            (center - inner_radius, center - inner_radius,
             center + inner_radius, center + inner_radius),
            fill=(0, 0, 0, 0)
        )
    
    # Save
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path, 'PNG')
    print(f"Generated approach ring texture: {output_path} ({size}x{size})")

if __name__ == "__main__":
    # Generate approach ring texture
    generate_approach_ring("assets/textures/notes/approach_ring.png", size=256, line_width=12)


