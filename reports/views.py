import logging

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.cache import caches
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.utils.http import url_has_allowed_host_and_scheme

from analysis.models import StartupAnalysis
from .models import SavedReport
from .utils import PDFReportGenerator

logger = logging.getLogger(__name__)


def _pdf_rate_limited(user_id: int) -> bool:
    """Per-user hourly limit on CPU-intensive PDF generation."""
    limit = int(getattr(settings, "RATE_LIMIT_PDF", 20))
    if limit <= 0:
        return False
    try:
        rl_cache = caches["ratelimit"]
    except Exception:
        rl_cache = caches["default"]
    key = f"rl:pdf:uid:{user_id}"
    if rl_cache.add(key, 1, timeout=3600):
        return False
    try:
        return rl_cache.incr(key) > limit
    except ValueError:
        rl_cache.set(key, 1, timeout=3600)
        return False


@login_required
def download_pdf(request, analysis_id):
    """
    Renders and serves a letter-sized ReportLab PDF validation report.
    Validates ownership of the startup idea inside the lookup to avoid ID enumeration.
    """
    analysis = get_object_or_404(
        StartupAnalysis,
        id=analysis_id,
        startup_idea__user=request.user,
    )

    if _pdf_rate_limited(request.user.pk):
        messages.error(request, "PDF download rate limit reached. Please wait a bit before exporting again.")
        return redirect('analysis:report_detail', analysis_id=analysis.id)

    try:
        # Generate raw PDF binary bytes
        pdf_data = PDFReportGenerator.generate(analysis)
        
        # Format download filename safely (ASCII only for HTTP header compatibility)
        clean_name = "".join([c if (c.isascii() and c.isalnum()) else "_" for c in analysis.startup_idea.name]).strip("_")
        clean_name = "_".join(part for part in clean_name.split("_") if part)
        if not clean_name:
            clean_name = f"ID_{analysis.id}"
        filename = f"StartupSphere_Report_{clean_name}.pdf"
        
        response = HttpResponse(pdf_data, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
        
    except Exception:
        logger.exception("Failed to compile PDF report for analysis_id=%s", analysis.id)
        messages.error(request, "Failed to generate the PDF report. Please try again.")
        return redirect('analysis:report_detail', analysis_id=analysis.id)


@login_required
def toggle_saved(request, analysis_id):
    """
    POST route that toggles saving/bookmarking a report.
    """
    if request.method == 'POST':
        analysis = get_object_or_404(
            StartupAnalysis,
            id=analysis_id,
            startup_idea__user=request.user,
        )

        saved_obj, created = SavedReport.objects.get_or_create(
            user=request.user,
            startup_analysis=analysis,
        )
        if not created:
            saved_obj.delete()
            messages.success(request, f"Removed bookmark for '{analysis.startup_idea.name}'.")
        else:
            messages.success(request, f"Saved report for '{analysis.startup_idea.name}' to dashboard bookmarks.")

    referer = request.META.get('HTTP_REFERER', '')
    if referer and url_has_allowed_host_and_scheme(
        url=referer,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(referer)
    return redirect('dashboard:index')
