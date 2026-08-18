class TranslationError(Exception):
    """Base exception for translation service errors."""


class FetchPackageError(TranslationError):
    """Raised when fetching installed or available packages fails."""


class UpdatePackageIndexError(TranslationError):
    """Raised when updating the package index fails."""


class DownloadPackageError(TranslationError):
    """Raised when downloading a package fails."""


class InstallPackageError(TranslationError):
    """Raised when installing a package fails."""
