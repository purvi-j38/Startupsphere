import logging
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import redirect, render
from django.utils import timezone

from analysis.models import StartupAnalysis
from analysis.services import StartupValidatorAI
from .forms import StartupIdeaForm
from .models import StartupIdea

logger = logging.getLogger(__name__)

MAX_SUBMISSIONS_PER_HOUR = 10


@login_required
def submit_idea(request):
    """
    Submits a new startup idea for validation. Runs the AI Consultant services 
    synchronously and creates a validation report.
    """
    if request.method == 'POST':
        one_hour_ago = timezone.now() - timedelta(hours=1)
        recent_count = StartupIdea.objects.filter(
            user=request.user,
            created_at__gte=one_hour_ago,
        ).count()
        if recent_count >= MAX_SUBMISSIONS_PER_HOUR:
            messages.error(
                request,
                f"Rate limit reached: you can submit up to {MAX_SUBMISSIONS_PER_HOUR} ideas per hour. Please try again later."
            )
            return redirect('startup:submit')

        form = StartupIdeaForm(request.POST)
        if form.is_valid():
            # Save raw idea
            idea = form.save(commit=False)
            idea.user = request.user
            idea.save()
            
            # Run AI or mock validator
            try:
                analysis_data = StartupValidatorAI.analyze(idea)
                
                # Save processed details natively in MySQL JSON columns
                analysis = StartupAnalysis.objects.create(
                    startup_idea=idea,
                    score=analysis_data.get('score', 75),
                    problem_analysis=analysis_data.get('problem_analysis', ''),
                    audience_analysis=analysis_data.get('audience_analysis', ''),
                    market_potential=analysis_data.get('market_potential', {}),
                    competitor_analysis=analysis_data.get('competitor_analysis', []),
                    swot_analysis=analysis_data.get('swot_analysis', {}),
                    revenue_model=analysis_data.get('revenue_model', ''),
                    mvp_suggestions=analysis_data.get('mvp_suggestions', ''),
                    investment_requirement=analysis_data.get('investment_requirement', ''),
                    marketing_strategies=analysis_data.get('marketing_strategies', ''),
                    business_names=analysis_data.get('business_names', []),
                    taglines=analysis_data.get('taglines', []),
                    future_scope=analysis_data.get('future_scope', ''),
                    risks_challenges=analysis_data.get('risks_challenges', ''),
                    tech_stack=analysis_data.get('tech_stack', {}),
                    investor_pitch=analysis_data.get('investor_pitch', ''),
                    elevator_pitch=analysis_data.get('elevator_pitch', ''),
                    growth_roadmap=analysis_data.get('growth_roadmap', []),
                    validation_summary=analysis_data.get('validation_summary', ''),
                    pitching_guide=analysis_data.get('pitching_guide', ''),
                    modification_suggestions=analysis_data.get('modification_suggestions', ''),
                    nlp_insights=analysis_data.get('nlp_insights', {}),
                    verdict=analysis_data.get('verdict', ''),
                    structured_output=analysis_data.get('structured_output', {}),
                    cache_key=analysis_data.get('cache_key', ''),
                )
                
                messages.success(request, f"Analysis for target '{idea.name}' succeeded!")
                return redirect('analysis:report_detail', analysis_id=analysis.id)
                
            except Exception:
                # Cleanup idea if analysis breaks completely
                logger.exception("Error during startup idea AI processing for user_id=%s", request.user.pk)
                idea.delete()
                messages.error(
                    request,
                    "An unexpected error occurred while analyzing your idea. Please try again shortly."
                )
                return redirect('startup:submit')
        else:
            messages.error(request, "Please correct structural errors below before generating results.")
    else:
        form = StartupIdeaForm()
        
    return render(request, 'startup/submit.html', {'form': form})


@login_required
def list_ideas(request):
    """
    Lists past submissions with query filters for searching titles, industries or locations.
    """
    ideas = StartupIdea.objects.filter(user=request.user).select_related('analysis')
    
    # Live Search filters
    search_query = request.GET.get('search', '').strip()
    industry_filter = request.GET.get('industry', '').strip()
    
    if search_query:
        ideas = ideas.filter(
            Q(name__icontains=search_query)
            | Q(industry__icontains=search_query)
            | Q(target_country__icontains=search_query)
            | Q(location_area__icontains=search_query)
        )
    
    if industry_filter:
        ideas = ideas.filter(industry__icontains=industry_filter)
        
    # Compile a unique list of submitted industries for user filters
    unique_industries = StartupIdea.objects.filter(user=request.user).values_list('industry', flat=True).distinct()
        
    context = {
        'ideas': ideas,
        'search_query': search_query,
        'industry_filter': industry_filter,
        'unique_industries': unique_industries
    }
    return render(request, 'startup/list.html', context)
