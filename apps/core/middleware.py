"""
===============================================================================
ARCHIVO: apps/core/middleware.py
PROYECTO: Arynstal - Sistema CRM para gestión de instalaciones y reformas
AUTOR: @cgvrzon
===============================================================================

DESCRIPCIÓN:
    Middleware CSP custom que reemplaza django-csp.
    Aplica políticas Content-Security-Policy diferenciadas por ruta:
    - Rutas admin (/panel_admin/, /panel_office/): permisiva (Unfold necesita unsafe-inline)
    - Rutas públicas: restrictiva (sin unsafe-inline ni unsafe-eval en scripts)

    Las directivas CSP están hardcoded intencionalmente: un cambio en CSP es un
    cambio de seguridad que merece code review, no una variable de entorno.

CONFIGURACIÓN (settings.CSP_CONFIG, opcional):
    ADMIN_PREFIXES: lista de prefijos URL que reciben política admin
    REPORT_ONLY: bool, usa Content-Security-Policy-Report-Only en vez de enforcement

===============================================================================
"""

from django.conf import settings


class CSPMiddleware:
    """
    Inyecta Content-Security-Policy en cada respuesta HTTP.

    Selecciona política según prefijo de URL:
    - Admin paths → política permisiva (Unfold/Alpine.js necesita unsafe-inline)
    - Público → política restrictiva (scripts solo desde 'self')

    Configuración opcional via settings.CSP_CONFIG (tiene defaults sensatos).
    """

    def __init__(self, get_response):
        self.get_response = get_response

        config = getattr(settings, "CSP_CONFIG", {})

        self.admin_prefixes = tuple(
            config.get("ADMIN_PREFIXES", ["/panel_admin/", "/panel_office/"])
        )
        self.report_only = config.get(
            "REPORT_ONLY",
            getattr(settings, "CSP_REPORT_ONLY", False),
        )

        # Pre-construir strings CSP una vez (inmutables, se reusan en cada request)
        self.public_policy = self._build_public_policy()
        self.admin_policy = self._build_admin_policy()

        self.header_name = (
            "Content-Security-Policy-Report-Only"
            if self.report_only
            else "Content-Security-Policy"
        )

    def __call__(self, request):
        response = self.get_response(request)

        # No sobreescribir si otra app ya puso CSP
        if self.header_name in response:
            return response

        response[self.header_name] = self._select_policy(request.path)

        return response

    def _select_policy(self, path: str) -> str:
        """Selecciona política CSP según el prefijo del path."""
        if path.startswith(self.admin_prefixes):
            return self.admin_policy
        return self.public_policy

    def _build_public_policy(self) -> str:
        """Política restrictiva para páginas públicas."""
        directives = [
            "default-src 'self'",
            "script-src 'self'",
            "style-src 'self' 'unsafe-inline'",
            "img-src 'self' data: blob:",
            "font-src 'self'",
            "connect-src 'self' https://*.ingest.sentry.io",
            "frame-src 'none'",
            "object-src 'none'",
            "base-uri 'self'",
            "form-action 'self'",
            "frame-ancestors 'none'",
            "upgrade-insecure-requests",
        ]
        return "; ".join(directives)

    def _build_admin_policy(self) -> str:
        """Política permisiva para admin (Unfold/Alpine.js necesita inline)."""
        directives = [
            "default-src 'self'",
            "script-src 'self' 'unsafe-inline' 'unsafe-eval'",
            "style-src 'self' 'unsafe-inline'",
            "img-src 'self' data: blob:",
            "font-src 'self'",
            "connect-src 'self' https://*.ingest.sentry.io",
            "frame-src 'none'",
            "object-src 'none'",
            "base-uri 'self'",
            "form-action 'self'",
            "frame-ancestors 'none'",
            "upgrade-insecure-requests",
        ]
        return "; ".join(directives)
