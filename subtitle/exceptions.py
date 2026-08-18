class SubtitleError(Exception):
    """Base exception for subtitle processing errors."""


class SubtitleLoadError(SubtitleError):
    """Raised when subtitle file cannot be loaded."""


class SaveError(SubtitleError):
    """Raised when saving the subtitle file fails."""
