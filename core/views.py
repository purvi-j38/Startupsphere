from django.db import connection
from django.db.models import Avg
from django.http import JsonResponse
from django.shortcuts import render
from startup.models import StartupIdea
from analysis.models import StartupAnalysis


def healthz(request):
    """Lightweight health check that verifies DB connectivity without exposing internals."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        return JsonResponse({"status": "unavailable"}, status=503)
    return JsonResponse({"status": "ok"})


def landing(request):
    """
    Renders the platform landing page containing features, metrics, and call-to-actions.
    """
    try:
        total_ideas = StartupIdea.objects.count()
        total_reports = StartupAnalysis.objects.count()
        avg_val = StartupAnalysis.objects.aggregate(avg=Avg('score'))['avg']
        avg_score = round(avg_val) if avg_val is not None else 0
    except Exception:
        # Graceful defaults if migrations haven't run or tables missing
        total_ideas = 0
        total_reports = 0
        avg_score = 0

    context = {
        'total_ideas': total_ideas,
        'total_reports': total_reports,
        'avg_score': avg_score,
    }
    return render(request, 'core/landing.html', context)
