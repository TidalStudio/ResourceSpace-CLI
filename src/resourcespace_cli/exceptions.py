"""Custom exceptions for ResourceSpace CLI."""


class ResourceSpaceError(Exception):
    """Base exception for ResourceSpace CLI errors."""

    pass


class ConfigurationError(ResourceSpaceError):
    """Raised when there is a configuration problem."""

    pass


class APIError(ResourceSpaceError):
    """Raised when the ResourceSpace API returns an error."""

    pass


class DownloadError(ResourceSpaceError):
    """Raised when a download operation fails."""

    pass


class UploadError(ResourceSpaceError):
    """Raised when an upload operation fails."""

    pass
