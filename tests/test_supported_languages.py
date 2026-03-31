from prettytable import PrettyTable

from src.supported_languages import language_codes, language_codes_table


def test_language_codes():
    assert "en" in language_codes
    assert "fr" in language_codes
    assert "zz" not in language_codes
    assert len(language_codes) == 49


def test_language_codes_table():
    table = language_codes_table()

    assert isinstance(table, PrettyTable)

    expected_headers = ["Codes", "Languages"]
    assert table.field_names == expected_headers

    table_str = table.get_string()
    assert "English" in table_str
    assert "en" in table_str
    assert "Spanish" in table_str
    assert "es" in table_str
