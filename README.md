# StartupSphere

StartupSphere is a web-based platform designed to help entrepreneurs evaluate startup ideas through AI-driven business analysis. The application generates comprehensive validation reports, providing insights into market potential, business feasibility, competitive positioning, execution planning, and growth opportunities.

Built with Django and MySQL, the platform combines modern web technologies with Google's Gemini AI to deliver structured business intelligence through an intuitive interface.

---

## Features

- Secure user registration and authentication
- Startup idea submission and management
- AI-powered startup validation
- Business viability scoring
- SWOT analysis
- Market sizing (TAM, SAM, SOM)
- Competitor analysis
- Business Model Canvas
- Revenue model and pricing recommendations
- Technology stack recommendations
- Go-to-Market strategy
- 12-month execution roadmap
- Dashboard analytics and visualizations
- Bookmark and manage generated reports
- Executive PDF report generation

---

## Technology Stack

### Backend
- Python
- Django
- MySQL
- PyMySQL

### Frontend
- HTML5
- CSS3
- Bootstrap 5
- JavaScript

### AI
- Google Gemini API

### Reporting
- ReportLab

---

## Project Structure

```
StartupSphere/
│
├── accounts/          # Authentication
├── analysis/          # AI analysis engine
├── core/              # Landing page and common views
├── dashboard/         # Dashboard and analytics
├── reports/           # Report generation and PDF export
├── startup/           # Startup submission workflow
├── static/            # Static assets
├── templates/         # HTML templates
├── startupsphere/     # Project configuration
│
├── manage.py
├── requirements.txt
└── .env.example
```

---

## Installation

### Clone the repository

```bash
git clone https://github.com/purvi-j38/Startupsphere.git
cd Startupsphere
```

### Create a virtual environment

```bash
python -m venv .venv
```

Activate the virtual environment.

**Windows**

```bash
.venv\Scripts\activate
```

**Linux/macOS**

```bash
source .venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

---

## Database Setup

Create a MySQL database.

```sql
CREATE DATABASE startupsphere;
```

Create a `.env` file using `.env.example` as a reference.

Example:

```env
SECRET_KEY=your_secret_key

DEBUG=True

DB_NAME=startupsphere
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=127.0.0.1
DB_PORT=3306

GEMINI_API_KEY=your_api_key
```

---

## Apply Migrations

```bash
python manage.py migrate
```

(Optional)

```bash
python manage.py createsuperuser
```

---

## Running the Application

```bash
python manage.py runserver
```

Open:

```
http://127.0.0.1:8000/
```

---

## Application Workflow

1. Register an account.
2. Sign in to the dashboard.
3. Submit a startup idea.
4. Generate a business validation report.
5. Review the generated business insights.
6. Bookmark reports for future reference.
7. Export reports as PDF.

---

## Report Overview

Each report includes:

- Startup Viability Score
- Executive Summary
- Problem Analysis
- Customer Persona Analysis
- SWOT Analysis
- Market Opportunity Assessment
- Competitor Analysis
- Business Model Canvas
- Revenue Strategy
- Financial Projections
- Technology Recommendations
- Go-to-Market Strategy
- Risk Assessment
- Growth Roadmap
- Investor Recommendations

---

## Future Enhancements

- Multi-language support
- Team collaboration
- Investor recommendation engine
- Advanced analytics dashboard
- Email notifications
- Cloud deployment
- Enhanced AI recommendations

---

## Author

**Purvi Jain**

GitHub: https://github.com/purvi-j38
