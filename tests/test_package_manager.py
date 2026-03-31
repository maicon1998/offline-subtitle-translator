from src.package_manager import package_manager


def test_package_already_installed(mocker):
    mock_package = mocker.Mock()
    mock_package.from_code = "en"
    mock_package.to_code = "es"
    mocker.patch(
        "src.package_manager.argostranslate.package.get_installed_packages",
        return_value=[mock_package],
    )

    assert package_manager("en", "es") is True


def test_package_not_installed_and_available(mocker):
    mocker.patch(
        "src.package_manager.argostranslate.package.get_installed_packages",
        return_value=[],
    )

    mock_available = mocker.Mock()
    mock_available.from_code = "en"
    mock_available.to_code = "es"
    mock_available.download.return_value = "/fake/path"
    mocker.patch(
        "src.package_manager.argostranslate.package.get_available_packages",
        return_value=[mock_available],
    )

    mocker.patch("src.package_manager.argostranslate.package.update_package_index")
    mocker.patch("src.package_manager.argostranslate.package.install_from_path")

    assert package_manager("en", "es") is True

    mock_available.download.assert_called_once()

    from src.package_manager import argostranslate

    argostranslate.package.install_from_path.assert_called_once_with("/fake/path")


def test_package_not_available(mocker):
    mocker.patch(
        "src.package_manager.argostranslate.package.get_installed_packages",
        return_value=[],
    )

    mocker.patch(
        "src.package_manager.argostranslate.package.get_available_packages",
        return_value=[],
    )

    mocker.patch("src.package_manager.argostranslate.package.update_package_index")

    assert package_manager("en", "zz") is False
