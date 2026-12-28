import logging
import threading
from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import close_old_connections
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone

from analysis.jobs import create_job, finish_job, get_active_job_for_user, get_job, update_job
from analysis.models import StartupAnalysis
from analysis.nlp.corpus import STARTUP_ARCHETYPES
from analysis.services import StartupValidatorAI
from .forms import StartupIdeaForm
from .models import StartupIdea

logger = logging.getLogger(__name__)

# Global cap on concurrent NLP/Gemini validations to prevent OOM on single-worker containers.
_MAX_CONCURRENT = max(1, int(getattr(settings, "MAX_CONCURRENT_VALIDATIONS", 2)))
_VALIDATION_SLOTS = threading.BoundedSemaphore(_MAX_CONCURRENT)


def _create_analysis_record(idea, analysis_data):
    return StartupAnalysis.objects.create(
        startup_idea=idea,
        score=int(analysis_data.get('score') or 0),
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


def _run_validation_worker(job_id: str, user_id: int, idea_id: int):
    close_old_connections()
    idea = None
    slot_acquired = False
    try:
        idea = StartupIdea.objects.filter(pk=idea_id, user_id=user_id).first()
        if idea is None:
            finish_job(job_id, user_id, status="error", error="Submission record could not be loaded.")
            return

        slot_acquired = _VALIDATION_SLOTS.acquire(timeout=30)
        if not slot_acquired:
            try:
                idea.delete()
            except Exception:
                logger.warning("Failed to clean up queued idea_id=%s", idea_id)
            finish_job(
                job_id,
                user_id,
                status="error",
                error="The validation engine is currently busy. Please retry in a few seconds.",
            )
            return

        def _on_progress(step: int, percent: int, message: str):
            update_job(job_id, step=step, percent=percent, message=message)

        analysis_data = StartupValidatorAI.analyze(idea, progress_callback=_on_progress)
        update_job(job_id, step=4, percent=95, message="Saving dossier & preparing interactive report...")
        analysis = _create_analysis_record(idea, analysis_data)
        report_url = reverse('analysis:report_detail', args=[analysis.id])
        finish_job(
            job_id,
            user_id,
            status="done",
            analysis_id=analysis.id,
            report_url=report_url,
            message=f"Dossier for '{idea.name}' is ready!",
        )
    except Exception:
        logger.exception("Async error during startup idea AI processing for user_id=%s idea_id=%s", user_id, idea_id)
        if idea is not None:
            try:
                idea.delete()
            except Exception:
                logger.warning("Failed to clean up orphan idea_id=%s", idea_id)
        finish_job(
            job_id,
            user_id,
            status="error",
            error="An unexpected error occurred while analyzing your idea. Please try again shortly.",
        )
    finally:
        if slot_acquired:
            _VALIDATION_SLOTS.release()
        close_old_connections()


def _is_ajax(request) -> bool:
    return request.headers.get("X-Requested-With") == "XMLHttpRequest"


@login_required
def submit_idea(request):
    """
    Submits a new startup idea for validation.
    - AJAX POSTs return immediately (202) and track live NLP/Gemini progress via
      a background worker thread + polling endpoint (`validation_status`).
    - Standard HTML POSTs remain synchronous for non-JS/test compatibility.
    """
    if request.method == 'POST':
        ajax = _is_ajax(request)

        max_per_hour = int(getattr(settings, 'MAX_SUBMISSIONS_PER_HOUR', 10))
        one_hour_ago = timezone.now() - timedelta(hours=1)
        recent_count = StartupIdea.objects.filter(
            user=request.user,
            created_at__gte=one_hour_ago,
        ).count()
        if recent_count >= max_per_hour:
            msg = f"Rate limit reached: you can submit up to {max_per_hour} ideas per hour. Please try again later."
            if ajax:
                return JsonResponse({"ok": False, "message": msg}, status=429)
            messages.error(request, msg)
            return redirect('startup:submit')

        existing_job = get_active_job_for_user(request.user.pk)
        if existing_job is not None:
            if ajax:
                return JsonResponse(
                    {
                        "ok": True,
                        "reused": True,
                        "job_id": existing_job["job_id"],
                        "status_url": reverse('startup:validation_status', args=[existing_job["job_id"]]),
                    },
                    status=202,
                )
            messages.warning(request, "You already have a validation running. Please wait for it to finish.")
            return redirect('startup:submit')

        form = StartupIdeaForm(request.POST)
        if form.is_valid():
            idea = form.save(commit=False)
            idea.user = request.user
            idea.save()

            if ajax:
                job_id = create_job(request.user.pk, idea.name)
                worker = threading.Thread(
                    target=_run_validation_worker,
                    args=(job_id, request.user.pk, idea.pk),
                    name=f"validate-{job_id[:8]}",
                    daemon=True,
                )
                worker.start()
                return JsonResponse(
                    {
                        "ok": True,
                        "reused": False,
                        "job_id": job_id,
                        "status_url": reverse('startup:validation_status', args=[job_id]),
                    },
                    status=202,
                )

            slot_acquired = _VALIDATION_SLOTS.acquire(timeout=15)
            if not slot_acquired:
                idea.delete()
                messages.error(request, "The validation engine is currently busy. Please retry in a few seconds.")
                return redirect('startup:submit')
            try:
                analysis_data = StartupValidatorAI.analyze(idea)
                analysis = _create_analysis_record(idea, analysis_data)
                messages.success(request, f"Analysis for target '{idea.name}' succeeded!")
                return redirect('analysis:report_detail', analysis_id=analysis.id)
            except Exception:
                logger.exception("Error during startup idea AI processing for user_id=%s", request.user.pk)
                idea.delete()
                messages.error(
                    request,
                    "An unexpected error occurred while analyzing your idea. Please try again shortly."
                )
                return redirect('startup:submit')
            finally:
                _VALIDATION_SLOTS.release()
        else:
            if ajax:
                errors_map = {field: [str(e) for e in errs] for field, errs in form.errors.items()}
                return JsonResponse(
                    {
                        "ok": False,
                        "message": "Please correct the highlighted fields below before running validation.",
                        "errors": errors_map,
                        "non_field_errors": [str(e) for e in form.non_field_errors()],
                    },
                    status=400,
                )
            messages.error(request, "Please correct structural errors below before generating results.")
    else:
        form = StartupIdeaForm()

    taxonomy_labels = [a["label"] for a in STARTUP_ARCHETYPES]
    user_industries = list(
        StartupIdea.objects.filter(user=request.user)
        .values_list('industry', flat=True)
        .distinct()
    )
    industry_suggestions = list(dict.fromkeys([*user_industries, *taxonomy_labels]))

    return render(
        request,
        'startup/submit.html',
        {'form': form, 'industry_suggestions': industry_suggestions},
    )


@login_required
def validation_status(request, job_id: str):
    """Returns live progress JSON for an owner-scoped validation job."""
    job = get_job(job_id, request.user.pk)
    if job is None:
        return JsonResponse(
            {"status": "error", "error": "Validation job expired or not found. Please retry."},
            status=404,
        )
    return JsonResponse(
        {
            "job_id": job["job_id"],
            "status": job["status"],
            "step": job.get("step") or 1,
            "percent": int(job.get("percent") or 0),
            "message": job.get("message") or "",
            "report_url": job.get("report_url") or "",
            "error": job.get("error") or "",
        }
    )


@login_required
def list_ideas(request):
    """
    Lists past submissions with query filters for searching titles, industries or locations.
    """
    ideas_qs = (
        StartupIdea.objects.filter(user=request.user)
        .select_related('analysis')
        .defer('analysis__structured_output', 'analysis__nlp_insights')
    )

    search_query = request.GET.get('search', '').strip()[:100]
    industry_filter = request.GET.get('industry', '').strip()[:100]

    if search_query:
        ideas_qs = ideas_qs.filter(
            Q(name__icontains=search_query)
            | Q(industry__icontains=search_query)
            | Q(target_country__icontains=search_query)
            | Q(location_area__icontains=search_query)
        )

    if industry_filter:
        ideas_qs = ideas_qs.filter(industry__icontains=industry_filter)

    paginator = Paginator(ideas_qs, 12)
    page_obj = paginator.get_page(request.GET.get('page'))

    unique_industries = StartupIdea.objects.filter(user=request.user).values_list('industry', flat=True).distinct()

    context = {
        'ideas': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
        'industry_filter': industry_filter,
        'unique_industries': unique_industries
    }
    return render(request, 'startup/list.html', context)
