#!/usr/bin/env python3
"""
Unit tests for BGrid Python Library
Run with: python -m pytest test_bgrid.py
"""

import unittest
from bgrid import BGrid, Language, dd_to_bgrid, bgrid_to_dd

class TestBGrid(unittest.TestCase):
    def setUp(self):
        self.bgrid = BGrid()
    
    def test_coordinate_bounds(self):
        """Test that coordinates are within valid bounds"""
        # Valid coordinates
        self.bgrid.dd_to_bgrid(0, 0, 1)
        self.bgrid.dd_to_bgrid(90, 180, 1)
        self.bgrid.dd_to_bgrid(-90, -180, 1)
        
        # Invalid coordinates should raise ValueError
        with self.assertRaises(ValueError):
            self.bgrid.dd_to_bgrid(91, 0, 1)
    
    def test_round_trip(self):
        """Test round-trip conversion"""
        lat, lon = 40.7128, -74.0060
        coord = self.bgrid.dd_to_bgrid(lat, lon, 3)
        result = self.bgrid.bgrid_to_dd(coord.indices)
        
        # Original point should be within bounds
        (min_lat, min_lon), (max_lat, max_lon) = result['bounds']
        self.assertTrue(min_lat <= lat <= max_lat)
        self.assertTrue(min_lon <= lon <= max_lon)

if __name__ == "__main__":
    unittest.main()
