from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Max, Avg
from startup.models import StartupIdea
from analysis.models import StartupAnalysis
from reports.models import SavedReport

@login_required
def index(request):
    """
    Assembles user metrics, bookmarks, search summaries, and 
    Chart.js datasets for graphical visualizations.
    """
    user = request.user
    
    # 1. Base Counter Metrics
    user_ideas = StartupIdea.objects.filter(user=user)
    total_ideas = user_ideas.count()
    
    user_analyses = StartupAnalysis.objects.filter(startup_idea__user=user)
    total_reports = user_analyses.count()
    
    # Highest & Average viability rating
    score_aggregates = user_analyses.aggregate(Max('score'), Avg('score'))
    highest_score = score_aggregates['score__max'] or 0
    average_score = round(score_aggregates['score__avg']) if score_aggregates['score__avg'] else 0
    
    # Most popular industry category
    top_industry_query = user_ideas.values('industry').annotate(count=Count('id')).order_by('-count')
    if top_industry_query.exists():
        popular_industry = top_industry_query[0]['industry']
    else:
        popular_industry = "None"
        
    # 2. History Collections
    recent_analyses = user_analyses.select_related('startup_idea').order_by('-created_at')[:5]
    saved_reports = SavedReport.objects.filter(user=user).select_related('startup_analysis__startup_idea')[:5]
    
    # 3. Graphical Analytics - Industry distributions
    industry_stats = user_ideas.values('industry').annotate(count=Count('id')).order_by('-count')[:5]
    industry_labels = [item['industry'] for item in industry_stats]
    industry_counts = [item['count'] for item in industry_stats]
    
    # 4. Graphical Analytics - Score progressions (latest 10, shown chronologically)
    progression_stats = list(
        user_analyses.select_related('startup_idea').order_by('-created_at')[:10]
    )[::-1]
    progression_labels = [item.startup_idea.name[:12] for item in progression_stats]
    progression_scores = [item.score for item in progression_stats]
    
    context = {
        'total_ideas': total_ideas,
        'total_reports': total_reports,
        'highest_score': highest_score,
        'average_score': average_score,
        'popular_industry': popular_industry,
        'recent_analyses': recent_analyses,
        'saved_reports': saved_reports,
        
        # Chart Data
        'industry_labels': industry_labels,
        'industry_counts': industry_counts,
        'progression_labels': progression_labels,
        'progression_scores': progression_scores,
    }
    return render(request, 'dashboard/index.html', context)
