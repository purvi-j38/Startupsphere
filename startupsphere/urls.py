from django.conf import settings
from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path

from accounts.views import _is_rate_limited
from core import views as core_views


def _owner_only_has_permission(request) -> bool:
    """Restricts Django Admin strictly to active superusers (and optional single owner username)."""
    user = request.user
    if not (user.is_active and user.is_staff):
        return False
    if getattr(settings, "ADMIN_ONLY_SUPERUSER", True) and not user.is_superuser:
        return False
    allowed_username = (getattr(settings, "ADMIN_ALLOWED_USERNAME", "") or "").strip()
    if allowed_username and user.username.lower() != allowed_username.lower():
        return False
    return True


_orig_admin_login = admin.site.login


def _rate_limited_admin_login(request, extra_context=None):
    if request.method == "POST":
        limit = int(getattr(settings, "RATE_LIMIT_ADMIN_LOGIN", 5))
        attempted_username = (request.POST.get("username") or "").strip().lower()
        ip_limited = _is_rate_limited("admin_login", request, limit=limit, window_seconds=900)
        user_limited = bool(attempted_username) and _is_rate_limited(
            "admin_login_user",
            request,
            limit=limit,
            window_seconds=900,
            identifier=attempted_username,
        )
        if ip_limited or user_limited:
            return HttpResponse(
                "Too many admin sign-in attempts. Please try again later.",
                status=429,
                content_type="text/plain; charset=utf-8",
            )
    return _orig_admin_login(request, extra_context=extra_context)


admin.site.has_permission = _owner_only_has_permission
admin.site.login = _rate_limited_admin_login

urlpatterns = [
    path('healthz/', core_views.healthz, name='healthz'),

    # Unified App URLs
    path('', include('core.urls')),
    path('auth/', include('accounts.urls')),
    path('idea/', include('startup.urls')),
    path('analysis/', include('analysis.urls')),
    path('reports/', include('reports.urls')),
    path('dashboard/', include('dashboard.urls')),
]

if getattr(settings, 'ADMIN_ENABLED', True):
    urlpatterns.insert(0, path(getattr(settings, 'ADMIN_URL', 'admin/'), admin.site.urls))
