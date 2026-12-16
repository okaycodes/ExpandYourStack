from typing import ClassVar


class ApplicationError(Exception):
    status_code: ClassVar[int] = 500
