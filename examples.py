#!/usr/bin/env python3
"""
BGrid Library - Usage Examples
===============================
"""

from bgrid import BGrid, Language, dd_to_bgrid, bgrid_to_dd

def example_basic():
    """Basic usage example"""
    # Initialize BGrid
    bgrid = BGrid()
    
    # Convert coordinates
    lat, lon = 40.7128, -74.0060  # NYC
    coord = bgrid.dd_to_bgrid(lat, lon, level=3)
    print(f"NYC Level 3: {coord.to_string()}")
    
    # Convert back
    result = bgrid.bgrid_to_dd(coord.indices)
    print(f"Center: {result['center']}")

if __name__ == "__main__":
    example_basic()
