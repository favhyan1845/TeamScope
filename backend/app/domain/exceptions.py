class DomainError(Exception):
    """Base exception for pure domain errors."""


class DeveloperNotFoundError(DomainError):
    """Raised when a developer cannot be found."""


class DeveloperAlreadyExistsError(DomainError):
    """Raised when a developer conflicts on a unique field."""
