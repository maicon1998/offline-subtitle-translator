import logging

import argostranslate.package
import argostranslate.translate
from prettytable import PrettyTable

from translation.exceptions import (
    DownloadPackageError,
    FetchPackageError,
    InstallPackageError,
    TranslationError,
)

logger = logging.getLogger(__name__)


class TranslationService:
    def installed_packages(self) -> list:
        try:
            return argostranslate.package.get_installed_packages()
        except FetchPackageError:
            logger.exception("Failed to retrieve installed packages.")
            return []

    def available_packages(self) -> list:
        try:
            return argostranslate.package.get_available_packages()
        except FetchPackageError:
            logger.exception("Failed to fetch available packages.")
            return []

    def is_language_supported(self, code: str) -> bool:
        # Check on your installed packages
        try:
            installed = self.installed_packages()
            if any(pkg.from_code == code or pkg.to_code == code for pkg in installed):
                return True
        except FetchPackageError:
            pass  # Fallback to available packages

        try:
            available = self.available_packages()
            return any(
                pkg.from_code == code or pkg.to_code == code for pkg in available
            )
        except FetchPackageError:
            return False

    @staticmethod
    def format_package_table(packages) -> PrettyTable:
        table = PrettyTable()
        table.field_names = ["Source", "Target", "Source code", "Target code"]
        for pkg in packages:
            table.add_row([pkg.from_name, pkg.to_name, pkg.from_code, pkg.to_code])
        return table

    def translate_text(self, text: str, from_code: str, to_code: str) -> str:
        try:
            return argostranslate.translate.translate(text, from_code, to_code)
        except TranslationError:
            logger.exception("Argos translation error.")
            return text  #  Fallback to original text

    def ensure_package_installed(self, from_code: str, to_code: str) -> bool:
        installed_packages = self.installed_packages()

        if any(
            pkg.from_code == from_code and pkg.to_code == to_code
            for pkg in installed_packages
        ):
            return True

        logger.info(f"Package '{from_code}' → '{to_code}' not found.\nInstalling...")

        available_packages = self.available_packages()

        package_to_install = next(
            (
                pkg
                for pkg in available_packages
                if pkg.from_code == from_code and pkg.to_code == to_code
            ),
            None,
        )

        if not package_to_install:
            return False

        try:
            download_path = package_to_install.download()
        except DownloadPackageError:
            logger.exception("Download failed.")
            return False

        try:
            argostranslate.package.install_from_path(download_path)
        except InstallPackageError:
            logger.exception("Installation failed.")
            return False

        return True
