import argparse
import logging
import sys
from pathlib import Path

from log.config import log_config
from subtitle.exceptions import SaveError, SubtitleLoadError
from subtitle.manager import SubtitleManager
from translation.exceptions import FetchPackageError, TranslationError
from translation.service import TranslationService

logger = logging.getLogger(__name__)


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Offline subtitle translator using Argos Translate and pysubs2!"
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands.")
    subparsers.add_parser("codes", help="Show supported languages.")
    subparsers.add_parser("installed", help="Show installed languages.")

    translate = subparsers.add_parser("translate", help="Translate the subtitle file.")
    translate.add_argument(
        "-i",
        "--input",
        required=True,
        help="Subtitle file to translate (.srt, .ass, .ssa, .vtt...)",
    )
    translate.add_argument(
        "-o",
        "--output",
        help="Name for the translated subtitle file. (default: auto-generated).",
    )
    translate.add_argument(
        "-s", "--source", required=True, help="Source language code (e.g., fr)."
    )
    translate.add_argument(
        "-t", "--target", required=True, help="Target language code (e.g., en)."
    )

    translate.add_argument(
        "--fps",
        type=float,
        help="Video frame rate for MicroDVD (.sub) when the input has no declared rate.",
    )

    return parser.parse_args()


def supported_languages(translator):
    try:
        available = translator.available_packages()
        print(translator.format_package_table(available))
        return 0
    except FetchPackageError:
        logger.exception("Could not fetch the supported languages list.")
        return 1


def installed_languages(translator):
    try:
        installed = translator.installed_packages()
        print(translator.format_package_table(installed))
        return 0
    except FetchPackageError:
        logger.exception("Could not fetch installed packages.")
        return 1


def translation_manager(args, translator) -> int:
    input_path = Path(args.input)

    if not translator.is_language_supported(args.source):
        logger.error(
            f"Unsupported source code '{args.source}'.\nRun 'python main.py codes' to see all supported language codes."
        )
        return 1

    if not translator.is_language_supported(args.target):
        logger.error(
            f"Unsupported target code '{args.target}'.\nRun 'python main.py codes' to see all supported language codes."
        )
        return 1

    if not input_path.exists():
        logger.error(f"File '{args.input}' not found.")
        return 1

    if not SubtitleManager.is_supported_file(input_path):
        logger.error(f"Unsupported subtitle format: '{input_path.suffix}'.")
        return 1

    try:
        manager = SubtitleManager(str(input_path), translator)
        manager.load_file(fps=args.fps)
        manager.validate_output(args.output)
        manager.translate(args.source, args.target)
        manager.save(args.output)
        logger.info("Translation completed successfully.")
        return 0
    except (SubtitleLoadError, TranslationError, SaveError) as e:
        # The console hides tracebacks, so include the corrective action here.
        logger.error("Translation failed. %s", e)
        return 1


def main() -> int:
    log_config()
    args = parse_arguments()
    translator = TranslationService()

    try:
        match args.command:
            case "codes":
                return supported_languages(translator)
            case "installed":
                return installed_languages(translator)
            case "translate":
                return translation_manager(args, translator)
            case _:
                args.print_help()
                return 1
    except Exception:
        logger.exception("Unexpected error.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
