"""
BGrid Coordinate System Library for Python
===========================================
A hierarchical coordinate system for referencing locations through 
divisions of 2048 parcels per level, compatible with BIP39 words.

Author: BGrid System
License: MIT
"""

import json
import math
from typing import List, Tuple, Dict, Optional, Union, Iterable
from dataclasses import dataclass
from pathlib import Path
from enum import Enum

VERSION = "0.1.0"
SUPPORTED_LANGS = ["en", "es", "fr", "pt", "zh"]


class Language(Enum):
    """Supported BIP39 languages"""
    ENGLISH = 'en'
    SPANISH = 'es'
    FRENCH = 'fr'
    PORTUGUESE = 'pt'
    CHINESE = 'zh'
    

def _divisors_for_level(level: int) -> Tuple[int, int]:
    if level % 2 == 1:
        return 64, 32
    return 32, 64


def is_supported_language(lang_code: str) -> bool:
    return lang_code in SUPPORTED_LANGS


def _default_bip39_dir() -> Path:
    return Path(__file__).resolve().parent / "bip39-wordlist"


def load_language(lang_code: str, base_path: Optional[Union[str, Path]] = None) -> List[str]:
    if not is_supported_language(lang_code):
        raise ValueError(f"Unsupported language: {lang_code}")
    base = Path(base_path) if base_path else _default_bip39_dir()
    json_file = base / f"bip39-{lang_code}.json"
    if not json_file.exists():
        raise FileNotFoundError(f"BIP39 wordlist not found: {json_file}")
    with open(json_file, "r", encoding="utf-8") as f:
        words = json.load(f)
    if not isinstance(words, list) or len(words) != 2048:
        raise ValueError(f"Invalid wordlist for {lang_code}: expected 2048 words")
    return words


def load_languages(langs: Optional[Iterable[str]] = None,
                   base_path: Optional[Union[str, Path]] = None) -> Dict[str, List[str]]:
    if langs is None:
        langs = SUPPORTED_LANGS
    result: Dict[str, List[str]] = {}
    for lang_code in langs:
        try:
            result[lang_code] = load_language(lang_code, base_path)
        except Exception:
            continue
    return result


def number_to_word(number: int, words: List[str]) -> Optional[str]:
    if not isinstance(words, list) or len(words) != 2048:
        return None
    if not isinstance(number, int) or number < 1 or number > 2048:
        return None
    return words[number - 1]


def word_to_number(word: str, words: List[str]) -> Optional[int]:
    if not isinstance(words, list) or len(words) != 2048:
        return None
    if not word:
        return None
    try:
        idx = words.index(str(word).lower())
    except ValueError:
        return None
    return idx + 1


def grid_to_display(grid_array: List[int], mode: str = "numbers",
                    words: Optional[List[str]] = None) -> str:
    if not isinstance(grid_array, list):
        return ""
    if mode == "words":
        if not isinstance(words, list):
            raise ValueError("words array required for words mode")
        return ",".join(number_to_word(n, words) or "" for n in grid_array)
    return ",".join(str(n) for n in grid_array)


@dataclass
class BGridCoordinate:
    """Represents a BGrid coordinate with its properties"""
    indices: List[int]
    level: int
    center_lat: float
    center_lon: float
    bounds: Tuple[Tuple[float, float], Tuple[float, float]]  # ((min_lat, min_lon), (max_lat, max_lon))
    
    def to_words(self, language: Language = Language.ENGLISH, bgrid: Optional['BGrid'] = None) -> List[str]:
        """Convert indices to BIP39 words"""
        if bgrid is None:
            bgrid = BGrid()
        return bgrid.indices_to_words(self.indices, language)
    
    def to_string(self, use_words: bool = False, language: Language = Language.ENGLISH, 
                  bgrid: Optional['BGrid'] = None) -> str:
        """Get string representation"""
        if use_words:
            words = self.to_words(language, bgrid)
            return ','.join(words)
        return ','.join(map(str, self.indices))
    
    def __str__(self):
        return f"BGrid({','.join(map(str, self.indices))}) @ ({self.center_lat:.6f}, {self.center_lon:.6f})"


