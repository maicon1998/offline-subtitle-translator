import sys

import pytest
from unittest.mock import patch

from src.cli import main


def test_codes_command(capsys):
    testargs = ["prog", "codes"]

    with patch.object(sys, "argv", testargs):
        exit_code = main()
        captured = capsys.readouterr()
        assert exit_code == 0
        assert "Codes" in captured.out
        assert "Languages" in captured.out
        assert "en" in captured.out


def test_translate_with_invalid_source(capsys):
    testargs = ["prog", "translate", "-i", "subtitle.srt", "-s", "zz", "-t", "en"]

    with patch.object(sys, "argv", testargs):
        with pytest.raises(SystemExit) as exit_code:
            main()
        captured = capsys.readouterr()
        assert exit_code.value.code == 1
        assert (
            "✗ Error: File 'subtitle.srt' not found." in captured.err
            or "✗ Error: File 'subtitle.srt' not found." in captured.out
        )
