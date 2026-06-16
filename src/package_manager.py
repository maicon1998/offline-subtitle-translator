"""
Package management for Argos Translate.

Handles checking for installed translation packages and downloading/installing
them on demand.
"""

import argostranslate.package


def package_manager(from_code: str, to_code: str) -> bool:
    """
    Verify if a translation package is installed; download and install if missing.

    Args:
        from_code: Source language code (e.g., 'fr')
        to_code:   Target language code (e.g., 'en')

    Returns:
        True if the package is installed (or was successfully installed),
        False otherwise.
    """

    # Check if the package is already installed
    try:
        installed_packages = argostranslate.package.get_installed_packages()
    except Exception as e:
        print(f" ✗ Failed to retrieve installed packages: {e}")
        return False

    if any(
        pkg.from_code == from_code and pkg.to_code == to_code
        for pkg in installed_packages
    ):
        return True

    # Package not installed → download & install
    print(f" Package {from_code} → {to_code} not found. Installing...")
    try:
        # Update package index
        argostranslate.package.update_package_index()
    except Exception as e:
        print(f" ✗ Failed to update package index: {e}")
        return False

    try:
        available_packages = argostranslate.package.get_available_packages()
    except Exception as e:
        print(f" ✗ Failed to fetch available packages: {e}")
        return False

    # Find the package we need
    package_to_install = next(
        (
            pkg
            for pkg in available_packages
            if pkg.from_code == from_code and pkg.to_code == to_code
        ),
        None,
    )

    if not package_to_install:
        print(f" ✗ Package {from_code} → {to_code} is not available in the index.")
        return False

    # Download
    try:
        print(f" Downloading {from_code} → {to_code} package...")
        download_path = package_to_install.download()
    except Exception as e:
        print(f" ✗ Download failed: {e}")
        return False

    # Install
    try:
        argostranslate.package.install_from_path(download_path)
    except Exception as e:
        print(f" ✗ Installation failed: {e}")
        return False

    print(f" 🗸 Package {from_code} → {to_code} installed successfully.")
    return True
