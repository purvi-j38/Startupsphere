from http.cookies import Morsel
from django.db import utils
from django.http import HttpResponse

# Python <3.14 does not recognize the CHIPS `Partitioned` cookie attribute by default.
Morsel._reserved.setdefault("partitioned", "Partitioned")
if isinstance(getattr(Morsel, "_flags", None), set):
    Morsel._flags.add("partitioned")

class SecurityHeadersMiddleware:
    """
    Attaches defense-in-depth browser security headers (CSP, Permissions-Policy,
    COOP) to every response without breaking Bootstrap/Chart.js/Fonts or HF Spaces framing.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        from django.conf import settings

        response = self.get_response(request)
        response.setdefault(
            "Permissions-Policy",
            "camera=(), microphone=(), geolocation=(), payment=()",
        )
        response.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        response.setdefault("Cross-Origin-Resource-Policy", "same-origin")
        response.setdefault("X-Permitted-Cross-Domain-Policies", "none")
        response.setdefault("X-Content-Type-Options", "nosniff")
        response.setdefault("Referrer-Policy", "same-origin")

        if getattr(settings, "HF_EMBED_COOKIES", False):
            # Append CHIPS `Partitioned` attribute to cookies so SameSite=None stays
            # isolated strictly to the top-level huggingface.co Space origin.
            for cookie_name in (settings.SESSION_COOKIE_NAME, settings.CSRF_COOKIE_NAME):
                morsel = response.cookies.get(cookie_name)
                if morsel is not None:
                    morsel["samesite"] = "None"
                    morsel["secure"] = True
                    morsel["partitioned"] = True

        frame_ancestors = "'self' https://huggingface.co" if getattr(settings, "ON_HF_SPACES", False) else "'none'"
        csp = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com https://cdn.jsdelivr.net data:; "
            "img-src 'self' data: https:; "
            "connect-src 'self'; "
            "frame-src 'self' data:; "
            "object-src 'none'; "
            "base-uri 'self'; "
            "form-action 'self'; "
            f"frame-ancestors {frame_ancestors};"
        )
        response.setdefault("Content-Security-Policy", csp)
        return response


class DatabaseConnectionMiddleware:
    """
    Catches database connection issues (e.g. MySQL not running or bad credentials)
    and returns a clean, detailed diagnosis page rather than a raw server crash.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            return self.get_response(request)
        except (utils.OperationalError, utils.InterfaceError) as e:
            # Let default Django debugger run in administrative terminal if requested, 
            # but provide a beautiful recovery template for general user feedback.
            return self.handle_database_error(request, e)

    def handle_database_error(self, request, exception):
        from django.conf import settings
        from django.utils.html import escape

        if not settings.DEBUG:
            html = """
            <!DOCTYPE html>
            <html lang="en">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>Service Temporarily Unavailable - StartupSphere AI</title>
                <style>
                    body { background: #0f172a; color: #f8fafc; font-family: system-ui, sans-serif; min-height: 100vh; display: flex; align-items: center; justify-content: center; margin: 0; padding: 2rem; }
                    .card { background: rgba(30,41,59,0.85); border: 1px solid rgba(255,255,255,0.1); border-radius: 20px; padding: 2.5rem; max-width: 520px; text-align: center; }
                    h1 { margin-top: 0; font-size: 1.5rem; }
                    p { color: #cbd5e1; line-height: 1.6; }
                    .btn-retry { display: inline-block; background: #4f46e5; color: #fff; text-decoration: none; border-radius: 10px; padding: 0.75rem 1.5rem; font-weight: 600; margin-top: 1rem; }
                </style>
            </head>
            <body>
                <div class="card">
                    <h1>Service Temporarily Unavailable</h1>
                    <p>We are currently unable to reach our database service. Please try again in a few moments.</p>
                    <a href="" class="btn-retry">Retry</a>
                </div>
            </body>
            </html>
            """
            resp = HttpResponse(html, status=503)
            resp["Retry-After"] = "30"
            return resp

        db_settings = settings.DATABASES.get('default', {})
        db_name = escape(str(db_settings.get('NAME', 'Not set')))
        db_user = escape(str(db_settings.get('USER', 'Not set')))
        db_host = escape(str(db_settings.get('HOST', 'Not set')))
        db_port = escape(str(db_settings.get('PORT', 'Not set')))

        html = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Database Connection Error - StartupSphere AI</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
            <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;600;700&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap" rel="stylesheet">
            <style>
                body {{
                    background: radial-gradient(120% 120% at 50% 10%, #0f172a 40%, #1e1b4b 100%);
                    color: #f8fafc;
                    font-family: 'Plus Jakarta Sans', sans-serif;
                    min-height: 100vh;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    padding: 2rem;
                }}
                .error-card {{
                    background: rgba(30, 41, 59, 0.7);
                    backdrop-filter: blur(16px);
                    border: 1px solid rgba(255, 255, 255, 0.08);
                    border-radius: 24px;
                    padding: 2.5rem;
                    max-width: 650px;
                    width: 100%;
                    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3), 0 0 50px rgba(99, 102, 241, 0.1);
                }}
                .badge {{
                    background: rgba(239, 68, 68, 0.15) !important;
                    color: #ef4444;
                    border: 1px solid rgba(239, 68, 68, 0.3);
                    font-family: 'Space Grotesk', sans-serif;
                    font-weight: 600;
                    letter-spacing: 0.05em;
                }}
                h1 {{
                    font-family: 'Space Grotesk', sans-serif;
                    font-weight: 700;
                    background: linear-gradient(135deg, #ffffff 30%, #a5b4fc 100%);
                    -webkit-background-clip: text;
                    -webkit-text-fill-color: transparent;
                }}
                .config-box {{
                    background: #0b0f19;
                    border-radius: 12px;
                    padding: 1.25rem;
                    font-family: monospace;
                    font-size: 0.9rem;
                    border: 1px solid rgba(255, 255, 255, 0.05);
                }}
                .config-item {{
                    display: flex;
                    justify-content: space-between;
                    margin-bottom: 0.5rem;
                    border-bottom: 1px dashed rgba(255, 255, 255, 0.05);
                    padding-bottom: 0.5rem;
                }}
                .config-item:last-child {{
                    border-bottom: none;
                    margin-bottom: 0;
                    padding-bottom: 0;
                }}
                .label {{ color: #94a3b8; }}
                .val {{ color: #6366f1; font-weight: bold; }}
                .btn-indigo {{
                    background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%);
                    color: white;
                    border: none;
                    font-weight: 600;
                    padding: 0.75rem 1.5rem;
                    border-radius: 12px;
                    transition: all 0.2s ease;
                }}
                .btn-indigo:hover {{
                    transform: translateY(-2px);
                    box-shadow: 0 8px 20px rgba(99, 102, 241, 0.4);
                    color: white;
                }}
            </style>
        </head>
        <body>
            <div class="error-card text-center">
                <span class="badge mb-3 px-3 py-2 rounded-pill uppercase">MySQL Connection Error</span>
                <h1 class="h3 mb-3">Database Connection Failed</h1>
                <p class="text-secondary mb-4">
                    StartupSphere AI requires a running MySQL database server. The application is configured to connect to MySQL via PyMySQL, but the connection could not be established.
                </p>

                <div class="config-box text-start mb-4">
                    <div class="config-item">
                        <span class="label">Database Name (DB_NAME):</span>
                        <span class="val">{db_name}</span>
                    </div>
                    <div class="config-item">
                        <span class="label">Database Host (DB_HOST):</span>
                        <span class="val">{db_host}</span>
                    </div>
                    <div class="config-item">
                        <span class="label">Database User (DB_USER):</span>
                        <span class="val">{db_user}</span>
                    </div>
                    <div class="config-item">
                        <span class="label">Database Port (DB_PORT):</span>
                        <span class="val">{db_port}</span>
                    </div>
                    <div class="config-item">
                        <span class="label">Connector Interface:</span>
                        <span class="val text-success">PyMySQL (Pure Python)</span>
                    </div>
                </div>

                <div class="alert alert-warning text-start mb-4" style="background: rgba(245, 158, 11, 0.1); border-color: rgba(245, 158, 11, 0.2); color: #f59e0b;">
                    <div class="fw-semibold mb-1">Troubleshooting Checklist:</div>
                    <ol class="small ps-3 mb-0">
                        <li>Ensure XAMPP/WAMP or MySQL service is started and running.</li>
                        <li>Verify that the MySQL service is listening on port <strong>{db_port}</strong>.</li>
                        <li>Ensure a database named <strong>"{db_name}"</strong> has been created manually: 
                            <br><code>CREATE DATABASE {db_name};</code>
                        </li>
                        <li>Check database credentials in your local <code>.env</code> file.</li>
                    </ol>
                </div>

                <button class="btn btn-indigo px-4" onclick="window.location.reload();">Retry Connection</button>
            </div>
        </body>
        </html>
        """
        return HttpResponse(html, status=500)
