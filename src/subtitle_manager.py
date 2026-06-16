"""Subtitle translation manager using pysubs2 and Argos Translate."""

import re

from pathlib import Path

import pysubs2
import argostranslate.translate
from tqdm import tqdm

from src.supported_languages import language_codes
from src.package_manager import package_manager


class SubtitleManager:
    """Load, translate and save subtitle files (SRT, ASS, SSA, VTT, etc.)."""

    def __init__(self, filename: str):
        """Load subtitle file

        Args:
            filename: Path to subtitle file

        Raises:
            FileNotFoundError: If the file does not exist.
            pysubs2.exceptions.UnknownFormatIdentifierError: If format is unsupported.
        """

        self.filename = filename
        self.load_file()

    def load_file(self) -> None:
        """Load subtitle file."""
        try:
            self.subs = pysubs2.load(self.filename)
        except FileNotFoundError:
            print(f" ✗ File not found: {self.filename}")
            raise
        except pysubs2.exceptions.UnknownFormatIdentifierError:
            print(f" ✗ Unsupported subtitle format: {self.filename}")
            raise
        except Exception as e:
            print(f" ✗ Failed to load subtitle file: {e}")
            raise

    @staticmethod
    def preserve_inline_tags(
        line: pysubs2.SSAEvent, from_code: str, to_code: str
    ) -> str:
        """
        Translate the plain text of an ASS/SSA line while preserving inline override tags.

        Splits the line on ASS/SSA tag patterns ({...}), translates only the plain text parts,
        and reassembles the line with original tags intact.

        Args:
            line: pysubs2 SSAEvent object containing the subtitle line.
            from_code: Source language code.
            to_code: Target language code.

        Returns:
            Fully formatted translated line with all original tags preserved.
        """

        # Regex to match ASS tags ({...}), SRT HTML tags (<...>), lines breaks (\N) and hard breaks (\h)
        TAG_PATTERN = re.compile(r"(\{[^}]*\}|<[^>]*>|\\[Nnh])")

        original_text = line.text

        parts = TAG_PATTERN.split(original_text)

        translated_parts = []
        for part in parts:
            if not part:
                continue
            if TAG_PATTERN.fullmatch(part):
                # tag block
                translated_parts.append(part)
            else:
                # plain text
                if part.strip():
                    try:
                        translated = argostranslate.translate.translate(
                            part, from_code, to_code
                        )
                        translated_parts.append(translated)
                    except Exception as e:
                        print(f" ⚠ Translation error for segment '{part}': {e}")
                        translated_parts.append(part)  # fallback to original
                else:
                    translated_parts.append(part)  # keep empty spaces

        return "".join(translated_parts)

    def translate(self, from_code: str, to_code: str) -> "SubtitleManager":
        """
        Translate all subtitle lines from source language to target language.

        Args:
            from_code: Source language code (e.g., 'fr').
            to_code:   Target language code (e.g., 'en').

        Returns:
            self
        """
        # validate language codes
        if from_code not in language_codes:
            print(f" ✗ Error: Unsupported source code '{from_code}'")
            return self

        if to_code not in language_codes:
            print(f" ✗ Error: Unsupported target code '{to_code}'")
            return self

        # Install the language package if needed.
        if not package_manager(from_code, to_code):
            print(" ✗ Translation aborted: required language package not available.")
            return self

        total = len(self.subs)
        print(f" Translating {total} subtitles lines from {from_code} → {to_code}...")

        for line in tqdm(self.subs, desc="Progress", unit="line"):
            if line.is_text:
                line.text = self.preserve_inline_tags(line, from_code, to_code)

        print(" 🗸 Translation finished.")
        return self

    def save(self, output_file: str | None = None) -> None:
        """
        Save translated subtitles to a file.

        Args:
            output_file: Destination path. If None, auto-generate name
                         as '{original_stem}_translated{original_extension}'.
        """
        if not hasattr(self, "subs") or self.subs is None:
            print(" ✗ No subtitle data to save.")
            return

        if output_file is None:
            path = Path(self.filename)
            output_file = str(path.parent / f"{path.stem}_translated{path.suffix}")

        try:
            self.subs.save(output_file)
            print(f" 🗸 Saved to: {output_file}")
        except Exception as e:
            print(f" ✗ Failed to save file: {e}")
