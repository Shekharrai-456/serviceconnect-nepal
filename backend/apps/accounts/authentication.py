"""Cookie-based JWT authentication with CSRF enforcement."""
from django.conf import settings
from django.middleware.csrf import CsrfViewMiddleware
from rest_framework import exceptions
from rest_framework_simplejwt.authentication import JWTAuthentication


ACCESS_COOKIE_NAME = "access_token"
REFRESH_COOKIE_NAME = "refresh_token"


def _enforce_csrf(request):
    """Enforce Django CSRF validation on cookie-authenticated requests."""
    check = CsrfViewMiddleware(lambda req: None)
    check.process_request(request)
    reason = check.process_view(request, None, (), {})
    if reason:
        raise exceptions.PermissionDenied(f"CSRF Failed: {reason}")


class CookieJWTAuthentication(JWTAuthentication):
    """Read JWT from HttpOnly cookie and enforce CSRF on unsafe methods."""

    def authenticate(self, request):
        raw_token = request.COOKIES.get(ACCESS_COOKIE_NAME)
        if not raw_token:
            return None

        validated_token = self.get_validated_token(raw_token)
        if request.method not in ("GET", "HEAD", "OPTIONS", "TRACE"):
            _enforce_csrf(request)
        return self.get_user(validated_token), validated_token


def set_auth_cookies(response, access_token: str, refresh_token: str):
    """Attach access and refresh JWTs as Secure, HttpOnly cookies."""
    access_max_age = int(settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"].total_seconds())
    refresh_max_age = int(settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds())

    common = {
        "httponly": True,
        "secure": settings.COOKIE_SECURE,
        "samesite": "Lax",
        "domain": settings.COOKIE_DOMAIN,
        "path": "/",
    }
    response.set_cookie(ACCESS_COOKIE_NAME, access_token, max_age=access_max_age, **common)
    response.set_cookie(REFRESH_COOKIE_NAME, refresh_token, max_age=refresh_max_age, **common)


def clear_auth_cookies(response):
    """Remove JWT auth cookies on logout."""
    for name in (ACCESS_COOKIE_NAME, REFRESH_COOKIE_NAME):
        response.delete_cookie(name, domain=settings.COOKIE_DOMAIN, path="/", samesite="Lax")
