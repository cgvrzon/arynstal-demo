"""
Tests para la app Services.

Cubre:
- Propiedades del modelo Service (features_list, display_name)
- Vista pública de servicios (status, contexto, filtrado, json_script)
"""

from django.test import TestCase, Client
from django.urls import reverse

from apps.services.models import Service


# =============================================================================
# HELPERS
# =============================================================================

def create_service(**kwargs) -> Service:
    """Crea un Service con valores mínimos válidos, sobreescribibles vía kwargs."""
    defaults = {
        "name": "Servicio Test",
        "description": "Descripción de prueba para el servicio.",
        "is_active": True,
        "order": 1,
    }
    defaults.update(kwargs)
    return Service.objects.create(**defaults)


# =============================================================================
# TESTS: PROPIEDAD features_list
# =============================================================================

class FeaturesListPropertyTest(TestCase):
    """Tests para Service.features_list."""

    def test_features_list_with_data(self):
        """Devuelve lista de strings cuando features tiene contenido."""
        service = create_service(
            features="Característica uno\nCaracterística dos\nCaracterística tres"
        )
        result = service.features_list
        self.assertEqual(result, ["Característica uno", "Característica dos", "Característica tres"])

    def test_features_list_strips_whitespace(self):
        """Elimina espacios al inicio y final de cada línea."""
        service = create_service(
            features="  Característica con espacios  \n  Otra característica  "
        )
        result = service.features_list
        self.assertEqual(result, ["Característica con espacios", "Otra característica"])

    def test_features_list_skips_empty_lines(self):
        """Ignora líneas vacías entre características."""
        service = create_service(
            features="Primera\n\nSegunda\n\n\nTercera"
        )
        result = service.features_list
        self.assertEqual(result, ["Primera", "Segunda", "Tercera"])

    def test_features_list_empty_string(self):
        """Devuelve lista vacía cuando features está vacío."""
        service = create_service(features="")
        self.assertEqual(service.features_list, [])

    def test_features_list_only_whitespace_lines(self):
        """Devuelve lista vacía cuando solo hay líneas en blanco."""
        service = create_service(features="   \n   \n   ")
        self.assertEqual(service.features_list, [])


# =============================================================================
# TESTS: PROPIEDAD display_name
# =============================================================================

class DisplayNamePropertyTest(TestCase):
    """Tests para Service.display_name."""

    def test_display_name_with_alias(self):
        """Devuelve el alias cuando está definido."""
        service = create_service(name="Domótica KNX Profesional", alias="Domótica KNX")
        self.assertEqual(service.display_name, "Domótica KNX")

    def test_display_name_without_alias_falls_back_to_name(self):
        """Devuelve el nombre completo cuando alias está vacío."""
        service = create_service(name="Instalaciones Eléctricas", alias="")
        self.assertEqual(service.display_name, "Instalaciones Eléctricas")

    def test_display_name_alias_takes_precedence(self):
        """El alias tiene prioridad sobre el name aunque ambos existan."""
        service = create_service(name="Nombre Completo Largo", alias="Corto")
        self.assertNotEqual(service.display_name, "Nombre Completo Largo")
        self.assertEqual(service.display_name, "Corto")


# =============================================================================
# TESTS: VISTA services
# =============================================================================

class ServicesViewTest(TestCase):
    """Tests para la vista pública apps.web.views.services."""

    def setUp(self):
        self.client = Client()
        self.url = reverse("services")

    def test_services_view_returns_200(self):
        """La vista devuelve HTTP 200."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_services_context_contains_services(self):
        """El contexto incluye la clave 'services'."""
        create_service(name="Servicio A", order=1)
        response = self.client.get(self.url)
        self.assertIn("services", response.context)

    def test_services_context_contains_services_data(self):
        """El contexto incluye la clave 'services_data'."""
        create_service(name="Servicio A", order=1)
        response = self.client.get(self.url)
        self.assertIn("services_data", response.context)

    def test_only_active_services_in_context(self):
        """Solo los servicios activos aparecen en el contexto."""
        active = create_service(name="Activo", is_active=True, order=1)
        create_service(name="Inactivo", is_active=False, order=2)
        response = self.client.get(self.url)
        services_qs = response.context["services"]
        self.assertIn(active, services_qs)
        self.assertEqual(services_qs.count(), 1)

    def test_services_data_keyed_by_order(self):
        """services_data usa el campo order como clave."""
        create_service(name="Servicio Uno", order=3)
        response = self.client.get(self.url)
        services_data = response.context["services_data"]
        self.assertIn("3", services_data)

    def test_services_data_uses_display_name(self):
        """services_data usa display_name (alias si existe, name si no)."""
        create_service(name="Nombre Largo", alias="Alias Corto", order=1)
        response = self.client.get(self.url)
        services_data = response.context["services_data"]
        self.assertEqual(services_data["1"]["title"], "Alias Corto")

    def test_services_data_falls_back_to_panel_description(self):
        """services_data usa panel_description cuando está disponible."""
        create_service(
            name="Servicio",
            description="Desc básica",
            panel_description="Desc del panel más detallada",
            order=1,
        )
        response = self.client.get(self.url)
        services_data = response.context["services_data"]
        self.assertEqual(services_data["1"]["description"], "Desc del panel más detallada")

    def test_services_data_falls_back_to_description_when_no_panel_description(self):
        """Cuando panel_description está vacío usa description como fallback."""
        create_service(
            name="Servicio",
            description="Desc básica",
            panel_description="",
            order=1,
        )
        response = self.client.get(self.url)
        services_data = response.context["services_data"]
        self.assertEqual(services_data["1"]["description"], "Desc básica")

    def test_services_data_includes_features_list(self):
        """services_data incluye la lista de características."""
        create_service(
            name="Servicio",
            features="Feature A\nFeature B",
            order=1,
        )
        response = self.client.get(self.url)
        services_data = response.context["services_data"]
        self.assertEqual(services_data["1"]["details"], ["Feature A", "Feature B"])

    def test_services_view_uses_correct_template(self):
        """La vista usa el template pages/services.html."""
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, "pages/services.html")
