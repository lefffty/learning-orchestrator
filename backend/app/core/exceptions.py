class BaseAppException(Exception):
    def __init__(self, message: str, status_code: int = 500):
        self._message = message
        self._status_code = status_code
        super().__init__(self._message)


class ResourceNotFoundException(BaseAppException):
    def __init__(self, message: str, status_code: int = 404):
        super().__init__(message, status_code)


class ValidationException(BaseAppException):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message, status_code)


class AuthorizationException(BaseAppException):
    def __init__(self, message: str, status_code: int = 401):
        super().__init__(message, status_code)
