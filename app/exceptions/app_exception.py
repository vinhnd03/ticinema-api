from http import HTTPStatus

from app.exceptions.cfs_exception import CFSException


class AppException(CFSException):
    rollback = False

    def __init__(self, message=None):
        if message:
            self.message = message


class AuthException(AppException):
    http_code = HTTPStatus.UNAUTHORIZED
    error_code = "ERR_AUTH_001"
    message = 'Unauthorized request!'


class AuthTokenMissingException(AuthException):
    error_code = "ERR_AUTH_002"
    message = 'Authorization token missing!'


class LoginException(AuthException):
    error_code = "ERR_AUTH_003"
    message = 'Username or password wrong!'


class RefreshTokenMissingException(AuthException):
    error_code = "ERR_AUTH_004"
    message = 'Refresh token missing!'


class ResourceNotFound(AppException):
    http_code = HTTPStatus.NOT_FOUND
    error_code = "ERR_RES_001"
    message = 'Resource not found!'

class UserAlreadyExistsException(AppException):
    http_code = HTTPStatus.CONFLICT
    error_code = "ERR_USER_EXISTS"
    message = 'User already exists'

class ObjectAlreadyExistsException(AppException):
    http_code = HTTPStatus.CONFLICT
    error_code = "ERR_OBJECT_EXISTS"
    message = None
    def __init__(self, object_name: str = None):
        super().__init__(object_name)
        self.message = f"{object_name} already exists"

class ObjectNotFoundException(AppException):
    http_code = HTTPStatus.BAD_REQUEST
    error_code = "ERR_ROLE_NOT_EXIST"
    message = None
    
    def __init__(self, object_name: str = None):
        super().__init__(object_name)
        self.message = f"{object_name} does not exist"

class EmailInvalidException(AppException):
    http_code = HTTPStatus.BAD_REQUEST
    error_code = "ERR_EMAIL_INVALID"
    message = "Invalid email format"

class PasswordInvalidException(AppException):
    http_code = HTTPStatus.BAD_REQUEST
    error_code = "ERR_PASSWORD_INVALID"
    message = "Password must have minimum eight characters, at least one uppercase letter, one lowercase letter, one number and one special character"

class DataHasBeenModifiedException(AppException):
    http_code = HTTPStatus.CONFLICT
    error_code = "ERR_OBJECT_MODIFIED"
    message = "The data has been modified by another process"

class MissingUpdatedAtException(AppException):
    http_code = HTTPStatus.BAD_REQUEST
    error_code = "ERR_MISSING_UPDATED_AT"
    message = "Missing updated_at value"

class DateNotInFutureException(AppException):
    http_code = HTTPStatus.BAD_REQUEST
    error_code = "ERR_DATE_NOT_IN_FUTURE"
    message = None

    def __init__(self, field_name: str = None):
        super().__init__(field_name)
        self.message = f"{field_name} must a day in the future"

class InvalidDateFormatException(AppException):
    http_code = HTTPStatus.BAD_REQUEST
    error_code = "ERR_INVALID_DATE_FORMAT"
    message = "Invalid date in date format [yyyy-mm-dd]"

    
    
