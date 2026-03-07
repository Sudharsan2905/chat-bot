from fastapi import status


class AppException(Exception):
    def __init__(self, status_code: int, message: str, detail: str = "") -> None:
        self.status_code = status_code
        self.message = message
        self.detail = detail
        super().__init__(message)


class NotFoundException(AppException):
    def __init__(self, message: str = "Resource not found", detail: str = "") -> None:
        super().__init__(status.HTTP_404_NOT_FOUND, message, detail)


class BadRequestException(AppException):
    def __init__(self, message: str = "Bad request", detail: str = "") -> None:
        super().__init__(status.HTTP_400_BAD_REQUEST, message, detail)


class UnauthorizedException(AppException):
    def __init__(self, message: str = "Unauthorized", detail: str = "") -> None:
        super().__init__(status.HTTP_401_UNAUTHORIZED, message, detail)


class ForbiddenException(AppException):
    def __init__(self, message: str = "Forbidden", detail: str = "") -> None:
        super().__init__(status.HTTP_403_FORBIDDEN, message, detail)


class ConflictException(AppException):
    def __init__(self, message: str = "Resource already exists", detail: str = "") -> None:
        super().__init__(status.HTTP_409_CONFLICT, message, detail)
