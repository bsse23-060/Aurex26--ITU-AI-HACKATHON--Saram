"""Shared bcrypt input limits, without any authentication dependencies."""

MAX_BCRYPT_BYTES = 72
PASSWORD_LIMIT_MESSAGE = "Password must be at most 72 UTF-8 bytes."


def password_bytes(password: str) -> bytes:
    """Reject input bcrypt would otherwise silently truncate."""
    value = password.encode("utf-8")
    if len(value) > MAX_BCRYPT_BYTES:
        raise ValueError(PASSWORD_LIMIT_MESSAGE)
    return value
