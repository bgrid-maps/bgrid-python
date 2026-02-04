#!/usr/bin/env python3
"""
BGrid Command Line Interface
"""

import argparse
import sys
from bgrid import dd_to_bgrid, bgrid_to_dd, Language

def main():
    parser = argparse.ArgumentParser(description='BGrid CLI Tool')
    subparsers = parser.add_subparsers(dest='command')
    
    # Encode command
    encode = subparsers.add_parser('encode', help='Encode coordinates')
    encode.add_argument('lat', type=float)
    encode.add_argument('lon', type=float)
    encode.add_argument('--level', type=int, default=4)
    encode.add_argument('--words', action='store_true', help='Output BIP39 words instead of numbers')
    encode.add_argument('--lang', type=str, default=Language.ENGLISH.value,
                        choices=[l.value for l in Language], help='Language for BIP39 words')
    
    # Decode command
    decode = subparsers.add_parser('decode', help='Decode BGrid')
    decode.add_argument('bgrid', type=str)
    decode.add_argument('--lang', type=str, default=Language.ENGLISH.value,
                        choices=[l.value for l in Language], help='Language for BIP39 words')
    
    args = parser.parse_args()
    
    if args.command == 'encode':
        language = Language(args.lang)
        print(dd_to_bgrid(args.lat, args.lon, args.level, use_words=args.words, language=language))
    elif args.command == 'decode':
        language = Language(args.lang)
        lat, lon = bgrid_to_dd(args.bgrid, language=language)
        print(f"{lat}, {lon}")
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
