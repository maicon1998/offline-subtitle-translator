"""Command-line interface"""

import logging
import argparse
import sys
from pathlib import Path

import pysubs2

from src.subtitle_manager import SubtitleManager
from src.supported_languages import language_codes, language_codes_table

# Silence the noisy logs when translating .ass files.
logging.disable(logging.CRITICAL)


def validate_file(path: str) -> Path:
    """Check if file exists and has a subtitle extension."""
    file_path = Path(path)

    # collect all valid subtitle file extensions supported by pysubs2.
    subtitle_extensions = set()
    for extension in pysubs2.formats.FILE_EXTENSION_TO_FORMAT_IDENTIFIER:
        subtitle_extensions.add(extension)

    if not file_path.exists():
        print(f"✗ Error: File '{path}' not found.")
        sys.exit(1)

    if file_path.suffix.lower() not in subtitle_extensions:
        print(
            f"⚠ Warning: '{file_path.suffix}' may not be a supported subtitle format."
        )
        sys.exit(1)

    return file_path


def main() -> int:
    """Entry point for the CLI. Returns exit code."""

    parser = argparse.ArgumentParser(
        description="Offline subtitle translator using Argos Translate."
    )

    # codes command
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    subparsers.add_parser("codes", help="Show supported language codes")

    # translate command
    translate = subparsers.add_parser("translate", help="Translate subtitle file")
    translate.add_argument(
        "-i",
        "--input",
        required=True,
        help="Input subtitle file (.srt, .ass, .ssa, .vtt, etc.)",
    )
    translate.add_argument(
        "-o", "--output", help="Output subtitle file (default: auto-generated)"
    )
    translate.add_argument(
        "-s", "--source", required=True, help="Source language code (e.g., fr)"
    )
    translate.add_argument(
        "-t", "--target", required=True, help="Target language code (e.g., en)"
    )

    args = parser.parse_args()

    match args.command:
        # command: codes
        case "codes":
            print(language_codes_table())
            return 0
        # command: translate
        case "translate":
            # validate input file
            input_path = validate_file(args.input)
            # validate language codes
            if args.source not in language_codes:
                print(f"✗ Error: Unsupported source code '{args.source}'")
                print("   Run 'python main.py codes' to see all supported codes.")
                return 1
            if args.target not in language_codes:
                print(f"✗ Error: Unsupported target code '{args.target}'")
                print("   Run 'python main.py codes' to see all supported codes.")
                return 1
            # perform translation
            try:
                manager = SubtitleManager(str(input_path))
                manager.translate(args.source, args.target)
                manager.save(args.output)
            except Exception as e:
                print(f"✗ Translation failed: {e}")
                return 1

            print("✓ Translation completed successfully.")
            return 0
        case _:
            print(parser.print_help())
            return 0