class BGrid:
    """
    BGrid Coordinate System
    
    A hierarchical coordinate system that divides the Earth into a grid
    with 2048 parcels per level, compatible with BIP39 word lists.
    """
    
    def __init__(self, load_languages: Optional[List[Language]] = None,
                 bip39_dir: Optional[Union[str, Path]] = None):
        """
        Initialize BGrid system
        
        Args:
            load_languages: List of languages to load BIP39 words for (default: English only)
            bip39_dir: Directory containing BIP39 JSON files (default: current directory)
        """
        self.max_level = 4
        self.bip39_words: Dict[str, List[str]] = {}
        self.bip39_dir = Path(bip39_dir) if bip39_dir else _default_bip39_dir()
        
        # Load requested languages
        if load_languages is None:
            load_languages = [Language.ENGLISH]
        
        for lang in load_languages:
            self.load_language(lang)
    
    def load_language(self, language: Language) -> bool:
        """
        Load BIP39 words for a specific language
        
        Args:
            language: Language enum value
            
        Returns:
            True if loaded successfully, False otherwise
        """
        lang_code = language.value
        
        try:
            words = load_language(lang_code, self.bip39_dir)
            self.bip39_words[lang_code] = words
            return True
        except Exception as e:
            print(f"Error loading language {language.name}: {e}")
            return False
    
    def dd_to_bgrid(self, lat: float, lon: float, level: int = 4) -> BGridCoordinate:
        """
        Convert decimal degrees coordinates to BGrid format
        
        Args:
            lat: Latitude in decimal degrees (-90 to 90)
            lon: Longitude in decimal degrees (-180 to 180)
            level: Depth level (1 to 4)
            
        Returns:
            BGridCoordinate object with all coordinate information
            
        Example:
            >>> bgrid = BGrid()
            >>> coord = bgrid.dd_to_bgrid(40.7128, -74.0060, level=3)
            >>> print(coord)  # BGrid coordinate for New York City
        """
        if not -90 <= lat <= 90:
            raise ValueError(f"Latitude must be between -90 and 90, got {lat}")
        if not -180 <= lon <= 180:
            raise ValueError(f"Longitude must be between -180 and 180, got {lon}")
        if not 1 <= level <= self.max_level:
            raise ValueError(f"Level must be between 1 and {self.max_level}, got {level}")
        
        # Normalize coordinates
        x = (lon + 180) / 360  # 0 to 1
        y = (90 - lat) / 180   # 0 to 1 (inverted so north is at top)
        
        indices = []
        
        for i in range(1, level + 1):
            divisor_lon, divisor_lat = _divisors_for_level(i)
            
            # Calculate column and row
            col = int(x * divisor_lon)
            row = int(y * divisor_lat)
            
            # Ensure we don't exceed bounds due to floating point
            col = min(col, divisor_lon - 1)
            row = min(row, divisor_lat - 1)
            
            # Calculate index (1-based)
            index = row * divisor_lon + col + 1
            indices.append(index)
            
            # Update for next level (zoom into the selected cell)
            x = (x * divisor_lon) - col
            y = (y * divisor_lat) - row
        
        # Get the bounds and center of the final cell
        bounds_info = self.bgrid_to_dd(indices)
        
        return BGridCoordinate(
            indices=indices,
            level=level,
            center_lat=bounds_info['center'][0],
            center_lon=bounds_info['center'][1],
            bounds=bounds_info['bounds']
        )
    
    def bgrid_to_dd(self, indices: List[int]) -> Dict:
        """
        Convert BGrid indices to decimal degrees coordinates
        
        Args:
            indices: List of BGrid indices (1 to 2048 each)
            
        Returns:
            Dictionary with center coordinates and bounds
            
        Example:
            >>> bgrid = BGrid()
            >>> result = bgrid.bgrid_to_dd([1234, 567, 89])
            >>> print(result['center'])  # (lat, lon) tuple
        """
        min_lon, max_lon = -180, 180
        min_lat, max_lat = -90, 90
        
        for i, index in enumerate(indices):
            if not 1 <= index <= 2048:
                raise ValueError(f"Index must be between 1 and 2048, got {index}")
            
            # Convert to 0-based index
            idx = index - 1
            level = i + 1
            
            divisor_lon, divisor_lat = _divisors_for_level(level)
            
            # Calculate column and row
            col = idx % divisor_lon
            row = idx // divisor_lon
            
            # Update bounds
            lon_width = (max_lon - min_lon) / divisor_lon
            lat_height = (max_lat - min_lat) / divisor_lat
            
            min_lon = min_lon + col * lon_width
            max_lon = min_lon + lon_width
            
            # For latitude, we go from top (90°) to bottom (-90°)
            new_max_lat = max_lat - row * lat_height
            new_min_lat = new_max_lat - lat_height
            min_lat = new_min_lat
            max_lat = new_max_lat
        
        return {
            'center': ((min_lat + max_lat) / 2, (min_lon + max_lon) / 2),
            'bounds': ((min_lat, min_lon), (max_lat, max_lon)),
            'level': len(indices)
        }
    
    def indices_to_words(self, indices: List[int], language: Language = Language.ENGLISH) -> List[str]:
        """
        Convert BGrid indices to BIP39 words
        
        Args:
            indices: List of BGrid indices (1 to 2048)
            language: Language for BIP39 words
            
        Returns:
            List of BIP39 words
            
        Example:
            >>> bgrid = BGrid()
            >>> words = bgrid.indices_to_words([1234, 567], Language.ENGLISH)
            >>> print(words)  # ['word1234', 'word567']
        """
        lang_code = language.value
        
        if lang_code not in self.bip39_words:
            if not self.load_language(language):
                raise ValueError(f"Language {language.name} not available")
        
        words = self.bip39_words[lang_code]
        result = []
        
        for index in indices:
            if not 1 <= index <= 2048:
                raise ValueError(f"Index must be between 1 and 2048, got {index}")
            result.append(words[index - 1])  # Convert to 0-based index
        
        return result
    
    def words_to_indices(self, words: List[str], language: Language = Language.ENGLISH) -> List[int]:
        """
        Convert BIP39 words to BGrid indices
        
        Args:
            words: List of BIP39 words
            language: Language of the BIP39 words
            
        Returns:
            List of BGrid indices (1 to 2048)
            
        Example:
            >>> bgrid = BGrid()
            >>> indices = bgrid.words_to_indices(['abandon', 'ability'], Language.ENGLISH)
            >>> print(indices)  # [1, 2]
        """
        lang_code = language.value
        
        if lang_code not in self.bip39_words:
            if not self.load_language(language):
                raise ValueError(f"Language {language.name} not available")
        
        word_list = self.bip39_words[lang_code]
        indices = []
        
        for word in words:
            try:
                index = word_list.index(word.lower()) + 1  # Convert to 1-based index
                indices.append(index)
            except ValueError:
                raise ValueError(f"Word '{word}' not found in {language.name} BIP39 list")
        
        return indices
    
    def parse_bgrid_string(self, bgrid_str: str, language: Language = Language.ENGLISH) -> BGridCoordinate:
        """
        Parse a BGrid string (numbers or words) to BGridCoordinate
        
        Args:
            bgrid_str: String like "1234,567,89" or "abandon,ability,able"
            language: Language if using words
            
        Returns:
            BGridCoordinate object
            
        Example:
            >>> bgrid = BGrid()
            >>> coord = bgrid.parse_bgrid_string("1234,567,89")
            >>> print(coord.center_lat, coord.center_lon)
        """
        parts = bgrid_str.strip().split(',')
        
        # Try to parse as numbers first
        try:
            indices = [int(p.strip()) for p in parts]
        except ValueError:
            # Parse as words
            indices = self.words_to_indices([p.strip() for p in parts], language)
        
        result = self.bgrid_to_dd(indices)
        
        return BGridCoordinate(
            indices=indices,
            level=len(indices),
            center_lat=result['center'][0],
            center_lon=result['center'][1],
            bounds=result['bounds']
        )
    
    def get_area_km2(self, level: int) -> float:
        """
        Get approximate area in km² for a cell at given level
        
        Args:
            level: BGrid level (1 to 4)
            
        Returns:
            Approximate area in square kilometers
        """
        earth_surface_km2 = 510_072_000  # Earth's surface area in km²
        
        area = earth_surface_km2
        for i in range(1, level + 1):
            area /= 2048  # Each level divides into 2048 cells
        
        return area


