import logging
import re
from pathlib import Path

import pysubs2
from tqdm import tqdm

from subtitle.exceptions import SaveError, SubtitleLoadError
from translation.exceptions import TranslationError

logger = logging.getLogger(__name__)


class SubtitleManager:
    SUPPORTED_EXTENSIONS = set(
        pysubs2.formats.FILE_EXTENSION_TO_FORMAT_IDENTIFIER.keys()
    )

    def __init__(self, filename: str, translator):
        self.filename = filename
        self.translator = translator
        self.subs = None

    @classmethod
    def is_supported_file(cls, path: Path) -> bool:
        return path.suffix.lower() in cls.SUPPORTED_EXTENSIONS

    def load_file(self) -> None:
        try:
            self.subs = pysubs2.load(self.filename)
        except FileNotFoundError:
            logger.exception(f"File '{self.filename}' not found.")
            raise SubtitleLoadError(f"File '{self.filename}' not found.")
        except pysubs2.exceptions.UnknownFormatIdentifierError:
            logger.exception("File format is not supported.")
            raise SubtitleLoadError("File format is not supported.")
        except Exception as e:
            logger.exception("Unexpected error")
            raise SubtitleLoadError(f"Failed to load the subtitle file: {e}.") from e

    def preserve_inline_tags(
        self, line: pysubs2.SSAEvent, from_code: str, to_code: str
    ) -> str:
        # Regex to match .ass tags: {...}, <...>, \n, \N, \h etc.
        TAG_PATTERN = re.compile(r"(\{[^}]*\}|<[^>]*>|\\[Nnh])")
        original_text = line.text
        parts = TAG_PATTERN.split(original_text)

        translated_parts = []
        for part in parts:
            if not part:
                continue
            if TAG_PATTERN.fullmatch(part):
                translated_parts.append(part)  # Keep tag block
            else:
                if part.strip():
                    try:
                        translated = self.translator.translate_text(
                            part, from_code, to_code
                        )
                        translated_parts.append(translated)
                    except Exception as e:
                        logger.warning(
                            f"Translation error for segment '{part}': {e}",
                            exc_info=True,
                        )
                        translated_parts.append(part)  # Fallback to available packages
                else:
                    translated_parts.append(part)  # Keep whitespaces

        return "".join(translated_parts)

    def translate(self, from_code: str, to_code: str) -> None:
        if not self.translator.ensure_package_installed(from_code, to_code):
            logger.exception("Required language package not available. Aborting.")
            raise TranslationError("Required language package not available. Aborting.")

        logger.info(
            f"Translating file '{self.filename}' from '{from_code}' to '{to_code}'"
        )

        for line in tqdm(self.subs, desc="Progress", unit="line"):
            if line.is_text:
                line.text = self.preserve_inline_tags(line, from_code, to_code)

    def save(self, output_file: str | None = None) -> None:
        if self.subs is None:
            logger.exception("There is no subtitle data to save.")
            raise SaveError("There is no subtitle data to save.")

        if output_file is None:
            path = Path(self.filename)
            output_file = str(path.parent / f"{path.stem}_translated{path.suffix}")
        else:
            out_path = Path(output_file)
            if out_path.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
                logger.exception(
                    f"Unsupported output format: '{out_path.suffix}'. "
                    f"Supported extensions: {', '.join(self.SUPPORTED_EXTENSIONS)}"
                )
                raise SaveError(
                    f"Unsupported output format: '{out_path.suffix}'. "
                    f"Supported extensions: {', '.join(self.SUPPORTED_EXTENSIONS)}"
                )
            out_path.parent.mkdir(parents=True, exist_ok=True)
            output_file = str(out_path)

        try:
            self.subs.save(output_file)
            logger.info(f"Saved as {output_file}.")
        except SaveError:
            logger.exception("Failed to save the file.")
            raise
