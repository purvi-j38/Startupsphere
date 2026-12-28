import os
import sys

from django.apps import AppConfig


class AnalysisConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "analysis"

    def ready(self):
        from django.conf import settings

        if not getattr(settings, "NLP_PREWARM_ON_STARTUP", True):
            return

        # Skip management/build commands that do not serve requests
        argv_str = " ".join(sys.argv).lower()
        skip_cmds = (
            "makemigrations", "migrate", "collectstatic", "test",
            "shell", "check", "dbshell", "dumpdata", "loaddata",
            "createsuperuser", "showmigrations", "help", "cleanup_expired_data",
        )
        if any(cmd in argv_str for cmd in skip_cmds):
            return

        # Under Django's dev autoreloader, only pre-warm in the child server process
        if "runserver" in argv_str and os.environ.get("RUN_MAIN") != "true":
            return

        from analysis.nlp.models_loader import prewarm_nlp_models
        prewarm_nlp_models()
