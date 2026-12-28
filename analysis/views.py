from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .market_math import compute_tam_sam_som_bars, readability_band
from .models import StartupAnalysis
from reports.models import SavedReport

@login_required
def report_detail(request, analysis_id):
    """
    Renders the rich, interactive AI Consultant validation report.
    Enforces ownership inside the query to prevent ID enumeration.
    """
    analysis = get_object_or_404(
        StartupAnalysis,
        id=analysis_id,
        startup_idea__user=request.user,
    )

    # Check if user has bookmarked/saved this report
    is_saved = SavedReport.objects.filter(
        user=request.user,
        startup_analysis=analysis
    ).exists()

    nlp_insights = analysis.nlp_insights or {}
    flesch = (nlp_insights.get('nltk') or {}).get('flesch_reading_ease')

    context = {
        'analysis': analysis,
        'idea': analysis.startup_idea,
        'is_saved': is_saved,
        'tech_stack': analysis.tech_stack,
        'nlp_insights': nlp_insights,
        's': analysis.structured_output or {},
        'market_bars': compute_tam_sam_som_bars(analysis.market_potential),
        'readability_label': readability_band(flesch),
    }
    return render(request, 'analysis/report_detail.html', context)
