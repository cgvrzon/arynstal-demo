"""
Management command para cargar los 6 servicios en la base de datos.
Usa update_or_create por slug para ser idempotente.

Uso: python manage.py load_services
"""

from django.core.management.base import BaseCommand

from apps.services.models import Service

SERVICES = [
    {
        "name": "Domótica KNX",
        "alias": "Domótica KNX",
        "slug": "domotica-knx",
        "icon": "icon-lightning",
        "order": 1,
        "short_description": "Control inteligente de tu hogar o edificio",
        "description": (
            "Diseño e implementación de sistemas de domótica KNX para el "
            "control total de tu vivienda o edificio comercial."
        ),
        "panel_description": (
            "Transformamos hogares y edificios en espacios inteligentes con "
            "el estándar KNX, líder mundial en automatización. Control total "
            "de iluminación, climatización y seguridad desde un único sistema "
            "integrado que reduce el consumo energético hasta un 40%."
        ),
        "features": (
            "Viviendas inteligentes\n"
            "Edificios comerciales\n"
            "Control de iluminación\n"
            "Gestión energética"
        ),
    },
    {
        "name": "Sistemas Eléctricos",
        "alias": "Sistemas Eléctricos",
        "slug": "sistemas-electricos",
        "icon": "icon-gear",
        "order": 2,
        "short_description": "Instalaciones eléctricas certificadas",
        "description": (
            "Instalaciones eléctricas completas para viviendas, oficinas y "
            "naves industriales con todas las certificaciones reglamentarias."
        ),
        "panel_description": (
            "Ejecutamos instalaciones eléctricas completas para obra nueva y "
            "rehabilitación con certificación oficial. Cuadros eléctricos, "
            "canalizaciones, puntos de recarga y toda la documentación técnica "
            "que tu proyecto necesita."
        ),
        "features": (
            "Instalaciones nuevas\n"
            "Cuadros eléctricos\n"
            "Certificados ICT/REBT\n"
            "Mantenimiento preventivo"
        ),
    },
    {
        "name": "Reformas Integrales",
        "alias": "Reformas Integrales",
        "slug": "reformas-integrales",
        "icon": "icon-house",
        "order": 3,
        "short_description": "Reformas completas llave en mano",
        "description": (
            "Reformas integrales de viviendas y locales comerciales con "
            "todas las instalaciones incluidas."
        ),
        "panel_description": (
            "Gestionamos la reforma completa de tu espacio, coordinando cada "
            "gremio y fase del proyecto para entregarte un resultado llave en "
            "mano. Hogares, locales comerciales y oficinas transformados con "
            "diseño funcional y acabados de calidad."
        ),
        "features": (
            "Hogares y pisos\n"
            "Chalets y unifamiliares\n"
            "Locales comerciales\n"
            "Despachos y oficinas"
        ),
    },
    {
        "name": "Climatización",
        "alias": "Climatización",
        "slug": "climatizacion",
        "icon": "icon-hvac",
        "order": 4,
        "short_description": "Aerotermia, AC y suelo radiante",
        "description": (
            "Instalación y mantenimiento de sistemas de climatización: "
            "aerotermia, aire acondicionado y suelo radiante."
        ),
        "panel_description": (
            "Diseñamos soluciones de climatización a medida con las "
            "tecnologías más eficientes del mercado. Desde aerotermia de "
            "última generación hasta sistemas de suelo radiante, garantizamos "
            "el confort térmico de tu espacio durante todo el año."
        ),
        "features": (
            "Aerotermia\n"
            "Aire acondicionado\n"
            "Suelo radiante\n"
            "Mantenimiento HVAC"
        ),
    },
    {
        "name": "Gestión Técnica",
        "alias": "Gestión Técnica",
        "slug": "gestion-tecnica",
        "icon": "icon-shield-check",
        "order": 5,
        "short_description": "Planificación y control de proyectos técnicos",
        "description": (
            "Servicio integral de gestión técnica: planificación, "
            "presupuestación y coordinación de proyectos de instalaciones."
        ),
        "panel_description": (
            "Asumimos la dirección técnica integral de proyectos de "
            "instalaciones, desde la planificación inicial hasta la entrega "
            "final. Control riguroso de calidad, plazos y presupuesto para "
            "que tu inversión esté siempre protegida."
        ),
        "features": (
            "Planificación de proyectos\n"
            "Control de calidad\n"
            "Gestión de presupuestos\n"
            "Coordinación de equipos"
        ),
    },
    {
        "name": "Subcontrataciones",
        "alias": "Subcontrataciones",
        "slug": "subcontrataciones",
        "icon": "icon-chart",
        "order": 6,
        "short_description": "Servicios para sector energético e industrial",
        "description": (
            "Subcontratación especializada para empresas del sector "
            "energético, industrial y de instalaciones."
        ),
        "panel_description": (
            "Colaboramos como socios técnicos especializados con empresas "
            "líderes del sector energético e industrial en Catalunya. Equipos "
            "cualificados, cumplimiento normativo y capacidad de ejecución en "
            "proyectos de alta exigencia."
        ),
        "features": (
            "Sector energético\n"
            "Plantas industriales\n"
            "Mantenimiento preventivo\n"
            "Grandes infraestructuras"
        ),
    },
]


class Command(BaseCommand):
    help = "Carga los 6 servicios de Arynstal (idempotente)"

    def handle(self, *args, **options):
        for data in SERVICES:
            slug = data.pop("slug")
            service, created = Service.objects.update_or_create(
                slug=slug, defaults=data
            )
            data["slug"] = slug  # Restore for potential re-run
            status = "creado" if created else "actualizado"
            self.stdout.write(f"  {service.order}. {service.name} — {status}")

        self.stdout.write(self.style.SUCCESS(f"\n{len(SERVICES)} servicios cargados."))
