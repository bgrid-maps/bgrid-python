"""
Setup script for BGrid Python Library
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="bgrid",
    version="1.0.0",
    author="BGrid",
    author_email="info@bgrid.org",
    description="Hierarchical coordinate system with BIP39 word encoding",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/bgrid-maps/bgrid-python",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Topic :: Scientific/Engineering :: GIS",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.7",
    install_requires=[],  # No dependencies required
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=22.0.0",
            "mypy>=0.991",
            "flake8>=4.0.0",
        ],
        "viz": [
            "folium>=0.14.0",
            "matplotlib>=3.5.0",
        ],
        "geo": [
            "geopy>=2.3.0",
            "shapely>=2.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "bgrid=bgrid:main",
        ],
    },
    include_package_data=True,
    package_data={
        "bgrid": ["bip39-*.json"],
    },
    zip_safe=False,
)