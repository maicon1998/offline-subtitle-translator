from pathlib import Path
from unittest.mock import MagicMock

import pysubs2.exceptions
import pytest

from subtitle.exceptions import SaveError, SubtitleLoadError
from subtitle.manager import SubtitleManager
from translation.exceptions import TranslationError


class TestSubtitleManager:
    def setup_method(self):
        self.mock_translator = MagicMock()
        self.filename = "test_subtitles.srt"
        self.manager = SubtitleManager(self.filename, self.mock_translator)

    def test_is_supported_file_valid_extension(self):
        temp_file = Path("dummy_subtitles.srt")
        assert SubtitleManager.is_supported_file(temp_file) is True

    def test_is_supported_file_invalid_extension(self):
        temp_file = Path("dummy_subtitles.txt")
        supported_exts_lower = {
            ext.lower() for ext in SubtitleManager.SUPPORTED_EXTENSIONS
        }
        print(f"Supported extensions by pysubs2: {supported_exts_lower}")

        temp_file_unsupported = Path("dummy_subtitles.xyz")
        assert SubtitleManager.is_supported_file(temp_file_unsupported) is False

    def test_load_file_success(self, mocker):
        mock_pysubs2_load = mocker.patch("pysubs2.load")
        mock_subs_object = MagicMock()
        mock_pysubs2_load.return_value = mock_subs_object

        self.manager.load_file()

        mock_pysubs2_load.assert_called_once_with(self.filename)
        assert self.manager.subs is mock_subs_object

    def test_load_file_file_not_found(self, mocker):
        mocker.patch("pysubs2.load", side_effect=FileNotFoundError("File not found"))

        with pytest.raises(SubtitleLoadError):
            self.manager.load_file()

    def test_load_file_unknown_format(self, mocker):
        mocker.patch(
            "pysubs2.load",
            side_effect=pysubs2.exceptions.UnknownFormatIdentifierError(
                "Format not recognized"
            ),
        )

        with pytest.raises(SubtitleLoadError):
            self.manager.load_file()

    def test_load_file_unexpected_error(self, mocker):
        mocker.patch("pysubs2.load", side_effect=RuntimeError("Unexpected error"))

        with pytest.raises(SubtitleLoadError):
            self.manager.load_file()

    def test_translate_success_with_mock_preserve_tags(self, mocker):
        mock_subs = MagicMock()
        mock_event1 = MagicMock()
        mock_event1.is_text = True
        mock_event1.text = "{\\i1}Hello{/\\i1} World!"
        mock_event2 = MagicMock()
        mock_event2.is_text = True
        mock_event2.text = "How are you?"
        mock_subs.__iter__.return_value = [mock_event1, mock_event2]

        self.manager.subs = mock_subs

        self.mock_translator.ensure_package_installed.return_value = True

        mock_preserved_text1 = "Bonjour Monde !"
        mock_preserved_text2 = "Comment allez-vous ?"
        self.manager.preserve_inline_tags = MagicMock(
            side_effect=[mock_preserved_text1, mock_preserved_text2]
        )

        self.manager.translate("en", "fr")

        self.mock_translator.ensure_package_installed.assert_called_once_with(
            "en", "fr"
        )
        assert self.manager.preserve_inline_tags.call_count == 2
        self.manager.preserve_inline_tags.assert_any_call(mock_event1, "en", "fr")
        self.manager.preserve_inline_tags.assert_any_call(mock_event2, "en", "fr")
        assert mock_event1.text == mock_preserved_text1
        assert mock_event2.text == mock_preserved_text2

    def test_translate_package_not_available(self, mocker):
        self.mock_translator.ensure_package_installed.return_value = False

        with pytest.raises(TranslationError):
            self.manager.translate("en", "fr")

        self.mock_translator.ensure_package_installed.assert_called_once_with(
            "en", "fr"
        )

    def test_save_success_default_output(self, mocker, tmp_path):
        mock_subs = MagicMock()
        self.manager.subs = mock_subs

        mock_save_method = mocker.patch.object(mock_subs, "save")

        expected_output = str(tmp_path / "test_subtitles_translated.srt")
        mock_path_instance = MagicMock()
        mock_path_instance.parent = tmp_path
        mock_path_instance.stem = "test_subtitles"
        mock_path_instance.suffix = ".srt"
        mock_path_constructor = mocker.patch(
            "subtitle.manager.Path", return_value=mock_path_instance
        )

        self.manager.save()

        mock_save_method.assert_called_once_with(expected_output)

    def test_save_success_custom_output(self, mocker, tmp_path):
        mock_subs = MagicMock()
        self.manager.subs = mock_subs

        mock_save_method = mocker.patch.object(mock_subs, "save")

        custom_output = str(tmp_path / "custom_output.srt")

        self.manager.save(custom_output)

        mock_save_method.assert_called_once_with(custom_output)

    def test_missing_fps_preserves_existing_microdvd_output(self, tmp_path):
        self.manager.subs = pysubs2.SSAFile.from_string(
            "1\n00:00:01,000 --> 00:00:02,000\nHello\n", format_="srt"
        )
        output = tmp_path / "movie.SUB"
        original = b"{1}{1}25\n{25}{50}Keep this\n"
        output.write_bytes(original)

        with pytest.raises(SaveError, match="--fps"):
            self.manager.save(str(output))

        assert output.read_bytes() == original

    def test_convert_srt_to_microdvd_with_fps(self, tmp_path):
        source = tmp_path / "movie.srt"
        source.write_text("1\n00:00:01,000 --> 00:00:02,000\nHello\n", encoding="utf-8")
        manager = SubtitleManager(str(source), self.mock_translator)
        manager.load_file(fps=23.976)
        output = tmp_path / "movie.sub"
        manager.save(str(output))

        assert output.read_text(encoding="utf-8").splitlines() == [
            "{1}{1}23.976",
            "{24}{48}Hello",
        ]

    @pytest.mark.parametrize("header", ["", "{1}{1}25\n"])
    def test_read_microdvd_uses_declared_rate_first(self, tmp_path, header):
        source = tmp_path / "movie.sub"
        source.write_text(header + "{25}{50}Hello\n", encoding="utf-8")
        manager = SubtitleManager(str(source), self.mock_translator)
        if not header:
            with pytest.raises(SubtitleLoadError, match="--fps"):
                manager.load_file()

        manager.load_file(fps=30 if header else 25)
        assert len(manager.subs) == 1
        assert manager.subs[0].start == 1000
        assert manager.subs[0].end == 2000
        assert manager.subs[0].text == "Hello"

    @pytest.mark.parametrize("fps", [0, -1, float("nan"), float("inf")])
    def test_invalid_fps(self, fps):
        with pytest.raises(SubtitleLoadError, match="--fps"):
            self.manager.load_file(fps=fps)

    def test_save_no_subtitle_data(self):
        self.manager.subs = None

        with pytest.raises(SaveError):
            self.manager.save()

    def test_save_unsupported_output_format(self, tmp_path):
        mock_subs = MagicMock()
        self.manager.subs = mock_subs

        custom_output = str(tmp_path / "custom_output.xyz")

        with pytest.raises(SaveError):
            self.manager.save(custom_output)

    def test_preserve_inline_tags(self, mocker):
        mock_line = MagicMock()
        input_text = "{\\b1}Bold{/\\b1} and <i>italic</i> text\nwith newline."
        mock_line.text = input_text

        mock_translate = mocker.patch.object(self.manager.translator, "translate_text")
        mock_translate.side_effect = lambda text, fc, tc: (
            f"TEXT_{text}" if text.strip() else text
        )

        result = self.manager.preserve_inline_tags(mock_line, "en", "fr")

        expected_result = "{\\b1}TEXT_Bold{/\\b1}TEXT_ and <i>TEXT_italic</i>TEXT_ text\nwith newline."
        assert result == expected_result

        assert mock_translate.call_count == 4
        mock_translate.assert_any_call("Bold", "en", "fr")
        mock_translate.assert_any_call(" and ", "en", "fr")
        mock_translate.assert_any_call("italic", "en", "fr")
        mock_translate.assert_any_call(" text\nwith newline.", "en", "fr")
