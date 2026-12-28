---
title: StartupSphere AI
emoji: 🚀
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

# StartupSphere AI

StartupSphere AI is a full-stack venture validation platform built with Django, MySQL, a 6-engine local NLP pipeline, and Google's Gemini API. It evaluates startup ideas and produces structured, evidence-grounded intelligence dossiers with interactive dashboards and dark-themed executive PDF exports.

---

## Key Features

- **Secure Founder Accounts** — Registration, login, profile background metadata, password change, tokenized email password reset, CSRF protection, and per-IP/per-account rate limiting.
- **Hybrid AI Validation Pipeline**
  - **6 Local NLP Engines** (always run first for deterministic input clarity scoring & diagnostics):
    - **spaCy** (`en_core_web_sm`) — named entity recognition, POS tagging, lemmatization, and buyer noun-chunks
    - **NLTK** — tokenization, stemming, VADER sentiment/urgency scoring, and Flesch readability
    - **scikit-learn** — domain, intent, and input-quality/spam classification
    - **Gensim** — submission-grounded LDA topic extraction & LSI taxonomy similarity
    - **YAKE** — unsupervised keyword & keyphrase extraction
    - **FastEmbed ONNX** (`sentence-transformers/all-MiniLM-L6-v2`) — lightweight local ONNX semantic embeddings (no PyTorch) for fit scoring and workspace overlap detection
  - **Google Gemini API Enrichment** — Structured Pydantic-validated strategic analysis (verdict rubric, SWOT, TAM/SAM/SOM estimates, competitors, pricing, MVP steps, tech stack, 12-month roadmap, risks, pitching guide, and pivot ideas), optionally enriched with Google Search Grounding.
- **Persistent MySQL Caching** — 7-day validated response cache (`GeminiAnalysisCache`) to avoid redundant API calls.
- **Interactive Dashboard & Archive** — KPI tracking, Chart.js analytics, search/filter with pagination, and report bookmarks.
- **Executive PDF Export** — ReportLab-generated consulting dossiers with Unicode currency support (`$`, `₹`, `€`, `£`), proportional TAM/SAM/SOM bars, SWOT matrix, and NLP telemetry.
- **Production & Hugging Face Ready** — Dockerized with Gunicorn, WhiteNoise, offline-cached NLP models, strict TLS for managed MySQL (`PyMySQL` + `certifi`), security headers (CSP, HSTS, COOP, CORP, Permissions-Policy), `/healthz/` probe, and owner-locked rate-limited admin access.

---

## Technology Stack

- **Backend:** Python 3.11, Django 5, Gunicorn, WhiteNoise
- **Database:** MySQL / TiDB Cloud / Aiven via PyMySQL (TLS verified)
- **NLP & AI:** spaCy, NLTK, scikit-learn, Gensim, YAKE, FastEmbed ONNX Runtime (`all-MiniLM-L6-v2`), Google Gemini API (`google-genai`), Pydantic v2
- **Frontend:** HTML5, CSS3, Bootstrap 5, Bootstrap Icons, Chart.js, JavaScript
- **PDF Reporting:** ReportLab

---

## Project Structure

```text
Startupsphere/
├── accounts/          # Authentication, profiles, password reset & rate limiting
├── analysis/          # Hybrid NLP + Gemini validation engine, schemas & caching
│   ├── nlp/           # 6-library local NLP pipeline & model loader
│   └── templatetags/  # Safe markdown & URL template filters
├── core/              # Landing page, healthz check & cleanup management command
├── dashboard/         # Portfolio metrics & Chart.js visualizations
├── reports/           # Bookmarks & ReportLab PDF generator
├── startup/           # Idea submission, async job polling & proposal archive
├── startupsphere/     # Settings, WSGI/ASGI, URL routing & security middleware
├── static/            # CSS & JS assets
├── templates/         # Django HTML templates (including 404/500 pages)
├── Dockerfile         # Non-root CPU-only production container (port 7860)
├── entrypoint.sh      # DB cold-start wait, migrations & Gunicorn launcher
├── requirements.txt   # Python dependencies
├── .env.example       # Local environment template
├── LICENSE            # Proprietary — All Rights Reserved
└── manage.py
```

---

## Local Setup

### 1. Clone & install

```bash
git clone https://github.com/purvi-j38/Startupsphere.git
cd Startupsphere
python -m venv .venv
```

Activate the virtual environment:

- **Windows:** `.venv\Scripts\activate`
- **Linux/macOS:** `source .venv/bin/activate`

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 2. Configure environment variables

Copy `.env.example` to `.env` and fill in your values (never commit `.env`):

```env
SECRET_KEY=replace-with-a-long-random-string
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=startupsphere
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_HOST=127.0.0.1
DB_PORT=3306

USE_GEMINI_ENRICHMENT=True
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

*(Leave `GEMINI_API_KEY` blank to run local 6-engine NLP diagnostics only.)*

### 3. Migrate & run

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Visit `http://127.0.0.1:8000/`.

---

## Deploying to Hugging Face Spaces (Docker)

1. Push the repository to a **Docker** Hugging Face Space (`app_port: 7860` is configured in the YAML header above).
2. In **Space → Settings → Variables and secrets**, add:
   - `DEBUG=False`
   - `SECRET_KEY` (fresh 50+ character random string)
   - `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_SSL=True` (managed MySQL such as TiDB Cloud Serverless or Aiven)
   - `GEMINI_API_KEY` (and optional `GEMINI_MODEL`)
   - `SITE_URL=https://<your-hf-username>-<space-name>.hf.space`
   - `ADMIN_URL=<random-secret-path>/` (or `ADMIN_ENABLED=False` to disable the admin UI entirely)
   - `ADMIN_ALLOWED_USERNAME=<your-admin-username>` (locks admin access strictly to your account)
   - `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS=True`, `DEFAULT_FROM_EMAIL` (for password reset emails)
3. See `hf_secrets.example.txt` for optional tuning variables (rate limits, concurrency caps, iframe cookie handling).
4. Periodically run housekeeping to prune expired cache entries, sessions, and stale orphan submissions:

```bash
python manage.py cleanup_expired_data
```

---

## Security Highlights

- Fail-closed production checks for `SECRET_KEY` length/entropy and wildcard `ALLOWED_HOSTS`.
- Verified TLS (`ssl.CERT_REQUIRED` + hostname check) for MySQL via `certifi` or `DB_SSL_CA`.
- Strict owner scoping on every dossier, PDF download, bookmark, and async status job.
- Isolated rate-limit cache, atomic counters, concurrency semaphore, and global hourly AI budget guard.
- Owner-locked, superuser-only, rate-limited Django Admin with optional secret URL or full disable switch.
- Hardened response headers (`CSP`, `HSTS`, `COOP`, `CORP`, `Permissions-Policy`, `X-Content-Type-Options`, `Referrer-Policy`) and `HttpOnly` / `SameSite` / `Secure` cookies.

---

## License & Copyright

**Copyright © 2026 Purvi Jain. All Rights Reserved.**

This repository and all associated source code, design assets, NLP pipelines, documentation, and generated templates are the exclusive proprietary property of **Purvi Jain**. No license or permission is granted to any other person or entity to copy, modify, merge, publish, distribute, sublicense, sell, or otherwise use any part of this software, in whole or in part, without the prior written consent of **Purvi Jain**.

See the [LICENSE](LICENSE) file for the full notice.

---

## Author

**Purvi Jain**  
GitHub: [https://github.com/purvi-j38](https://github.com/purvi-j38)
