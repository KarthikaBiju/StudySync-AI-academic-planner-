import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

log = logging.getLogger("studysync")


class ApiError(Exception):
    def __init__(self, message, status=400, details=None):
        super().__init__(message)
        self.message, self.status, self.details = message, status, details


def register_error_handlers(app):
    @app.errorhandler(ApiError)
    def _api_error(e):
        body = {"error": e.message}
        if e.details:
            body["details"] = e.details
        return jsonify(body), e.status

    @app.errorhandler(HTTPException)
    def _http_error(e):
        return jsonify(error=e.description), e.code

    @app.errorhandler(Exception)
    def _unexpected(e):
        log.exception("Unhandled error")
        return jsonify(error="Internal server error"), 500
