from unittest.mock import MagicMock

from translation.exceptions import (
    DownloadPackageError,
    FetchPackageError,
    InstallPackageError,
    TranslationError,
)
from translation.service import TranslationService


class TestTranslationService:
    def setup_method(self):
        self.translator = TranslationService()

    def test_is_language_supported_installed(self, mocker):
        mock_installed_pkg = MagicMock()
        mock_installed_pkg.from_code = "en"
        mock_installed_pkg.to_code = "fr"

        mocker.patch.object(
            self.translator, "installed_packages", return_value=[mock_installed_pkg]
        )

        mock_available = mocker.patch.object(self.translator, "available_packages")

        assert self.translator.is_language_supported("en") is True
        self.translator.installed_packages.assert_called_once()
        mock_available.assert_not_called()

    def test_is_language_supported_available_fallback(self, mocker):
        mock_available_pkg = MagicMock()
        mock_available_pkg.from_code = "es"
        mock_available_pkg.to_code = "de"

        mocker.patch.object(self.translator, "installed_packages", return_value=[])
        mocker.patch.object(
            self.translator, "available_packages", return_value=[mock_available_pkg]
        )

        assert self.translator.is_language_supported("es") is True

    def test_is_language_supported_not_found(self, mocker):
        mocker.patch.object(self.translator, "installed_packages", return_value=[])
        mocker.patch.object(self.translator, "available_packages", return_value=[])

        assert self.translator.is_language_supported("xx") is False

    def test_is_language_supported_fetch_error_installed(self, mocker):
        mock_available_pkg = MagicMock()
        mock_available_pkg.from_code = "ko"
        mock_available_pkg.to_code = "ja"

        mocker.patch.object(
            self.translator,
            "installed_packages",
            side_effect=FetchPackageError("Test error"),
        )
        mocker.patch.object(
            self.translator, "available_packages", return_value=[mock_available_pkg]
        )

        assert self.translator.is_language_supported("ko") is True

    def test_is_language_supported_fetch_error_available(self, mocker):
        mocker.patch.object(
            self.translator,
            "installed_packages",
            side_effect=FetchPackageError("Test error"),
        )
        mocker.patch.object(
            self.translator,
            "available_packages",
            side_effect=FetchPackageError("Test error"),
        )

        assert self.translator.is_language_supported("xx") is False

    def test_ensure_package_installed_already_present(self, mocker):
        mock_installed_pkg = MagicMock()
        mock_installed_pkg.from_code = "en"
        mock_installed_pkg.to_code = "fr"

        mocker.patch.object(
            self.translator, "installed_packages", return_value=[mock_installed_pkg]
        )

        mock_install_from_path = mocker.patch(
            "argostranslate.package.install_from_path"
        )
        mock_available_packages = mocker.patch.object(
            self.translator, "available_packages"
        )

        result = self.translator.ensure_package_installed("en", "fr")

        assert result is True
        mock_install_from_path.assert_not_called()

        mock_available_packages.assert_not_called()

    def test_ensure_package_installed_not_present_found_available_install_success(
        self, mocker
    ):
        mocker.patch.object(self.translator, "installed_packages", return_value=[])

        mock_available_pkg = MagicMock()
        mock_available_pkg.from_code = "en"
        mock_available_pkg.to_code = "fr"
        mock_available_pkg.download.return_value = "/tmp/mock_package.argosmodel"
        mocker.patch.object(
            self.translator, "available_packages", return_value=[mock_available_pkg]
        )

        mock_install = mocker.patch("argostranslate.package.install_from_path")
        mock_argos_download = mocker.patch.object(
            mock_available_pkg, "download", return_value="/tmp/mock_package.argosmodel"
        )

        result = self.translator.ensure_package_installed("en", "fr")

        assert result is True
        mock_argos_download.assert_called_once()
        mock_install.assert_called_once_with("/tmp/mock_package.argosmodel")

    def test_ensure_package_installed_not_found_available(self, mocker):
        mocker.patch.object(self.translator, "installed_packages", return_value=[])

        mock_available_pkg = MagicMock()
        mock_available_pkg.from_code = "de"
        mock_available_pkg.to_code = "fr"
        mocker.patch.object(
            self.translator, "available_packages", return_value=[mock_available_pkg]
        )

        result = self.translator.ensure_package_installed("en", "it")

        assert result is False

    def test_ensure_package_installed_download_failure(self, mocker):
        mocker.patch.object(self.translator, "installed_packages", return_value=[])

        mock_available_pkg = MagicMock()
        mock_available_pkg.from_code = "en"
        mock_available_pkg.to_code = "fr"
        mock_available_pkg.download.side_effect = DownloadPackageError(
            "Download failed"
        )
        mocker.patch.object(
            self.translator, "available_packages", return_value=[mock_available_pkg]
        )

        result = self.translator.ensure_package_installed("en", "fr")

        assert result is False

    def test_ensure_package_installed_install_failure(self, mocker):
        mocker.patch.object(self.translator, "installed_packages", return_value=[])

        mock_available_pkg = MagicMock()
        mock_available_pkg.from_code = "en"
        mock_available_pkg.to_code = "fr"
        mock_available_pkg.download.return_value = "/tmp/mock_package.argosmodel"
        mocker.patch.object(
            self.translator, "available_packages", return_value=[mock_available_pkg]
        )

        mock_install = mocker.patch(
            "argostranslate.package.install_from_path",
            side_effect=InstallPackageError("Install failed"),
        )

        result = self.translator.ensure_package_installed("en", "fr")

        assert result is False
        mock_install.assert_called_once_with("/tmp/mock_package.argosmodel")

    def test_translate_text_success(self, mocker):
        mock_argos_translate = mocker.patch(
            "argostranslate.translate.translate", return_value="Translated Text"
        )

        result = self.translator.translate_text("Original Text", "en", "fr")

        assert result == "Translated Text"
        mock_argos_translate.assert_called_once_with("Original Text", "en", "fr")

    def test_translate_text_failure_fallback(self, mocker, caplog):
        mock_argos_translate = mocker.patch(
            "argostranslate.translate.translate",
            side_effect=TranslationError("Translation failed"),
        )

        result = self.translator.translate_text("Original Text", "en", "fr")

        assert result == "Original Text"
        mock_argos_translate.assert_called_once_with("Original Text", "en", "fr")
        assert "Argos translation error." in caplog.text
