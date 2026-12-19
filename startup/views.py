from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import StartupIdea
from .forms import StartupIdeaForm
from analysis.services import StartupValidatorAI
from analysis.models import StartupAnalysis

@login_required
def submit_idea(request):
    """
    Submits a new startup idea for validation. Runs the AI Consultant services 
    synchronously and creates a validation report.
    """
    if request.method == 'POST':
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
                )
                
                messages.success(request, f"Analysis for target '{idea.name}' succeeded!")
                return redirect('analysis:report_detail', analysis_id=analysis.id)
                
            except Exception as e:
                # Cleanup idea if analysis breaks completely
                idea.delete()
                messages.error(request, f"An operational error occurred during AI processing: {str(e)}")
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
    ideas = StartupIdea.objects.filter(user=request.user)
    
    # Live Search filters
    search_query = request.GET.get('search', '').strip()
    industry_filter = request.GET.get('industry', '').strip()
    
    if search_query:
        ideas = ideas.filter(name__icontains=search_query)
    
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
