class AtlasWorkflowError(Exception):
    """Base exception for Atlas workflow failures."""


class ToolNotFoundError(AtlasWorkflowError):
    """Raised when a playbook references an unknown tool."""

