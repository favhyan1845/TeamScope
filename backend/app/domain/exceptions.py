class DomainError(Exception):
    """Base exception for pure domain errors."""


class DeveloperNotFoundError(DomainError):
    """Raised when a developer cannot be found."""


class DeveloperAlreadyExistsError(DomainError):
    """Raised when a developer conflicts on a unique field."""


class ProjectNotFoundError(DomainError):
    """Raised when a project cannot be found."""


class ProjectAlreadyExistsError(DomainError):
    """Raised when a project conflicts on a unique Azure DevOps reference."""


class AzureDevOpsError(DomainError):
    """Raised when communicating with the Azure DevOps REST API fails."""
