from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.contrib import messages
from django.http import HttpResponse
from analysis.models import StartupAnalysis
from .models import SavedReport
from .utils import PDFReportGenerator

@login_required
def download_pdf(request, analysis_id):
    """
    Renders and serves a letter-sized ReportLab PDF validation report.
    Validates ownership of the startup idea first.
    """
    analysis = get_object_or_404(StartupAnalysis, id=analysis_id)
    
    # Ownership permission check
    if analysis.startup_idea.user != request.user:
        raise PermissionDenied("You do not have access rights to export this validation document.")

    try:
        # Generate raw PDF binary bytes
        pdf_data = PDFReportGenerator.generate(analysis)
        
        # Format download filename
        clean_name = "".join([c if c.isalnum() else "_" for c in analysis.startup_idea.name]).strip("_")
        filename = f"StartupSphere_Report_{clean_name}.pdf"
        
        response = HttpResponse(pdf_data, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
        
    except Exception as e:
        messages.error(request, f"Failed to compilation document payload: {str(e)}")
        return redirect('analysis:report_detail', analysis_id=analysis.id)


@login_required
def toggle_saved(request, analysis_id):
    """
    POST route that toggles saving/bookmarking a report.
    """
    if request.method == 'POST':
        analysis = get_object_or_404(StartupAnalysis, id=analysis_id)
        
        # Check permissions
        if analysis.startup_idea.user != request.user:
            raise PermissionDenied("Unauthorized bookmark request.")
            
        saved_record = SavedReport.objects.filter(user=request.user, startup_analysis=analysis)
        
        if saved_record.exists():
            saved_record.delete()
            messages.success(request, f"Removed bookmark for '{analysis.startup_idea.name}'.")
        else:
            SavedReport.objects.create(user=request.user, startup_analysis=analysis)
            messages.success(request, f"Saved report for '{analysis.startup_idea.name}' to dashboard bookmarks.")
            
    # Try redirecting back to visual origin, fall back to dashboard
    return redirect(request.META.get('HTTP_REFERER', 'dashboard:index'))
