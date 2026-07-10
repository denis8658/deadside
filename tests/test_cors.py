from app.main import app


def test_cors_headers_are_present():
    middleware_classes = [middleware.cls.__name__ for middleware in app.user_middleware]

    assert "CORSMiddleware" in middleware_classes
