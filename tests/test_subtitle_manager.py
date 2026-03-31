import pysubs2

from src.subtitle_manager import SubtitleManager


def test_translate_preserves_tags(mocker):
    # subtitle line with .ass tags
    sub_line = pysubs2.SSAEvent()
    sub_line.text = "{\\i1}Hello world!{\\i0}"

    mocker.patch("pysubs2.load", return_value=[sub_line])

    mocker.patch("src.subtitle_manager.package_manager", return_value=True)

    def simulate_translation(text, from_code, to_code):
        if text == "Hello world!":
            return "¡Hola mundo!"
        return text

    mocker.patch(
        "src.subtitle_manager.argostranslate.translate.translate",
        side_effect=simulate_translation,
    )

    manager = SubtitleManager("subtitle.ass")
    manager.translate("en", "es")

    # check that the line text was updated correctly (tags preserved)
    assert manager.subs[0].text == "{\\i1}¡Hola mundo!{\\i0}"


def test_translate_skips_empty_lines(mocker):
    # line with no plain text
    sub_line = pysubs2.SSAEvent()
    sub_line.text = "{\\an8}"  # only a tag, no visible text

    mocker.patch("pysubs2.load", return_value=[sub_line])

    mocker.patch("src.subtitle_manager.package_manager", return_value=True)

    translate_mock = mocker.patch(
        "src.subtitle_manager.argostranslate.translate.translate"
    )

    manager = SubtitleManager("subtitle.ass")
    manager.translate("en", "es")

    # translate should not be called because there's no plain text
    translate_mock.assert_not_called()
