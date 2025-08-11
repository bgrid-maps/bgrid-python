#!/usr/bin/env python3
"""
BGrid Command Line Interface
"""

import argparse
import sys
from bgrid import dd_to_bgrid, bgrid_to_dd

def main():
    parser = argparse.ArgumentParser(description='BGrid CLI Tool')
    subparsers = parser.add_subparsers(dest='command')
    
    # Encode command
    encode = subparsers.add_parser('encode', help='Encode coordinates')
    encode.add_argument('lat', type=float)
    encode.add_argument('lon', type=float)
    encode.add_argument('--level', type=int, default=4)
    
    # Decode command
    decode = subparsers.add_parser('decode', help='Decode BGrid')
    decode.add_argument('bgrid', type=str)
    
    args = parser.parse_args()
    
    if args.command == 'encode':
        print(dd_to_bgrid(args.lat, args.lon, args.level))
    elif args.command == 'decode':
        lat, lon = bgrid_to_dd(args.bgrid)
        print(f"{lat}, {lon}")
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
