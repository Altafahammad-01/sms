from django.apps import AppConfig


class AcademicManagementConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "academics"
    # Keep the established label to preserve existing migrations and DB tables.
    label = "core"
    verbose_name = "Academic Management"
