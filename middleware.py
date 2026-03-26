from flask import request, jsonify

class RequestLoggerMiddleware:
    def __init__(self, app):
        self.app = app

    def __call__(self, environ, start_response):
        path = environ.get('PATH_INFO', '')
        method = environ.get('REQUEST_METHOD', '')
        print(f"[Middleware] {method} request to {path}")
        return self.app(environ, start_response)
