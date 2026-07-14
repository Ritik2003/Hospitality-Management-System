class NotFoundError(Exception):
    """Raised when a requested entity does not exist."""

    def __init__(self, message: str = "Resource not found"):
        self.message = message
        super().__init__(message)


class DuplicateResourceError(Exception):
    """Raised on unique-constraint violations (e.g. duplicate email)."""

    def __init__(self, message: str = "Resource already exists"):
        self.message = message
        super().__init__(message)
