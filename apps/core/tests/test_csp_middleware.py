"""
Tests para CSPMiddleware — políticas CSP diferenciadas por ruta.
"""

from django.conf import settings
from django.http import HttpResponse
from django.test import RequestFactory, TestCase, override_settings

from apps.core.middleware import CSPMiddleware


class CSPMiddlewareTest(TestCase):
    """Tests del middleware CSP con políticas admin vs público."""

    def setUp(self):
        self.factory = RequestFactory()
        self.get_response = lambda request: HttpResponse("OK")
        self.middleware = CSPMiddleware(self.get_response)

    def _get(self, path: str) -> HttpResponse:
        request = self.factory.get(path)
        return self.middleware(request)

    # -----------------------------------------------------------------
    # Grupo 1: Selección de política por ruta
    # -----------------------------------------------------------------

    def test_public_page_gets_public_policy(self):
        """GET / recibe política pública (restrictiva)."""
        response = self._get("/")
        csp = response["Content-Security-Policy"]
        assert "'unsafe-inline'" not in csp.split("script-src")[1].split(";")[0]

    def test_panel_admin_gets_admin_policy(self):
        """GET /panel_admin/ recibe política admin (permisiva)."""
        response = self._get("/panel_admin/")
        csp = response["Content-Security-Policy"]
        assert "'unsafe-inline'" in csp.split("script-src")[1].split(";")[0]

    def test_panel_office_gets_admin_policy(self):
        """GET /panel_office/leads/lead/ recibe política admin."""
        response = self._get("/panel_office/leads/lead/")
        csp = response["Content-Security-Policy"]
        assert "'unsafe-inline'" in csp.split("script-src")[1].split(";")[0]

    def test_nested_admin_subpath_gets_admin_policy(self):
        """GET /panel_admin/leads/lead/1/change/ (path anidado) usa admin."""
        response = self._get("/panel_admin/leads/lead/1/change/")
        csp = response["Content-Security-Policy"]
        assert "'unsafe-inline'" in csp.split("script-src")[1].split(";")[0]

    # -----------------------------------------------------------------
    # Grupo 2: Contenido del header público
    # -----------------------------------------------------------------

    def test_public_no_unsafe_inline_in_script_src(self):
        """Política pública NO contiene 'unsafe-inline' en script-src."""
        response = self._get("/contact/")
        csp = response["Content-Security-Policy"]
        script_src = csp.split("script-src")[1].split(";")[0]
        assert "'unsafe-inline'" not in script_src

    def test_public_no_unsafe_eval(self):
        """Política pública NO contiene 'unsafe-eval' en ninguna directiva."""
        response = self._get("/services/")
        csp = response["Content-Security-Policy"]
        assert "'unsafe-eval'" not in csp

    def test_public_has_sentry_in_connect_src(self):
        """Política pública permite conexión a Sentry."""
        response = self._get("/")
        csp = response["Content-Security-Policy"]
        assert "https://*.ingest.sentry.io" in csp

    def test_public_has_upgrade_insecure_requests(self):
        """Política pública incluye upgrade-insecure-requests."""
        response = self._get("/")
        csp = response["Content-Security-Policy"]
        assert "upgrade-insecure-requests" in csp

    # -----------------------------------------------------------------
    # Grupo 3: Contenido del header admin
    # -----------------------------------------------------------------

    def test_admin_has_unsafe_inline_in_script_src(self):
        """Política admin SÍ contiene 'unsafe-inline' en script-src."""
        response = self._get("/panel_admin/")
        csp = response["Content-Security-Policy"]
        script_src = csp.split("script-src")[1].split(";")[0]
        assert "'unsafe-inline'" in script_src

    def test_admin_has_unsafe_eval_in_script_src(self):
        """Política admin SÍ contiene 'unsafe-eval' en script-src (Alpine.js)."""
        response = self._get("/panel_admin/")
        csp = response["Content-Security-Policy"]
        script_src = csp.split("script-src")[1].split(";")[0]
        assert "'unsafe-eval'" in script_src

    def test_admin_has_unsafe_inline_in_style_src(self):
        """Política admin SÍ contiene 'unsafe-inline' en style-src."""
        response = self._get("/panel_admin/")
        csp = response["Content-Security-Policy"]
        style_src = csp.split("style-src")[1].split(";")[0]
        assert "'unsafe-inline'" in style_src

    # -----------------------------------------------------------------
    # Grupo 4: Report-Only mode
    # -----------------------------------------------------------------

    def test_report_only_uses_report_header(self):
        """Con REPORT_ONLY=True, usa Content-Security-Policy-Report-Only."""
        middleware = CSPMiddleware.__new__(CSPMiddleware)
        with override_settings(CSP_CONFIG={"REPORT_ONLY": True}):
            middleware.__init__(self.get_response)
        request = self.factory.get("/")
        response = middleware(request)
        assert "Content-Security-Policy-Report-Only" in response
        assert "Content-Security-Policy" not in response.headers or \
            "Report-Only" in [k for k in response.headers if "Content-Security" in k][0]

    def test_enforce_uses_standard_header(self):
        """Con REPORT_ONLY=False, usa Content-Security-Policy."""
        middleware = CSPMiddleware.__new__(CSPMiddleware)
        with override_settings(CSP_CONFIG={"REPORT_ONLY": False}):
            middleware.__init__(self.get_response)
        request = self.factory.get("/")
        response = middleware(request)
        assert "Content-Security-Policy" in response

    # -----------------------------------------------------------------
    # Grupo 5: Edge cases
    # -----------------------------------------------------------------

    def test_no_duplicate_header_if_already_set(self):
        """Si la response ya tiene CSP, no sobreescribir."""
        existing_csp = "default-src 'none'"

        def get_response_with_csp(request):
            resp = HttpResponse("OK")
            resp["Content-Security-Policy"] = existing_csp
            return resp

        middleware = CSPMiddleware(get_response_with_csp)
        request = self.factory.get("/")
        response = middleware(request)
        assert response["Content-Security-Policy"] == existing_csp

    def test_works_without_csp_config(self):
        """Sin CSP_CONFIG en settings, usa defaults."""
        middleware = CSPMiddleware.__new__(CSPMiddleware)
        with override_settings():
            # Eliminar CSP_CONFIG si existe
            if hasattr(settings, "CSP_CONFIG"):
                delattr(settings, "CSP_CONFIG")
            middleware.__init__(self.get_response)

        request = self.factory.get("/")
        response = middleware(request)
        assert "Content-Security-Policy" in response

    def test_static_file_gets_public_policy(self):
        """/static/js/foo.js recibe política pública."""
        response = self._get("/static/js/foo.js")
        csp = response["Content-Security-Policy"]
        script_src = csp.split("script-src")[1].split(";")[0]
        assert "'unsafe-inline'" not in script_src

    def test_404_response_gets_csp_header(self):
        """Respuesta 404 también recibe header CSP."""
        def get_404(request):
            return HttpResponse("Not Found", status=404)

        middleware = CSPMiddleware(get_404)
        request = self.factory.get("/pagina-inexistente/")
        response = middleware(request)
        assert "Content-Security-Policy" in response