# JS-style helpers for parity with bgrid-js
def coords_to_bgrid(lat: float, lon: float, levels: int) -> List[int]:
    bgrid = BGrid(load_languages=[])
    return bgrid.dd_to_bgrid(lat, lon, levels).indices


def bgrid_to_cell(bgrid_array: List[int]) -> Dict[str, Union[float, Tuple[Tuple[float, float], Tuple[float, float]]]]:
    if not isinstance(bgrid_array, list):
        raise ValueError("bgrid_array must be a list")
    bgrid = BGrid(load_languages=[])
    result = bgrid.bgrid_to_dd(bgrid_array)
    return {
        "lat": result["center"][0],
        "lon": result["center"][1],
        "bounds": result["bounds"],
    }


def get_grid_cells(level: int, parent_grid: Optional[List[int]] = None, max_level: int = 4) -> List[Dict]:
    if parent_grid is None:
        parent_grid = []
    cells: List[Dict] = []
    if level > max_level:
        return cells
    divisor_lon, divisor_lat = _divisors_for_level(level)
    total = divisor_lon * divisor_lat
    bgrid = BGrid(load_languages=[])
    for i in range(1, total + 1):
        grid = [*parent_grid, i]
        cell = bgrid.bgrid_to_dd(grid)
        cells.append({
            "index": i,
            "grid": grid,
            "center": {"lat": cell["center"][0], "lon": cell["center"][1]},
            "bounds": cell["bounds"],
        })
    return cells


