#!/usr/bin/env python3
"""
Python equivalent of bgrid-js/example.html
"""

import json
from pathlib import Path

from bgrid import coords_to_bgrid, bgrid_to_cell, load_language, grid_to_display


def main() -> None:
    grid = coords_to_bgrid(40.4168, -3.7038, 4)
    cell = bgrid_to_cell(grid)

    base_path = Path(__file__).resolve().parent / "bip39-wordlist"
    words = load_language("en", base_path)

    output = [
        "grid: " + json.dumps(grid),
        "center: " + json.dumps({"lat": cell["lat"], "lon": cell["lon"]}),
        "words: " + grid_to_display(grid, mode="words", words=words),
    ]
    print("\n".join(output))


if __name__ == "__main__":
    main()
