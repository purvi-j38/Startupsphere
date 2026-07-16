from django.shortcuts import render
from startup.models import StartupIdea
from analysis.models import StartupAnalysis

def landing(request):
    """
    Renders the platform landing page containing features, metrics, and call-to-actions.
    """
    try:
        total_ideas = StartupIdea.objects.count()
        total_reports = StartupAnalysis.objects.count()
        
        # Calculate average score of generated analyses
        analyses = StartupAnalysis.objects.only('score')
        if analyses.exists():
            avg_score = sum(a.score for a in analyses) // analyses.count()
        else:
            avg_score = 0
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