# Convenience functions
def dd_to_bgrid(lat: float, lon: float, level: int = 4, 
                use_words: bool = False, language: Language = Language.ENGLISH) -> str:
    """
    Quick conversion from DD to BGrid string
    
    Example:
        >>> dd_to_bgrid(40.7128, -74.0060, level=2)
        '1234,567'
        >>> dd_to_bgrid(40.7128, -74.0060, level=2, use_words=True)
        'abandon,ability'
    """
    bgrid = BGrid([language] if use_words else [])
    coord = bgrid.dd_to_bgrid(lat, lon, level)
    return coord.to_string(use_words, language, bgrid)


def bgrid_to_dd(bgrid_str: str, language: Language = Language.ENGLISH) -> Tuple[float, float]:
    """
    Quick conversion from BGrid string to DD coordinates
    
    Example:
        >>> bgrid_to_dd("1234,567,89")
        (40.7128, -74.0060)
    """
    bgrid = BGrid([language])
    coord = bgrid.parse_bgrid_string(bgrid_str, language)
    return (coord.center_lat, coord.center_lon)


# Example usage
if __name__ == "__main__":
    # Initialize BGrid system
    bgrid = BGrid(load_languages=[Language.ENGLISH, Language.SPANISH])
    
    # Example 1: Convert coordinates to BGrid
    print("Example 1: DD to BGrid")
    print("-" * 40)
    
    # New York City coordinates
    lat, lon = 40.7128, -74.0060
    
    for level in range(1, 5):
        coord = bgrid.dd_to_bgrid(lat, lon, level)
        print(f"Level {level}: {coord}")
        print(f"  Numbers: {coord.to_string()}")
        if Language.ENGLISH in Language:
            print(f"  Words (EN): {coord.to_string(use_words=True, language=Language.ENGLISH, bgrid=bgrid)}")
        print(f"  Area: ~{bgrid.get_area_km2(level):.2f} km²")
        print()
    
    # Example 2: Convert BGrid back to coordinates
    print("\nExample 2: BGrid to DD")
    print("-" * 40)
    
    bgrid_str = "1234,567,89"
    coord = bgrid.parse_bgrid_string(bgrid_str)
    print(f"BGrid: {bgrid_str}")
    print(f"Center: ({coord.center_lat:.6f}, {coord.center_lon:.6f})")
    print(f"Bounds: {coord.bounds}")
    
    # Example 3: Working with words
    print("\nExample 3: BIP39 Words")
    print("-" * 40)
    
    # Convert indices to words
    indices = [1, 2, 3]
    words = bgrid.indices_to_words(indices, Language.ENGLISH)
    print(f"Indices {indices} -> Words: {words}")
    
    # Convert words back to indices
    indices_back = bgrid.words_to_indices(words, Language.ENGLISH)
    print(f"Words {words} -> Indices: {indices_back}")
    
    # Example 4: Quick functions
    print("\nExample 4: Quick Functions")
    print("-" * 40)
    
    # Quick conversion
    bgrid_str = dd_to_bgrid(51.5074, -0.1278, level=3)  # London
    print(f"London at level 3: {bgrid_str}")
    
    # Convert back
    lat_back, lon_back = bgrid_to_dd(bgrid_str)
    print(f"Back to DD: ({lat_back:.6f}, {lon_back:.6f})")
