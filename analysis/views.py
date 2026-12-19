from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from .models import StartupAnalysis
from reports.models import SavedReport

@login_required
def report_detail(request, analysis_id):
    """
    Renders the rich, interactive AI Consultant validation report.
    Enforces user authorization checks to prevent data leaks.
    """
    analysis = get_object_or_404(StartupAnalysis, id=analysis_id)
    
    # Ownership authorization check
    if analysis.startup_idea.user != request.user:
        raise PermissionDenied("You do not have administrative permissions to view this validation report.")
        
    # Check if user has bookmarked/saved this report
    is_saved = SavedReport.objects.filter(
        user=request.user, 
        startup_analysis=analysis
    ).exists()
    
    # Format tech stack categories for dashboard templates
    tech_stack = analysis.tech_stack
    
    context = {
        'analysis': analysis,
        'idea': analysis.startup_idea,
        'is_saved': is_saved,
        'tech_stack': tech_stack,
        'nlp_insights': analysis.nlp_insights or {},
    }
    return render(request, 'analysis/report_detail.html', context)
