class ServiceError(Exception):
    """Base exception untuk error logika bisnis pada service layer."""

    status_code = 400

    def __init__(self, message, errors=None, status_code=None):
        super().__init__(message)
        self.message = message
        self.errors = errors
        if status_code is not None:
            self.status_code = status_code


class NotFoundError(ServiceError):
    """Resource tidak ditemukan di database."""

    status_code = 404


class ConflictError(ServiceError):
    """Terjadi pelanggaran keunikan atau integritas relasi data."""

    status_code = 400
