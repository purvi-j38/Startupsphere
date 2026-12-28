from datetime import timedelta

from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.utils import timezone

from analysis.services import cleanup_expired_cache
from startup.models import StartupIdea


class Command(BaseCommand):
    help = "Clears expired Gemini cache entries, expired Django sessions, and stale orphan StartupIdea rows."

    def add_arguments(self, parser):
        parser.add_argument(
            "--orphan-hours",
            type=int,
            default=24,
            help="Delete StartupIdea rows without an analysis older than this many hours (default: 24).",
        )

    def handle(self, *args, **options):
        removed_cache = cleanup_expired_cache()
        self.stdout.write(f"Removed {removed_cache} expired GeminiAnalysisCache row(s).")

        call_command("clearsessions")
        self.stdout.write("Cleared expired Django sessions.")

        orphan_hours = max(1, options["orphan_hours"])
        cutoff = timezone.now() - timedelta(hours=orphan_hours)
        removed_orphans, _ = StartupIdea.objects.filter(
            analysis__isnull=True,
            created_at__lt=cutoff,
        ).delete()
        self.stdout.write(f"Removed {removed_orphans} orphaned StartupIdea row(s) older than {orphan_hours}h.")
