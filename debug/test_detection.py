#!/usr/bin/env python3
"""
Test single image detection to debug the build plate detection
"""

import cv2
import numpy as np
import sys
from pathlib import Path

def test_single_image(image_path):
    """Test build plate detection on a single image"""
    print(f"Testing image: {image_path}")
    
    # Read image
    img = cv2.imread(image_path)
    if img is None:
        print(f"Could not read image: {image_path}")
        return
    
    print(f"Image dimensions: {img.shape}")
    
    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Apply blur
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    
    # Edge detection with very sensitive settings
    edges = cv2.Canny(blurred, 20, 80)
    
    # Find contours
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    print(f"Found {len(contours)} total contours")
    
    # Sort contours by area
    contours_with_area = [(cv2.contourArea(c), c) for c in contours]
    contours_with_area.sort(key=lambda x: x[0], reverse=True)
    
    print("Top 10 contours by area:")
    for i, (area, contour) in enumerate(contours_with_area[:10]):
        # Basic shape analysis
        epsilon = 0.05 * cv2.arcLength(contour, True)
        approx = cv2.approxPolyDP(contour, epsilon, True)
        
        # Bounding rectangle
        rect = cv2.minAreaRect(contour)
        width, height = rect[1]
        if height > 0:
            aspect_ratio = width / height
        else:
            aspect_ratio = float('inf')
            
        print(f"  {i+1}: Area={area:.0f}, Vertices={len(approx)}, AspectRatio={aspect_ratio:.2f}")
    
    # Try to find any large rectangular contour
    min_area = 1000
    candidates = []
    
    for area, contour in contours_with_area:
        if area < min_area:
            break
            
        epsilon = 0.05 * cv2.arcLength(contour, True)
        approx = cv2.approxPolyDP(contour, epsilon, True)
        
        if len(approx) >= 4:
            rect = cv2.minAreaRect(contour)
            width, height = rect[1]
            aspect_ratio = max(width, height) / max(min(width, height), 1) if min(width, height) > 0 else float('inf')
            
            if aspect_ratio <= 5.0:  # Very lenient
                candidates.append((area, contour, aspect_ratio, len(approx)))
                
    print(f"\nFound {len(candidates)} potential build plate candidates:")
    for i, (area, contour, aspect_ratio, vertices) in enumerate(candidates[:5]):
        print(f"  Candidate {i+1}: Area={area:.0f}, AspectRatio={aspect_ratio:.2f}, Vertices={vertices}")
        
        # Calculate center
        M = cv2.moments(contour)
        if M['m00'] != 0:
            center_x = M['m10'] / M['m00']
            center_y = M['m01'] / M['m00']
            print(f"    Center: ({center_x:.1f}, {center_y:.1f})")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python test_detection.py <image_path>")
        sys.exit(1)
    
    test_single_image(sys.argv[1])