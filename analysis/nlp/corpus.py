"""
Curated domain corpus and labeled training datasets for StartupSphere's
local NLP models (scikit-learn classifiers, Gensim LDA/LSI, Sentence Transformers).
"""

STARTUP_ARCHETYPES = [
    {
        "key": "saas",
        "label": "B2B SaaS & Enterprise Software",
        "description": (
            "Cloud-based software as a service platform automating workflows, project management, "
            "CRM, analytics, developer tools, team collaboration, dashboards, subscriptions, API integrations, "
            "and enterprise productivity for businesses and remote teams."
        ),
        "tam": "$315 Billion globally",
        "sam": "$48 Billion target segment",
        "som": "$120 Million initial regional capture",
        "growth_rate": "13.7% CAGR",
        "segmentation": ["SMBs & growing startups", "Mid-market operations teams", "Enterprise IT departments"],
        "competitors": [
            {
                "name": "ClickUp / Monday.com",
                "strength": "Broad horizontal feature set and strong global brand",
                "weakness": "Complex setup and steep learning curve for niche teams",
                "differentiation": "Pre-configured vertical workflows with faster onboarding and automation."
            },
            {
                "name": "Spreadsheets & Legacy ERP",
                "strength": "Familiar interface and low switching friction",
                "weakness": "Manual data entry, silos, and poor real-time visibility",
                "differentiation": "Automated pipelines, live collaboration, and structured audit trails."
            }
        ],
        "swot": {
            "strengths": ["High-margin recurring subscription model", "Low marginal distribution cost", "API-first extensibility", "Measurable ROI for B2B buyers"],
            "weaknesses": ["Competitive customer acquisition costs", "Requires ongoing security and uptime engineering", "Self-serve activation friction", "Churn sensitivity during renewals"],
            "opportunities": ["Embedded AI workflow automation", "Deep integrations with Slack/Workspace/CRM", "Up-market enterprise tier expansion", "Partner and reseller channel programs"],
            "threats": ["Feature replication by incumbents", "Cloud infrastructure cost inflation", "Data privacy regulations (GDPR/SOC 2)", "Vendor consolidation by buyers"]
        },
        "revenue_model": "Tiered SaaS subscription (Starter $19/seat/mo, Growth $49/seat/mo, Enterprise custom) with annual billing discounts and usage-based add-ons.",
        "unit_economics": {"cac": "$180–$450", "ltv": "$1,800–$4,200", "payback": "6–9 months", "gross_margin": "78%–85%"},
        "mvp_steps": [
            "Map the single core workflow and eliminate secondary features.",
            "Build authentication, workspace/tenant model, and core CRUD dashboard.",
            "Add one high-value automation or integration that replaces manual work.",
            "Instrument activation analytics and onboard 15–30 pilot B2B teams.",
            "Validate willingness to pay with Stripe subscription checkout."
        ],
        "budget_split": {"Product & Engineering": 40, "Go-To-Market & Sales": 35, "Operations & Security": 15, "Legal & Admin": 10},
        "tech_stack": {
            "frontend": ["React / Next.js or HTMX", "Tailwind CSS / Bootstrap 5", "TypeScript"],
            "backend": ["Python (Django / FastAPI)", "Celery + Redis for async jobs"],
            "database": ["PostgreSQL", "Redis cache"],
            "deployment": ["Docker", "AWS / GCP Cloud Run", "GitHub Actions CI/CD"]
        },
        "regulatory_risks": "Data protection compliance (GDPR, CCPA, DPDP Act where applicable), SOC 2 Type II readiness for enterprise deals, and strict SLA/uptime commitments.",
        "gtm_channels": ["High-intent SEO & comparison pages", "Product-led free tier / interactive demo", "Targeted LinkedIn outbound to ops leaders", "Integration marketplace listings"],
        "kpis": ["MRR / ARR growth", "Net Revenue Retention (NRR > 110%)", "Monthly Logo Churn (< 2.5%)", "CAC Payback Period", "Activation Rate (Day 7)"],
        "investors_accelerators": "Y Combinator, Techstars, SaaStr-focused seed VCs, Point Nine, Accel, Peak XV (for India), and B2B operator angel syndicates.",
        "name_tokens": ["Flow", "Sync", "Core", "Pulse", "Stack", "Grid", "Ops"],
        "tagline_templates": [
            "Automating {keyword} for modern teams",
            "Your unified workspace for {keyword}",
            "Turn {keyword} bottlenecks into growth",
            "Built to simplify {keyword} at scale",
            "Faster {keyword}, fewer manual steps"
        ],
        "roadmap": [
            ("Phase 1 - Product Discovery & Core MVP (Months 1-3)", ["Interview 25 target buyers to validate workflow pain", "Ship core workspace, auth, and primary automation flow"]),
            ("Phase 2 - Design Partners & Beta Launch (Months 4-6)", ["Onboard 20–50 pilot teams and track weekly retention", "Add top 2 requested third-party integrations"]),
            ("Phase 3 - Self-Serve Growth & Billing (Months 7-9)", ["Launch tiered pricing and automated onboarding", "Publish SEO workflow templates and case studies"]),
            ("Phase 4 - Scale & Enterprise Readiness (Months 10-12)", ["Introduce RBAC, audit logs, and SOC 2 prep", "Expand outbound sales and annual enterprise contracts"])
        ],
        "pivot_ideas": "Narrow down to a single regulated vertical (e.g., legal, healthcare, or manufacturing ops) where incumbents lack compliance workflows, or shift to usage-based API pricing."
    },
    {
        "key": "fintech",
        "label": "FinTech & Financial Services",
        "description": (
            "Digital payments, banking, lending, budgeting, personal finance, investing, crypto, "
            "insurance, invoicing, expense tracking, payroll, credit scoring, remittances, "
            "and micro-finance platforms for consumers, freelancers, and merchants."
        ),
        "tam": "$380 Billion globally",
        "sam": "$62 Billion underserved segment",
        "som": "$210 Million regional capture",
        "growth_rate": "16.5% CAGR",
        "segmentation": ["Young professionals & Gen-Z", "Freelancers & gig workers", "SMBs & micro-merchants"],
        "competitors": [
            {
                "name": "Stripe / Razorpay / PayPal",
                "strength": "Deep regulatory coverage, developer APIs, and massive trust",
                "weakness": "Higher processing fees and rigid onboarding for niche segments",
                "differentiation": "Lower-friction vertical experience tailored to the target user's cash-flow cycle."
            },
            {
                "name": "Traditional Banks",
                "strength": "Licensed capital base and established consumer trust",
                "weakness": "Slow UX, legacy infrastructure, and poor transparency",
                "differentiation": "Instant mobile-first onboarding, real-time alerts, and transparent pricing."
            }
        ],
        "swot": {
            "strengths": ["High transaction frequency and engagement", "Strong switching costs once integrated into cash flow", "Rich proprietary financial data moat", "Clear unit-level monetization"],
            "weaknesses": ["Heavy licensing and KYC/AML compliance cost", "Dependency on sponsor banks/payment rails", "Fraud and chargeback exposure", "Longer trust-building cycle"],
            "opportunities": ["Embedded finance & B2B API licensing", "AI-assisted fraud detection and underwriting", "Cross-border payments and FX margins", "Micro-lending and working-capital products"],
            "threats": ["Regulatory policy shifts from central banks", "Fee compression from incumbent wallets", "Cybersecurity and phishing incidents", "Rising cost of capital"]
        },
        "revenue_model": "Interchange / transaction fee (0.8%–2.2% per settlement), premium subscription tier for analytics/instant payouts, and net interest / referral margins.",
        "unit_economics": {"cac": "$45–$160", "ltv": "$480–$1,400", "payback": "7–12 months", "gross_margin": "60%–75%"},
        "mvp_steps": [
            "Integrate sandbox banking/payment APIs (Stripe Connect, Plaid, or Razorpay Route) instead of building rails.",
            "Build an immutable double-entry ledger schema for accurate balance tracking.",
            "Implement KYC/onboarding simulation and basic fraud/velocity rules.",
            "Test end-to-end flows with 30–50 controlled pilot users before real money volume."
        ],
        "budget_split": {"Compliance, Legal & Licensing": 30, "Engineering & Security": 35, "Customer Acquisition": 25, "Operations & Support": 10},
        "tech_stack": {
            "frontend": ["React / Flutter (mobile-first)", "TypeScript", "Strict CSP headers"],
            "backend": ["Python (Django / FastAPI) or Go", "Idempotent webhook workers"],
            "database": ["PostgreSQL (ACID transactions)", "Encrypted secrets vault"],
            "deployment": ["AWS / GCP (isolated VPC)", "WAF + KMS encryption", "Audit logging"]
        },
        "regulatory_risks": "Mandatory KYC/AML verification, PCI-DSS compliance for card data, local central bank rules (RBI/SEBI in India, FinCEN/SEC in US, FCA in UK), and data localization.",
        "gtm_channels": ["Trust-led financial education content", "Partnering with accounting/freelance platforms", "Referral incentives with verified signup bonuses", "Community webinars"],
        "kpis": ["Total Payment Volume (TPV)", "Take Rate (%)", "Fraud / Chargeback Rate (< 0.5%)", "Monthly Active Transacting Users", "Net Contribution Margin per User"],
        "investors_accelerators": "QED Investors, Ribbit Capital, Fin Capital, Y Combinator, Techstars Fintech, and banking innovation accelerators.",
        "name_tokens": ["Pay", "Vault", "Ledger", "Mint", "Fin", "Cash", "Clear"],
        "tagline_templates": [
            "Smarter {keyword}, zero hidden fees",
            "Transparent {keyword} built for speed",
            "Take control of your {keyword}",
            "Frictionless {keyword} for modern earners",
            "Secure, instant {keyword}"
        ],
        "roadmap": [
            ("Phase 1 - Sandbox Ledger & Compliance Prep (Months 1-3)", ["Select sponsor bank / BaaS provider", "Build ACID ledger and sandbox KYC flow"]),
            ("Phase 2 - Closed Pilot & Security Audit (Months 4-6)", ["Run third-party penetration test", "Onboard 100 pilot accounts with capped limits"]),
            ("Phase 3 - Public Launch & Distribution (Months 7-9)", ["Activate referral loop and partner integrations", "Optimize onboarding drop-off and support SLAs"]),
            ("Phase 4 - Revenue Expansion & Licensing (Months 10-12)", ["Launch premium/credit add-ons", "Expand to adjacent corridors or SMB tier"])
        ],
        "pivot_ideas": "Start as a non-custodial SaaS tool (invoicing, reconciliation, or budgeting) to avoid heavy licensing upfront, then layer embedded payments once user trust is established."
    },
    {
        "key": "healthtech",
        "label": "HealthTech & Digital Wellness",
        "description": (
            "Telemedicine, mental health, fitness tracking, nutrition, diagnostics, hospital "
            "management, patient engagement, electronic health records, preventive care, "
            "wearable health analytics, and chronic disease management."
        ),
        "tam": "$290 Billion globally",
        "sam": "$41 Billion target segment",
        "som": "$95 Million regional capture",
        "growth_rate": "15.2% CAGR",
        "segmentation": ["Health-conscious consumers", "Outpatient clinics & practitioners", "Corporate wellness buyers"],
        "competitors": [
            {
                "name": "Teladoc / Practo / Calm",
                "strength": "Large provider networks and high consumer recognition",
                "weakness": "Generic experience with limited longitudinal personalization",
                "differentiation": "Condition-specific care pathways with measurable adherence tracking."
            }
        ],
        "swot": {
            "strengths": ["Strong intrinsic demand and emotional loyalty", "High retention when integrated into daily habits", "B2B2C employer distribution potential", "Valuable longitudinal outcome data"],
            "weaknesses": ["Strict healthcare privacy regulations", "Long B2B sales cycles with clinics/insurers", "Clinical validation requirements", "High user trust threshold"],
            "opportunities": ["Preventive care & remote patient monitoring", "Employer-sponsored wellness stipends", "AI triage & clinical documentation copilots", "Pharmacy and lab diagnostics partnerships"],
            "threats": ["Medical liability and misinformation risks", "Reimbursement policy changes", "Big Tech health ecosystem competition", "Data breach reputational damage"]
        },
        "revenue_model": "Freemium B2C subscription ($12–$29/mo), per-consultation marketplace fee (15%–20%), or B2B per-employee-per-month (PEPM) employer contracts.",
        "unit_economics": {"cac": "$35–$120", "ltv": "$320–$950", "payback": "6–10 months", "gross_margin": "72%–82%"},
        "mvp_steps": [
            "Validate clinical/wellness boundaries (avoid diagnostic claims unless regulated).",
            "Build patient/user onboarding, symptom or habit intake, and core care workflow.",
            "Integrate secure video/chat or practitioner booking.",
            "Run a 4-week pilot with 1–2 partner clinics or 50 engaged users to measure adherence."
        ],
        "budget_split": {"Product & Clinical UX": 35, "Compliance & Privacy": 25, "Partnerships & GTM": 30, "Operations": 10},
        "tech_stack": {
            "frontend": ["React Native / Flutter", "Accessible web portal"],
            "backend": ["Python (Django / FastAPI)", "FHIR-compatible API design"],
            "database": ["PostgreSQL (encrypted at rest)", "Audit-logged object storage"],
            "deployment": ["HIPAA/DPDP-ready cloud hosting", "End-to-end TLS + RBAC"]
        },
        "regulatory_risks": "HIPAA (US), GDPR special category data (EU), DPDP/DISHA guidelines (India), telemedicine practitioner licensing, and FDA/SaMD rules if performing medical diagnosis.",
        "gtm_channels": ["Clinic/practitioner referral partnerships", "Credible evidence-backed SEO & short-form content", "Employer HR wellness programs", "Patient advocacy communities"],
        "kpis": ["30/90-day Adherence Retention", "User Health Outcome Improvement", "Practitioner Utilization Rate", "Cost per Active Patient", "NPS"],
        "investors_accelerators": "Rock Health, a16z Bio + Health, General Catalyst, Y Combinator, and hospital innovation funds.",
        "name_tokens": ["Care", "Vita", "Med", "Well", "Health", "Pulse", "Cure"],
        "tagline_templates": [
            "Personalized {keyword} built on trust",
            "Making {keyword} accessible every day",
            "Better outcomes through smarter {keyword}",
            "Your companion for {keyword}",
            "Proactive {keyword}, simplified"
        ],
        "roadmap": [
            ("Phase 1 - Clinical Validation & Prototype (Months 1-3)", ["Partner with 2–3 domain advisors", "Build compliant intake and core tracking flow"]),
            ("Phase 2 - Pilot Cohort Study (Months 4-6)", ["Track outcomes across 50–100 pilot users", "Publish early adherence metrics"]),
            ("Phase 3 - Channel Launch (Months 7-9)", ["Launch B2B2C clinic/employer offers", "Refine retention notifications and support"]),
            ("Phase 4 - Scale & Integrations (Months 10-12)", ["Integrate wearables/EHR systems", "Expand practitioner network regionally"])
        ],
        "pivot_ideas": "If direct-to-consumer CAC is too high, pivot to selling workflow/copilots directly to clinics, labs, or corporate HR wellness budgets."
    },
    {
        "key": "edtech",
        "label": "EdTech & Learning Platforms",
        "description": (
            "Online courses, tutoring, skill development, exam preparation, adaptive learning, "
            "coding bootcamps, language learning, corporate training, LMS platforms, "
            "student productivity, career coaching, and educational AI tutors."
        ),
        "tam": "$225 Billion globally",
        "sam": "$34 Billion target segment",
        "som": "$75 Million regional capture",
        "growth_rate": "12.8% CAGR",
        "segmentation": ["K-12 & university students", "Working professionals upskilling", "Schools & corporate L&D teams"],
        "competitors": [
            {
                "name": "Coursera / Udemy / Duolingo",
                "strength": "Massive content catalog and brand authority",
                "weakness": "Low completion rates and one-size-fits-all pacing",
                "differentiation": "Interactive cohort accountability and adaptive, outcome-focused mastery."
            }
        ],
        "swot": {
            "strengths": ["Scalable digital content delivery", "Global addressable audience", "Strong organic word-of-mouth from outcomes", "Clear seasonal demand cycles"],
            "weaknesses": ["Low free-to-paid conversion rates", "Completion/engagement drop-off after week 2", "High competition from free YouTube content", "Price sensitivity among students"],
            "opportunities": ["AI-personalized tutoring and feedback", "B2B corporate upskilling contracts", "Verified micro-credentials and job placement links", "Regional language localization"],
            "threats": ["Free LLM tutors commoditizing static content", "School procurement delays", "Changing curriculum/exam formats", "Rising paid ad costs during peak seasons"]
        },
        "revenue_model": "Subscription ($15–$49/mo), cohort-based program fee ($199–$999), or institutional/enterprise seat licensing.",
        "unit_economics": {"cac": "$20–$95", "ltv": "$180–$720", "payback": "4–8 months", "gross_margin": "75%–88%"},
        "mvp_steps": [
            "Validate learning demand with a manual cohort or interactive landing page waitlist.",
            "Build one complete learning module with active quizzes and progress tracking.",
            "Add streak/accountability feedback loops to boost completion rates.",
            "Measure Week-4 retention and learner outcomes before producing bulk content."
        ],
        "budget_split": {"Curriculum & Product": 35, "Growth & Community": 35, "Engineering": 20, "Operations": 10},
        "tech_stack": {
            "frontend": ["Next.js / React", "Responsive mobile web / PWA"],
            "backend": ["Python (Django)", "Video/CDN streaming integration"],
            "database": ["PostgreSQL", "Object storage (S3/R2)"],
            "deployment": ["Cloud CDN + serverless containers", "Analytics pipeline"]
        },
        "regulatory_risks": "Student data privacy (FERPA/COPPA in US for minors, GDPR/DPDP for parental consent), refund/consumer protection policies, and truthful outcome claims.",
        "gtm_channels": ["Educator/creator partnerships", "Free interactive assessment or practice tool", "YouTube/Instagram micro-lessons", "University ambassador programs"],
        "kpis": ["Course Completion Rate", "Week-4 Active Learner Retention", "Free-to-Paid Conversion (%)", "Learner Outcome / Placement Score", "Referral Rate"],
        "investors_accelerators": "Reach Capital, Owl Ventures, Learn Capital, GSV Ventures, and Y Combinator.",
        "name_tokens": ["Learn", "Edu", "Skill", "Mentor", "Study", "Campus", "Path"],
        "tagline_templates": [
            "Master {keyword} faster, together",
            "Personalized {keyword} that sticks",
            "From beginner to confident in {keyword}",
            "Real outcomes in {keyword}",
            "Adaptive {keyword} for every learner"
        ],
        "roadmap": [
            ("Phase 1 - Pilot Curriculum & Assessment (Months 1-3)", ["Deliver live/hybrid pilot to 30 learners", "Measure learning gains and drop-off points"]),
            ("Phase 2 - Digital Platform MVP (Months 4-6)", ["Automate exercises, feedback, and progress tracking", "Launch free lead-magnet mini-course"]),
            ("Phase 3 - Monetization & Retention (Months 7-9)", ["Launch paid tier and peer accountability", "Build creator/instructor referral loop"]),
            ("Phase 4 - Institutional Expansion (Months 10-12)", ["Package B2B/campus licensing", "Expand to adjacent skill tracks"])
        ],
        "pivot_ideas": "Shift from selling courses directly to students toward B2B corporate training, certification prep, or selling AI grading/tutoring tools to schools."
    },
    {
        "key": "ai_automation",
        "label": "AI, Data & Automation",
        "description": (
            "Artificial intelligence, machine learning, NLP, computer vision, chatbots, copilots, "
            "predictive analytics, document processing, voice assistants, recommendation engines, "
            "and autonomous agent workflows."
        ),
        "tam": "$240 Billion globally",
        "sam": "$45 Billion applied AI segment",
        "som": "$140 Million vertical capture",
        "growth_rate": "28.4% CAGR",
        "segmentation": ["Data-heavy SMBs", "Operations & support teams", "Enterprise innovation units"],
        "competitors": [
            {
                "name": "Horizontal AI Platforms (OpenAI/Microsoft Copilot)",
                "strength": "Massive R&D budgets and general-purpose capabilities",
                "weakness": "Lack of domain-specific guardrails, data connectors, and workflow UX",
                "differentiation": "Vertical accuracy, domain-tuned NLP/ML pipelines, and seamless human-in-the-loop review."
            }
        ],
        "swot": {
            "strengths": ["High ROI through labor and time savings", "Strong buyer urgency and curiosity", "Proprietary feedback loop improves accuracy", "Rapid prototyping cycle"],
            "weaknesses": ["Compute/inference cost volatility", "Accuracy and hallucination risk management", "Data quality dependency", "Buyer skepticism on ROI"],
            "opportunities": ["Replacing legacy manual document workflows", "On-premise/private open-weights deployment", "Domain-specific benchmark datasets", "Outcome-based pricing models"],
            "threats": ["Foundation model commoditization", "AI governance/regulatory compliance (EU AI Act)", "IP/copyright concerns", "Rapidly shifting model landscape"]
        },
        "revenue_model": "Hybrid base platform fee + usage-based pricing (per document, API call, or resolved task), or outcome-based enterprise contracts.",
        "unit_economics": {"cac": "$250–$600", "ltv": "$2,400–$6,000", "payback": "6–10 months", "gross_margin": "65%–78%"},
        "mvp_steps": [
            "Build an evaluation dataset of 50–100 real domain examples before polishing UI.",
            "Combine deterministic rules/local NLP models with human-in-the-loop correction.",
            "Expose clear confidence scores and explainability in the output.",
            "Prove measurable time or error reduction with 5–10 pilot customers."
        ],
        "budget_split": {"ML/NLP Engineering": 45, "Product & Integrations": 25, "GTM & Pilot Sales": 20, "Infra & Compliance": 10},
        "tech_stack": {
            "frontend": ["React / TypeScript", "Interactive review & feedback UI"],
            "backend": ["Python (FastAPI / Django)", "spaCy, scikit-learn, Sentence Transformers"],
            "database": ["PostgreSQL + pgvector", "Redis job queue"],
            "deployment": ["Docker", "GPU/CPU autoscaling", "Model evaluation CI"]
        },
        "regulatory_risks": "EU AI Act risk categorization, data minimization and PII redaction, model bias auditing, and clear disclosure of automated decisions.",
        "gtm_channels": ["Live interactive sandbox demos", "ROI calculator & benchmark case studies", "Direct founder-led outbound", "Developer/open-source community"],
        "kpis": ["Model Precision/Recall/F1 on Eval Set", "Human Override Rate (< 15%)", "Gross Margin after Inference Costs", "Time Saved per Task", "Net Dollar Retention"],
        "investors_accelerators": "Khosla Ventures, Conviction, Sequoia Arc, Y Combinator, and AI-focused seed syndicates.",
        "name_tokens": ["Mind", "Synth", "Vector", "Logic", "Cortex", "Nova", "Insight"],
        "tagline_templates": [
            "Intelligent {keyword}, built for accuracy",
            "Turn unstructured {keyword} into decisions",
            "Automated {keyword} you can actually trust",
            "Real NLP & AI for {keyword}",
            "Faster, explainable {keyword}"
        ],
        "roadmap": [
            ("Phase 1 - Eval Benchmark & Core Pipeline (Months 1-3)", ["Collect labeled domain examples", "Ship baseline NLP/ML model with explainability"]),
            ("Phase 2 - Human-in-the-Loop Pilot (Months 4-6)", ["Deploy to 5–10 design partners", "Retrain/tune on correction feedback"]),
            ("Phase 3 - Automated Deployment & Pricing (Months 7-9)", ["Launch usage-based billing", "Optimize inference latency and cost"]),
            ("Phase 4 - Enterprise Scale & Compliance (Months 10-12)", ["Add private/VPC deployment option", "Expand multi-workflow integrations"])
        ],
        "pivot_ideas": "Package the underlying NLP/ML evaluation pipeline as a developer API or focus on a high-compliance industry where local, private models win over cloud APIs."
    },
    {
        "key": "ecommerce",
        "label": "E-Commerce, Retail & D2C",
        "description": (
            "Online store, direct-to-consumer brand, fashion, beauty, electronics, retail "
            "marketplace, subscription box, personalized shopping, social commerce, inventory "
            "optimization, and omnichannel retail."
        ),
        "tam": "$5.8 Trillion globally",
        "sam": "$420 Billion niche D2C/retail segment",
        "som": "$45 Million initial regional capture",
        "growth_rate": "9.6% CAGR",
        "segmentation": ["Digital-first Gen-Z & Millennial shoppers", "Niche enthusiast communities", "Value-conscious households"],
        "competitors": [
            {
                "name": "Amazon / Flipkart / Shopify Brands",
                "strength": "Massive logistics reach, selection, and consumer trust",
                "weakness": "Commoditized discovery and weak niche community loyalty",
                "differentiation": "Curated vertical assortment, superior brand storytelling, and personalized recommendations."
            }
        ],
        "swot": {
            "strengths": ["Direct customer relationship and first-party data", "Fast product-market testing cycle", "Control over brand and pricing", "Strong social/visual shareability"],
            "weaknesses": ["Inventory and working capital tie-up", "Return/refund logistics costs", "High paid-social CAC volatility", "Lower margins than pure software"],
            "opportunities": ["Subscription/replenishment bundles", "UGC & creator-led commerce", "Omnichannel pop-ups and retail partners", "AI sizing/recommendation personalization"],
            "threats": ["Rising ad CPMs on Meta/Google", "Supply chain disruptions", "Price wars and counterfeit copycats", "Shipping cost inflation"]
        },
        "revenue_model": "Product gross margin (45%–65% markup), repeat subscription bundles (10%–15% discount), and marketplace commission (8%–18%) if multi-vendor.",
        "unit_economics": {"cac": "$18–$65", "ltv": "$90–$280", "payback": "2–4 orders", "gross_margin": "45%–65%"},
        "mvp_steps": [
            "Validate demand via pre-orders or small-batch inventory before bulk manufacturing.",
            "Launch a fast mobile-first storefront with clear product storytelling and reviews.",
            "Set up abandoned-cart recovery, WhatsApp/email retention, and simple returns.",
            "Track repeat purchase rate and contribution margin after shipping & ads."
        ],
        "budget_split": {"Inventory & Fulfillment": 35, "Performance Marketing & UGC": 35, "Storefront & Tech": 15, "Operations & Support": 15},
        "tech_stack": {
            "frontend": ["Next.js / Shopify Liquid / Bootstrap", "Mobile-first image CDN"],
            "backend": ["Python (Django) / Node.js", "Order & webhook management"],
            "database": ["PostgreSQL", "Search index (Meilisearch/Algolia)"],
            "deployment": ["Cloudflare CDN", "Managed cloud hosting"]
        },
        "regulatory_risks": "Consumer protection & return laws, GST/sales tax nexus compliance, product labeling/safety certifications, and payment security (PCI-DSS).",
        "gtm_channels": ["Short-form video & creator seeding", "SEO for product comparison/buying guides", "Email/SMS/WhatsApp retention flows", "Niche community collaborations"],
        "kpis": ["Average Order Value (AOV)", "Customer Acquisition Cost (CAC)", "Repeat Purchase Rate (90-day)", "Return Rate (%)", "Contribution Margin %"],
        "investors_accelerators": "Forerunner Ventures, Fireside Ventures, DSG Consumer Partners, Maveron, and retail brand accelerators.",
        "name_tokens": ["Cart", "Loom", "Craft", "Mode", "Store", "Nest", "Bazaar"],
        "tagline_templates": [
            "Curated {keyword}, delivered simply",
            "Everyday {keyword}, elevated",
            "Shop smarter {keyword}",
            "Designed for better {keyword}",
            "Your destination for {keyword}"
        ],
        "roadmap": [
            ("Phase 1 - Validation & Pre-Orders (Months 1-3)", ["Source small pilot batch", "Validate hero SKU conversion with landing page"]),
            ("Phase 2 - Launch & Retention Loop (Months 4-6)", ["Fulfill first 500 orders", "Automate post-purchase review and reorder flows"]),
            ("Phase 3 - Channel Diversification (Months 7-9)", ["Scale creator affiliates and SEO guides", "Introduce product bundles to lift AOV"]),
            ("Phase 4 - Margin & Scale Optimization (Months 10-12)", ["Negotiate supplier volume discounts", "Explore wholesale or subscription tier"])
        ],
        "pivot_ideas": "Transition from carrying inventory directly to a curated dropship/marketplace model or build B2B SaaS tooling around the toughest fulfillment problem you solve."
    },
    {
        "key": "cleantech",
        "label": "CleanTech & Sustainability",
        "description": (
            "Renewable energy, solar, electric vehicles, carbon tracking, recycling, waste "
            "management, circular economy, ESG reporting, water conservation, green buildings, "
            "and climate sustainability solutions."
        ),
        "tam": "$310 Billion globally",
        "sam": "$44 Billion target segment",
        "som": "$85 Million regional capture",
        "growth_rate": "19.1% CAGR",
        "segmentation": ["Commercial facilities & SMEs", "Municipalities & campuses", "Eco-conscious consumers"],
        "competitors": [
            {
                "name": "Traditional Utilities & Waste Vendors",
                "strength": "Existing infrastructure and long-term municipal contracts",
                "weakness": "Slow modernization and poor digital transparency",
                "differentiation": "Real-time telemetry, verifiable impact reporting, and measurable cost savings."
            }
        ],
        "swot": {
            "strengths": ["Strong regulatory and ESG tailwinds", "Grant and green-financing availability", "Clear brand differentiation and mission", "Growing corporate net-zero budgets"],
            "weaknesses": ["Long enterprise/municipal sales cycles", "Potential hardware or logistics capex", "Policy dependency", "Complex impact verification"],
            "opportunities": ["Automated ESG/Scope-3 compliance reporting", "Carbon credit marketplace integration", "Corporate sustainability partnerships", "Energy efficiency SaaS overlays"],
            "threats": ["Subsidy or regulatory rollbacks", "Raw material/hardware price swings", "Greenwashing skepticism", "Slow adoption without clear ROI"]
        },
        "revenue_model": "B2B monitoring/ESG SaaS subscription, revenue-share on energy/waste savings, or hardware + maintenance contracts.",
        "unit_economics": {"cac": "$400–$1,200", "ltv": "$4,500–$15,000", "payback": "9–14 months", "gross_margin": "55%–75%"},
        "mvp_steps": [
            "Quantify direct cost savings alongside environmental impact (buyers buy ROI first).",
            "Start with a software audit/tracking layer before committing to heavy hardware.",
            "Run one lighthouse pilot at a campus, factory, or commercial building.",
            "Document verified baseline vs. post-pilot metrics for case studies."
        ],
        "budget_split": {"Product & Field Pilots": 40, "Enterprise Sales & Partnerships": 25, "Verification & Compliance": 20, "Operations": 15},
        "tech_stack": {
            "frontend": ["React / Dashboard charts", "Mobile field-inspector app"],
            "backend": ["Python (Django / FastAPI)", "MQTT/IoT ingestion pipeline"],
            "database": ["PostgreSQL + TimescaleDB", "Document store for audits"],
            "deployment": ["Cloud containers", "Automated telemetry alerts"]
        },
        "regulatory_risks": "Environmental compliance permits, carbon accounting standards (GHG Protocol, ISO 14064), ESG auditability, and regional energy regulations.",
        "gtm_channels": ["Lighthouse pilot case studies", "Industry associations & sustainability summits", "Government/grant co-funding programs", "Corporate ESG leader outbound"],
        "kpis": ["Verified Cost Savings per Customer", "CO2e Reduced / Tracked", "Pilot-to-Contract Conversion", "Contract Renewal Rate", "Payback Period for Buyer"],
        "investors_accelerators": "Lowercarbon Capital, Breakthrough Energy, Climate Tech VC, Elemental Excelerator, and government green-tech grants.",
        "name_tokens": ["Green", "Eco", "Terra", "Solar", "Cycle", "Watt", "Pure"],
        "tagline_templates": [
            "Profitable, measurable {keyword}",
            "Accelerating sustainable {keyword}",
            "Smarter {keyword} for a net-zero future",
            "Verified impact across {keyword}",
            "Cut waste and costs with {keyword}"
        ],
        "roadmap": [
            ("Phase 1 - Baseline Audit & MVP (Months 1-3)", ["Define impact calculation methodology", "Launch lightweight tracking dashboard"]),
            ("Phase 2 - Lighthouse Pilot (Months 4-6)", ["Deploy at 1–3 partner sites", "Quantify cost + emissions savings"]),
            ("Phase 3 - Commercial Rollout (Months 7-9)", ["Convert pilots into paid annual contracts", "Apply for regional green grants"]),
            ("Phase 4 - Ecosystem & Credits (Months 10-12)", ["Integrate automated ESG reporting exports", "Explore regional utility/corporate alliances"])
        ],
        "pivot_ideas": "If hardware margins are tough, pivot to a software-only emissions/compliance analytics layer selling to enterprises facing mandatory ESG reporting."
    },
    {
        "key": "logistics",
        "label": "Logistics, Supply Chain & Mobility",
        "description": (
            "Delivery, fleet management, last-mile routing, ride-sharing, warehousing, "
            "freight forwarding, cold chain, supply chain visibility, package tracking, "
            "and urban mobility platforms."
        ),
        "tam": "$410 Billion globally",
        "sam": "$58 Billion tech-enabled segment",
        "som": "$110 Million regional capture",
        "growth_rate": "11.4% CAGR",
        "segmentation": ["E-commerce shippers", "Fleet operators & 3PLs", "Urban commuters & local businesses"],
        "competitors": [
            {
                "name": "Uber / FedEx / Delhivery / Flexport",
                "strength": "Dense operational networks and strong pricing leverage",
                "weakness": "Inflexible for specialized routes and weak SMB visibility",
                "differentiation": "Hyper-local routing optimization, transparent pricing, and real-time exception alerts."
            }
        ],
        "swot": {
            "strengths": ["Massive everyday transaction volume", "High stickiness once embedded in dispatch", "Network-effect route density advantages", "Clear SLA-based value"],
            "weaknesses": ["Tight operational margins", "High sensitivity to fuel/labor costs", "Complex real-world exception handling", "Regional density required to profit"],
            "opportunities": ["EV fleet electrification", "Predictive route/demand optimization", "Automated proof-of-delivery & invoicing", "Cross-border SMB freight aggregation"],
            "threats": ["Incumbent price wars", "Gig-worker classification regulations", "Traffic/weather disruptions", "Low switching loyalty if SLAs slip"]
        },
        "revenue_model": "Per-shipment fee / delivery commission (10%–18%), or fleet SaaS subscription ($20–$60 per vehicle/month).",
        "unit_economics": {"cac": "$120–$380", "ltv": "$900–$2,800", "payback": "5–9 months", "gross_margin": "35%–68%"},
        "mvp_steps": [
            "Dominate a single tight geographic corridor before expanding cities.",
            "Build dispatch board, driver/partner mobile view, and live status notifications.",
            "Partner with existing 3PL fleets rather than owning vehicles initially.",
            "Measure on-time delivery rate and unit contribution per trip."
        ],
        "budget_split": {"Platform & Dispatch Tech": 35, "Local Supply & Ops": 30, "Merchant/Customer GTM": 25, "Compliance & Insurance": 10},
        "tech_stack": {
            "frontend": ["React / Flutter driver app", "Live map dashboard"],
            "backend": ["Python (Django / FastAPI)", "Geospatial routing (OSRM/PostGIS)"],
            "database": ["PostgreSQL + PostGIS", "Redis geo-cache"],
            "deployment": ["Cloud containers", "Real-time WebSockets"]
        },
        "regulatory_risks": "Commercial transport licensing, goods-in-transit insurance, driver safety/labor regulations, and municipal zoning/EV permits.",
        "gtm_channels": ["Direct outreach to regional D2C/wholesale shippers", "Partnering with local POS/ERP providers", "Performance guarantees on pilot lanes", "Local operator referrals"],
        "kpis": ["On-Time Delivery Rate (OTIF %)", "Cost per Drop / Mile", "Asset / Fleet Utilization", "Exception Rate (%)", "Unit Contribution Margin"],
        "investors_accelerators": "Flexport ecosystem, Schematic Ventures, FreightTech VCs, Y Combinator, and supply-chain corporate accelerators.",
        "name_tokens": ["Route", "Swift", "Fleet", "Cargo", "Move", "Ship", "Track"],
        "tagline_templates": [
            "Faster, smarter {keyword}",
            "Real-time visibility for {keyword}",
            "Reliable {keyword} at lower cost",
            "Optimize every mile of {keyword}",
            "Built for modern {keyword}"
        ],
        "roadmap": [
            ("Phase 1 - Single-Corridor Dispatch MVP (Months 1-3)", ["Map one target zone with 2 partner fleets", "Launch tracking and proof-of-delivery"]),
            ("Phase 2 - Density & Reliability (Months 4-6)", ["Hit > 95% on-time delivery SLA", "Onboard 15–30 recurring shippers"]),
            ("Phase 3 - Route Optimization (Months 7-9)", ["Automate batching and exception alerts", "Launch transparent shipper billing portal"]),
            ("Phase 4 - Adjacent City Expansion (Months 10-12)", ["Replicate corridor playbook in 2 new zones", "Add API integrations with storefronts"])
        ],
        "pivot_ideas": "Drop physical fulfillment operations and license your routing, tracking, or exception-alert software directly to existing 3PL fleets."
    },
    {
        "key": "foodtech",
        "label": "FoodTech & AgriTech",
        "description": (
            "Food delivery, meal prep, cloud kitchens, restaurant software, farm-to-table, "
            "precision agriculture, crop monitoring, food waste reduction, grocery delivery, "
            "and sustainable nutrition."
        ),
        "tam": "$320 Billion globally",
        "sam": "$39 Billion target segment",
        "som": "$60 Million regional capture",
        "growth_rate": "10.9% CAGR",
        "segmentation": ["Urban busy households", "Restaurants & food vendors", "Smallholder & commercial farms"],
        "competitors": [
            {
                "name": "DoorDash / Zomato / Swiggy",
                "strength": "Massive demand aggregation and dense courier fleets",
                "weakness": "High 25%–35% commissions squeezing vendor margins",
                "differentiation": "Lower-commission vertical model with better quality, nutrition, or farm traceability."
            }
        ],
        "swot": {
            "strengths": ["High repeat purchase frequency", "Universal daily consumer need", "Strong community word-of-mouth", "Data-driven menu/demand forecasting"],
            "weaknesses": ["Perishability and spoilage risk", "Cold-chain and food safety overhead", "Thin margins without scale", "High local operational complexity"],
            "opportunities": ["Subscription meal/produce boxes", "Surplus food rescue marketplaces", "Direct farm-to-restaurant sourcing", "Restaurant inventory/waste analytics"],
            "threats": ["Commodity price inflation", "Aggregator commission wars", "Food safety incidents", "Weather/harvest variability"]
        },
        "revenue_model": "Subscription meal/grocery plans, direct product margin (30%–50%), B2B sourcing commission (8%–15%), or vendor SaaS fees.",
        "unit_economics": {"cac": "$15–$55", "ltv": "$160–$520", "payback": "3–5 orders", "gross_margin": "35%–55%"},
        "mvp_steps": [
            "Start with a tightly scoped neighborhood or 5–10 partner farms/kitchens.",
            "Validate recurring ordering behavior using WhatsApp/web pre-orders before custom logistics.",
            "Standardize packaging, freshness checks, and delivery windows.",
            "Track spoilage rate and Week-4 reorder rate rigorously."
        ],
        "budget_split": {"Supply & Operations": 35, "Local Marketing": 30, "Product & Tech": 20, "Safety & Compliance": 15},
        "tech_stack": {
            "frontend": ["Mobile-first web / Flutter", "Vendor order tablet view"],
            "backend": ["Python (Django)", "Inventory & batch scheduling"],
            "database": ["PostgreSQL", "Location-based queries"],
            "deployment": ["Cloud hosting", "SMS/WhatsApp notification webhooks"]
        },
        "regulatory_risks": "Food safety licensing (FSSAI in India, FDA/local health dept in US, FSA in UK), labeling/allergen disclosure, and cold-chain hygiene audits.",
        "gtm_channels": ["Hyper-local sampling & apartment/office partnerships", "Instagram/Reels visual storytelling", "Referral meal credits", "Partnering with gyms/nutritionists"],
        "kpis": ["Weekly Reorder Rate", "Spoilage / Waste %", "Average Basket Size", "Delivery Window Accuracy", "Gross Margin after Fulfillment"],
        "investors_accelerators": "S2G Ventures, Omnivore, AgFunder, Collaborative Fund, and food innovation incubators.",
        "name_tokens": ["Fresh", "Harvest", "Kitchen", "Bite", "Agri", "Farm", "Plate"],
        "tagline_templates": [
            "Fresher {keyword}, smarter sourcing",
            "Better {keyword} for everyday life",
            "From source to plate: {keyword}",
            "Zero-waste {keyword} made easy",
            "Consistent, quality {keyword}"
        ],
        "roadmap": [
            ("Phase 1 - Hyper-Local Pilot (Months 1-3)", ["Partner with 5–10 kitchens/farms", "Fulfill 200 pilot orders with manual feedback"]),
            ("Phase 2 - Ordering Platform MVP (Months 4-6)", ["Launch subscription/reorder web flow", "Tighten packaging and spoilage controls"]),
            ("Phase 3 - Retention & Community (Months 7-9)", ["Launch referral credits and corporate plans", "Add demand forecasting to cut waste"]),
            ("Phase 4 - Regional Expansion (Months 10-12)", ["Expand to 3 neighboring micro-markets", "Negotiate bulk sourcing contracts"])
        ],
        "pivot_ideas": "Shift from B2C delivery to B2B software (inventory, procurement, or waste analytics) sold to restaurants, caterers, and agri-cooperatives."
    },
    {
        "key": "marketplace",
        "label": "Marketplace & On-Demand Services",
        "description": (
            "Two-sided marketplace connecting buyers and sellers, freelancers, home services, "
            "tutoring, rentals, event booking, local contractors, peer-to-peer sharing, "
            "and hyperlocal service discovery."
        ),
        "tam": "$260 Billion globally",
        "sam": "$36 Billion vertical service market",
        "som": "$55 Million local capture",
        "growth_rate": "11.9% CAGR",
        "segmentation": ["Urban service seekers", "Independent service providers", "Small local businesses"],
        "competitors": [
            {
                "name": "Thumbtack / Urban Company / Fiverr",
                "strength": "Established supply pools and consumer brand trust",
                "weakness": "Lead fees frustrate providers and inconsistent quality occurs",
                "differentiation": "Curated verified vetting, transparent flat pricing, and faster matching."
            }
        ],
        "swot": {
            "strengths": ["Asset-light scalable business model", "Defensible two-sided network effects at scale", "High organic repeat discovery", "Built-in supply/demand pricing data"],
            "weaknesses": ["Classic chicken-and-egg cold start problem", "Platform disintermediation (off-platform deals)", "Quality control across third-party providers", "Support overhead for disputes"],
            "opportunities": ["Managed escrow & protection guarantees", "SaaS tools for suppliers (booking/CRM)", "AI instant quote & matching", "Hyper-local expansion playbooks"],
            "threats": ["Incumbent brand dominance", "High paid search costs for demand", "Provider churn to competitors", "Local regulatory/gig-work rules"]
        },
        "revenue_model": "Transaction take rate (8%–18% commission), supplier subscription/listing tiers, and optional featured placement or protection fees.",
        "unit_economics": {"cac": "$20–$75", "ltv": "$180–$650", "payback": "4–8 months", "gross_margin": "65%–80%"},
        "mvp_steps": [
            "Solve supply first in one single city/niche before broad demand marketing.",
            "Manually match the first 25–50 transactions ('concierge MVP') to learn friction.",
            "Build verified profiles, transparent pricing, booking, and escrow/reviews.",
            "Add retention incentives to discourage off-platform disintermediation."
        ],
        "budget_split": {"Demand Acquisition": 35, "Supply Onboarding & Vetting": 25, "Product & Trust Systems": 25, "Support & Ops": 15},
        "tech_stack": {
            "frontend": ["React / Bootstrap 5", "Responsive mobile-first UI"],
            "backend": ["Python (Django)", "Matching & notification engine"],
            "database": ["PostgreSQL", "Search & geospatial filters"],
            "deployment": ["Cloud containers", "Payment split/escrow API"]
        },
        "regulatory_risks": "Independent contractor classification laws, escrow/payment facilitator rules, background verification standards, and local service licensing.",
        "gtm_channels": ["Supply-first community outreach", "Local SEO landing pages (service + city)", "Referral bonuses for both sides", "Neighborhood/office partnerships"],
        "kpis": ["Gross Merchandise Value (GMV)", "Take Rate (%)", "Match / Fill Rate", "Repeat Booking Rate", "Disintermediation / Leakage Rate"],
        "investors_accelerators": "NFX, Version One, Bessemer, Y Combinator, and marketplace-focused angel networks.",
        "name_tokens": ["Hub", "Match", "Link", "Local", "Connect", "Market", "Spot"],
        "tagline_templates": [
            "Trusted {keyword}, matched in minutes",
            "The easiest way to book {keyword}",
            "Verified {keyword} in your neighborhood",
            "Connecting demand and talent in {keyword}",
            "Simple, transparent {keyword}"
        ],
        "roadmap": [
            ("Phase 1 - Supply Seeding & Concierge MVP (Months 1-3)", ["Onboard 20–30 vetted providers in one city", "Complete 50 bookings manually/semi-automatically"]),
            ("Phase 2 - Automated Booking & Trust (Months 4-6)", ["Launch reviews, escrow, and instant quotes", "Track match rate and repeat bookings"]),
            ("Phase 3 - Retention & Anti-Leakage (Months 7-9)", ["Add scheduling/CRM tools for providers", "Launch local SEO pages"]),
            ("Phase 4 - City Replication (Months 10-12)", ["Expand to 2–3 similar cities", "Introduce provider subscription perks"])
        ],
        "pivot_ideas": "If two-sided liquidity is too expensive, pivot to selling the booking, invoicing, and CRM software directly to the service providers as B2B SaaS."
    },
    {
        "key": "social_community",
        "label": "Social, Creator & Community",
        "description": (
            "Social network, creator economy, community platform, messaging, events, dating, "
            "gaming, media, podcasts, newsletters, fan memberships, and collaborative "
            "interest groups."
        ),
        "tam": "$195 Billion globally",
        "sam": "$28 Billion niche community segment",
        "som": "$35 Million initial capture",
        "growth_rate": "14.5% CAGR",
        "segmentation": ["Creators & community hosts", "Gen-Z & Millennial enthusiasts", "Brands seeking engaged niches"],
        "competitors": [
            {
                "name": "Discord / Reddit / Substack / Circle",
                "strength": "Massive active networks and low cost to join",
                "weakness": "Noisy feeds, weak monetization, or poor discovery for niche hosts",
                "differentiation": "Purpose-built discovery, structured engagement rituals, and native creator monetization."
            }
        ],
        "swot": {
            "strengths": ["Viral organic sharing loops", "Zero inventory / low COGS", "Deep emotional user attachment", "Strong user-generated content moat"],
            "weaknesses": ["Hard to ignite initial community energy", "Content moderation and safety burden", "Tricky monetization without hurting UX", "High attention-competition fatigue"],
            "opportunities": ["Paid memberships & gated micro-communities", "Brand sponsorship marketplaces", "AI moderation and digest summaries", "Hybrid IRL events & ticketing"],
            "threats": ["Algorithm changes on distribution platforms", "Short-lived novelty churn", "Privacy/online safety regulations", "Incumbents cloning core formats"]
        },
        "revenue_model": "Creator revenue share (5%–15% on memberships/tickets), pro host subscriptions ($19–$79/mo), or native sponsored placements.",
        "unit_economics": {"cac": "$5–$25", "ltv": "$65–$240", "payback": "3–7 months", "gross_margin": "75%–88%"},
        "mvp_steps": [
            "Seed a single passionate micro-community (100–200 active members) first.",
            "Design one repeatable weekly core loop/ritual that brings users back.",
            "Ship basic moderation, reporting, and clean mobile-first sharing.",
            "Measure DAU/MAU ratio and Day-30 retention before scaling acquisition."
        ],
        "budget_split": {"Product & Community Design": 35, "Creator Partnerships": 30, "Trust, Safety & Moderation": 20, "Infra & Hosting": 15},
        "tech_stack": {
            "frontend": ["Next.js / React Native", "Fast media preview cards"],
            "backend": ["Python (Django / FastAPI)", "Real-time notifications"],
            "database": ["PostgreSQL", "Redis feeds & caching"],
            "deployment": ["Cloudflare R2/CDN", "Automated moderation pipelines"]
        },
        "regulatory_risks": "Online safety and moderation laws (DSA, IT Rules), age verification for minors, DMCA/copyright takedowns, and user privacy controls.",
        "gtm_channels": ["Partnering with 10–20 seed creators", "Built-in invite/shareable artifacts", "Organic short-form clips & events", "Niche forum/subreddit seeding"],
        "kpis": ["DAU / MAU Stickiness Ratio", "Day-30 Cohort Retention", "Posts/Interactions per Active User", "Creator Earnings", "K-Factor (Viral Coefficient)"],
        "investors_accelerators": "a16z Consumer, Benchmark, Patron, South Park Commons, and Y Combinator.",
        "name_tokens": ["Circle", "Tribe", "Vibe", "Club", "Pulse", "Cast", "Room"],
        "tagline_templates": [
            "Where {keyword} people belong",
            "Build and monetize your {keyword} tribe",
            "Meaningful {keyword} without the noise",
            "Turn passion for {keyword} into community",
            "The home for {keyword}"
        ],
        "roadmap": [
            ("Phase 1 - Seed Micro-Community (Months 1-3)", ["Recruit 10 founding hosts and 150 active members", "Validate core weekly engagement loop"]),
            ("Phase 2 - Sharing & Moderation (Months 4-6)", ["Launch invite mechanics and safety tools", "Optimize Day-7 & Day-30 retention"]),
            ("Phase 3 - Monetization Tools (Months 7-9)", ["Add paid memberships/events", "Publish creator earnings stories"]),
            ("Phase 4 - Discovery & Scale (Months 10-12)", ["Launch topic discovery feed", "Expand to adjacent interest verticals"])
        ],
        "pivot_ideas": "Convert the community app into a B2B SaaS toolkit (events, memberships, or analytics) sold to brands, associations, and creators running their own communities."
    },
    {
        "key": "proptech",
        "label": "PropTech & Real Estate",
        "description": (
            "Real estate, property rental, housing discovery, co-living, tenant management, "
            "smart home, construction tech, mortgage facilitation, facility management, "
            "and commercial leasing platforms."
        ),
        "tam": "$280 Billion globally",
        "sam": "$38 Billion target segment",
        "som": "$70 Million regional capture",
        "growth_rate": "13.1% CAGR",
        "segmentation": ["Renters & first-time homebuyers", "Landlords & property managers", "Real estate brokers & developers"],
        "competitors": [
            {
                "name": "Zillow / MagicBricks / NoBroker / Airbnb",
                "strength": "Massive listing inventory and strong search authority",
                "weakness": "Outdated/duplicate listings and fragmented offline paperwork",
                "differentiation": "Verified zero-fraud listings, automated digital leases, and seamless tenant workflows."
            }
        ],
        "swot": {
            "strengths": ["High transaction values justify healthy fees", "Recurring rent/management touchpoints", "Rich localized data moat", "Strong pain around trust and verification"],
            "weaknesses": ["Slow offline transaction closures", "Hyper-local inventory fragmentation", "Cyclical interest-rate sensitivity", "High verification cost per listing"],
            "opportunities": ["Digital rent/deposit escrow & credit building", "AI property valuation & virtual tours", "Tenant screening & maintenance SaaS", "Co-living/flexible commercial space"],
            "threats": ["Real estate market downturns", "Broker resistance/channel conflict", "Regulatory caps on rental fees/deposits", "Data scraping by competitors"]
        },
        "revenue_model": "Listing/brokerage fee (0.5–1 month rent equivalent), property management SaaS ($3–$10 per unit/mo), or ancillary service commissions.",
        "unit_economics": {"cac": "$80–$280", "ltv": "$650–$2,200", "payback": "6–12 months", "gross_margin": "62%–78%"},
        "mvp_steps": [
            "Focus on a single neighborhood or property segment with high turnover.",
            "Enforce listing verification and transparent pricing to win immediate trust.",
            "Build inquiry scheduling, digital documentation, and status tracking.",
            "Partner with 5–10 local property managers or builders for initial supply."
        ],
        "budget_split": {"Inventory & Partnerships": 30, "Product & Verification": 30, "Local Demand Marketing": 25, "Legal & Ops": 15},
        "tech_stack": {
            "frontend": ["Next.js / React", "Interactive map & virtual media"],
            "backend": ["Python (Django)", "Document/lease generation engine"],
            "database": ["PostgreSQL + PostGIS", "Media CDN"],
            "deployment": ["Cloud containers", "E-sign & payment webhook integrations"]
        },
        "regulatory_risks": "Local tenancy/RERA real-estate brokerage licensing, escrow deposit handling, fair-housing compliance, and digital signature enforceability.",
        "gtm_channels": ["Hyper-local SEO (neighborhood + BHK/office)", "Partnering with corporate relocation/HR teams", "Verified broker/landlord referral loops", "Social walkthrough videos"],
        "kpis": ["Verified Listing Count", "Days-to-Lease / Close", "Inquiry-to-Visit Conversion", "Gross Transaction Value", "Renewal / Retention Rate"],
        "investors_accelerators": "Fifth Wall, MetaProp, Camber Creek, RET Ventures, and regional proptech seed funds.",
        "name_tokens": ["Nest", "Home", "Space", "Key", "Prop", "Stay", "Dwell"],
        "tagline_templates": [
            "Verified, stress-free {keyword}",
            "Modernizing how you manage {keyword}",
            "Find and manage {keyword} with trust",
            "Transparent {keyword}, zero guesswork",
            "Built for smarter {keyword}"
        ],
        "roadmap": [
            ("Phase 1 - Single-District Supply (Months 1-3)", ["Verify 100+ listings in one target district", "Ship search, inquiry, and tour booking"]),
            ("Phase 2 - Digital Closing MVP (Months 4-6)", ["Add tenant screening and e-lease workflow", "Close first 25 transactions"]),
            ("Phase 3 - Property Manager SaaS (Months 7-9)", ["Launch rent tracking and maintenance tickets", "Automate renewal alerts"]),
            ("Phase 4 - Adjacent City Rollout (Months 10-12)", ["Expand to 2 more neighborhoods/cities", "Add ancillary moving/insurance partners"])
        ],
        "pivot_ideas": "Avoid competing on public listing portals; pivot into back-office software (tenant management, rent automation, or maintenance dispatch) for landlords and property managers."
    }
]


# Labeled training data for scikit-learn industry classifier (10 diverse examples per class = 120 samples)
CATEGORY_TRAINING_DATA = [
    ("cloud saas workflow automation project management team dashboard", "saas"),
    ("b2b software crm subscription analytics integration api enterprise", "saas"),
    ("developer tool ci cd monitoring bug tracking collaboration platform", "saas"),
    ("hr payroll attendance onboarding software for small businesses", "saas"),
    ("accounting invoicing expense management dashboard for startups", "saas"),
    ("no code website builder form automation business software", "saas"),
    ("internal wiki documentation knowledge management portal for engineering teams", "saas"),
    ("customer success helpdesk ticketing platform for growing b2b companies", "saas"),
    ("procurement approval workflow vendor contract renewal tracking software", "saas"),
    ("employee performance review okr goal setting management suite", "saas"),

    ("digital wallet payments instant transfer remittance low fee", "fintech"),
    ("personal finance budgeting savings investment app for gen z", "fintech"),
    ("micro lending credit scoring invoice financing for small merchants", "fintech"),
    ("crypto portfolio tax reporting trading platform blockchain", "fintech"),
    ("insurance comparison claims automation digital insurtech", "fintech"),
    ("expense tracking corporate card fintech banking for freelancers", "fintech"),
    ("wealth management robo advisor retirement portfolio planning app", "fintech"),
    ("estimated tax saving account withholding calculator for self employed workers", "fintech"),
    ("buy now pay later checkout installment financing for retail shoppers", "fintech"),
    ("cross border treasury fx hedging payments for exporters", "fintech"),

    ("telemedicine online doctor consultation video clinic appointment", "healthtech"),
    ("mental health therapy meditation stress tracker wellness app", "healthtech"),
    ("hospital management electronic health record patient portal", "healthtech"),
    ("fitness coaching nutrition meal tracking wearable health analytics", "healthtech"),
    ("diagnostic lab booking medicine delivery chronic care monitoring", "healthtech"),
    ("physiotherapy rehabilitation recovery tracking for patients", "healthtech"),
    ("remote specialist triage medical imaging second opinion clinic platform", "healthtech"),
    ("sleep apnea monitoring blood pressure tracking elder care sensor app", "healthtech"),
    ("dental clinic scheduling treatment plan billing software for dentists", "healthtech"),
    ("fertility tracking prenatal guidance telehealth for expecting mothers", "healthtech"),

    ("online course platform interactive learning exam preparation students", "edtech"),
    ("coding bootcamp career mentorship skill development certification", "edtech"),
    ("language learning gamified vocabulary speaking tutor app", "edtech"),
    ("school lms homework grading attendance parent communication", "edtech"),
    ("corporate training upskilling microlearning employees", "edtech"),
    ("ai study assistant flashcards notes summarization university", "edtech"),
    ("standardized test prep mock exams adaptive practice questions", "edtech"),
    ("vocational trade skills simulator virtual lab training platform", "edtech"),
    ("music instrument tutoring live video lessons for beginners", "edtech"),
    ("k12 math reading comprehension interactive worksheets for kids", "edtech"),

    ("artificial intelligence nlp chatbot automated customer support agent", "ai_automation"),
    ("machine learning predictive analytics demand forecasting model", "ai_automation"),
    ("document ocr extraction contract review summarization automation", "ai_automation"),
    ("computer vision quality inspection defect detection factory", "ai_automation"),
    ("voice ai assistant meeting transcription action items", "ai_automation"),
    ("recommendation engine semantic search knowledge base ai copilot", "ai_automation"),
    ("automated legal document parsing clause risk flagging software", "ai_automation"),
    ("industrial camera visual anomaly detection manufacturing line", "ai_automation"),
    ("autonomous workflow agent email triage data entry automation", "ai_automation"),
    ("deep learning speech synthesis dubbing translation engine", "ai_automation"),

    ("direct to consumer online store fashion apparel accessories brand", "ecommerce"),
    ("personalized skincare beauty subscription box ecommerce", "ecommerce"),
    ("handcrafted artisan products retail shop shopping cart", "ecommerce"),
    ("social commerce live shopping influencer product storefront", "ecommerce"),
    ("electronics refurbished gadgets online retail warranty", "ecommerce"),
    ("pet supplies eco friendly toys treats ecommerce store", "ecommerce"),
    ("organic cotton clothing online apparel brand direct shipping", "ecommerce"),
    ("specialty coffee beans subscription ecommerce storefront", "ecommerce"),
    ("home decor furniture direct to consumer online retail brand", "ecommerce"),
    ("sports nutrition supplements protein powders online shop", "ecommerce"),

    ("solar rooftop renewable energy monitoring battery storage", "cleantech"),
    ("carbon footprint tracker esg reporting sustainability compliance", "cleantech"),
    ("plastic recycling circular economy waste management platform", "cleantech"),
    ("electric vehicle charging station finder fleet electrification", "cleantech"),
    ("water conservation smart irrigation leak detection sustainability", "cleantech"),
    ("green building energy efficiency audit sensors", "cleantech"),
    ("ev charging load balancing grid tariff battery optimization", "cleantech"),
    ("industrial emissions monitoring net zero offset verification", "cleantech"),
    ("municipal composting organic waste diversion pickup service", "cleantech"),
    ("wind turbine predictive maintenance clean energy analytics", "cleantech"),

    ("last mile delivery route optimization courier fleet tracking", "logistics"),
    ("freight forwarding shipping container supply chain visibility", "logistics"),
    ("warehouse inventory fulfillment automation 3pl logistics", "logistics"),
    ("cold chain temperature monitoring pharmaceutical transport", "logistics"),
    ("ride sharing carpool urban commute mobility platform", "logistics"),
    ("package tracking returns management ecommerce shipping", "logistics"),
    ("truckload broker dispatch automation electronic proof of delivery", "logistics"),
    ("autonomous drone parcel delivery rural cargo routing", "logistics"),
    ("port customs clearance trade logistics documentation platform", "logistics"),
    ("bicycle courier same day hyperlocal parcel delivery network", "logistics"),

    ("cloud kitchen healthy meal prep subscription lunch delivery", "foodtech"),
    ("farm to table organic grocery fresh produce marketplace", "foodtech"),
    ("precision agriculture crop disease detection drone soil sensors", "foodtech"),
    ("surplus food rescue discount bakery restaurant waste app", "foodtech"),
    ("restaurant pos table reservation kitchen display ordering", "foodtech"),
    ("dairy supply chain traceability cold milk delivery", "foodtech"),
    ("plant based alternative protein snack food brand production", "foodtech"),
    ("hydroponic indoor vertical farming automated nutrient control", "foodtech"),
    ("livestock health monitoring smart collar dairy farm software", "foodtech"),
    ("grocery meal kit recipes portioned ingredients weekly box", "foodtech"),

    ("two sided marketplace booking home services plumbers electricians", "marketplace"),
    ("freelance talent platform hiring local designers contractors", "marketplace"),
    ("peer to peer equipment camera tool rental marketplace", "marketplace"),
    ("event venue photographer catering booking marketplace", "marketplace"),
    ("tutoring babysitting neighborhood on demand service app", "marketplace"),
    ("hyperlocal repair laundry cleaning service aggregator", "marketplace"),
    ("marketplace connecting pet owners with vetted local dog walkers", "marketplace"),
    ("booking platform for independent mechanics car wash detailing", "marketplace"),
    ("vintage watch sneaker consignment authentication marketplace", "marketplace"),
    ("b2b wholesale marketplace connecting manufacturers and retailers", "marketplace"),

    ("creator membership fan community newsletter monetization", "social_community"),
    ("niche social network hobby groups events discussion forum", "social_community"),
    ("podcast discovery audio rooms live streaming creators", "social_community"),
    ("gaming guild tournament matchmaking social chat", "social_community"),
    ("dating app verified profiles interest based matching", "social_community"),
    ("alumni association club networking community portal", "social_community"),
    ("professional peer group mastermind forum mentorship club", "social_community"),
    ("book club reading community discussions author live chats", "social_community"),
    ("neighborhood parent group local meetup events social app", "social_community"),
    ("sports fan club watch party ticketing community platform", "social_community"),

    ("verified rental apartment finder zero brokerage real estate", "proptech"),
    ("co living flexible housing roommate matching young professionals", "proptech"),
    ("tenant landlord rent payment maintenance ticket management", "proptech"),
    ("commercial office coworking space booking leasing platform", "proptech"),
    ("construction site project tracking material procurement", "proptech"),
    ("smart home energy security property valuation ai", "proptech"),
    ("fractional real estate investing residential home ownership", "proptech"),
    ("mortgage comparison loan underwriting digital closing platform", "proptech"),
    ("hoa condo association fee billing board communication portal", "proptech"),
    ("short term vacation rental pricing automation guest messaging", "proptech"),
]


# Labeled training data for scikit-learn intent / business-model classifier (balanced 5 examples per class = 55 samples)
INTENT_TRAINING_DATA = [
    ("automate team workflows dashboard analytics subscription b2b software crm api", "B2B SaaS Platform"),
    ("enterprise compliance reporting tool monthly seat pricing integrations", "B2B SaaS Platform"),
    ("management portal for clinics schools restaurants or small businesses", "B2B SaaS Platform"),
    ("monitoring software for commercial buildings alerts analytics audit exports", "B2B SaaS Platform"),
    ("cloud workspace helping teams track renewals tickets approvals okrs", "B2B SaaS Platform"),

    ("connect buyers and sellers two sided booking commission peer to peer", "Two-Sided Marketplace"),
    ("on demand local service providers freelancers verified reviews matching", "Two-Sided Marketplace"),
    ("rental listing platform connecting hosts renters and contractors", "Two-Sided Marketplace"),
    ("marketplace booking home services plumbers electricians repair", "Two-Sided Marketplace"),
    ("peer to peer equipment sharing vetting escrow booking transactions", "Two-Sided Marketplace"),

    ("mobile app for consumers daily habits wellness budgeting fitness tracking", "Consumer Mobile App"),
    ("personal productivity lifestyle social discovery app freemium subscription", "Consumer Mobile App"),
    ("daily habit tracker journaling meditation reminders consumer app", "Consumer Mobile App"),
    ("consumer pocket assistant meal planner sleep alarm habit streaks", "Consumer Mobile App"),
    ("mobile travel itinerary planner expense splitter for vacation groups", "Consumer Mobile App"),

    ("instant payments lending wallet investing credit insurance fintech banking", "Financial Service / FinTech"),
    ("digital payments automated invoicing cross border bank transfers fx fees tax", "Financial Service / FinTech"),
    ("freelancer accounting reconciliation wire fees settlement expense card", "Financial Service / FinTech"),
    ("automated tax withholding savings vault retirement portfolio credit score", "Financial Service / FinTech"),
    ("merchant payout settlement salary advance buy now pay later checkout", "Financial Service / FinTech"),

    ("telemedicine online doctor consultation video clinic patient monitoring", "HealthTech / Digital Care"),
    ("chronic care medication reminders wearable glucose health tracking hospital", "HealthTech / Digital Care"),
    ("mental health therapy licensed physicians hipaa clinical diagnosis", "HealthTech / Digital Care"),
    ("remote specialist triage medical imaging dental clinic scheduling", "HealthTech / Digital Care"),
    ("elder care health sensors fertility guidance physiotherapy recovery", "HealthTech / Digital Care"),

    ("ai machine learning nlp computer vision chatbot copilot automation model", "AI / Automation Product"),
    ("document extraction summarization predictive analytics voice assistant agent", "AI / Automation Product"),
    ("intelligent anomaly detection neural network recommendation engine", "AI / Automation Product"),
    ("automated legal contract clause parsing defect inspection factory camera", "AI / Automation Product"),
    ("speech transcription translation autonomous email triage workflow agent", "AI / Automation Product"),

    ("online store direct to consumer brand apparel skincare products shipping", "E-Commerce / D2C Brand"),
    ("retail storefront shopping cart subscription box inventory fulfillment", "E-Commerce / D2C Brand"),
    ("handcrafted goods fashion beauty ecommerce marketplace delivery", "E-Commerce / D2C Brand"),
    ("organic clothing brand specialty coffee home decor direct online shop", "E-Commerce / D2C Brand"),
    ("sports nutrition supplements refurbished gadgets online storefront warranty", "E-Commerce / D2C Brand"),

    ("online courses tutoring bootcamp exam prep learning curriculum students", "Education / Learning Platform"),
    ("adaptive quizzes flashcards university certification upskilling platform", "Education / Learning Platform"),
    ("school lms corporate training language learning mentor coaching", "Education / Learning Platform"),
    ("standardized test prep mock exams virtual lab vocational training", "Education / Learning Platform"),
    ("speaking practice roleplay interactive lessons kids reading platform", "Education / Learning Platform"),

    ("solar renewable waste recycling carbon tracking climate sustainability", "Climate / Impact Venture"),
    ("esg reporting scope 2 emissions green building inverter energy efficiency", "Climate / Impact Venture"),
    ("circular economy plastic diversion ev charging water conservation", "Climate / Impact Venture"),
    ("battery storage grid tariff optimization industrial net zero offsets", "Climate / Impact Venture"),
    ("composting organic waste wind turbine clean energy monitoring", "Climate / Impact Venture"),

    ("community network creators events fan memberships social forum", "Community / Creator Platform"),
    ("newsletter podcast audience monetization niche hobby groups", "Community / Creator Platform"),
    ("creator cohort platform live sessions gated membership community", "Community / Creator Platform"),
    ("alumni association networking mentorship club reunions job referrals", "Community / Creator Platform"),
    ("book club parent group fan club watch parties social community", "Community / Creator Platform"),

    ("delivery fleet routing warehouse logistics supply chain tracking", "Logistics / Mobility Network"),
    ("last mile courier freight shipping 3pl cold chain optimization", "Logistics / Mobility Network"),
    ("urban commute ride sharing proof of delivery eta monitoring", "Logistics / Mobility Network"),
    ("truckload dispatch customs clearance port documentation logistics", "Logistics / Mobility Network"),
    ("bicycle courier same day parcel delivery drone rural cargo", "Logistics / Mobility Network"),
]


# Labeled training data for scikit-learn spam / low-quality submission detector (22 valid + 22 spam/low-quality)
QUALITY_TRAINING_DATA = [
    ("We are building a mobile platform that helps freelance designers track invoices, automate tax estimates, and get paid faster via instant bank transfers.", "valid"),
    ("A B2B SaaS dashboard for small clinics in India to automate patient appointment reminders via WhatsApp, manage digital prescriptions, and reduce no-shows by 35 percent.", "valid"),
    ("Hyperlocal marketplace connecting urban homeowners with background-verified electricians and plumbers featuring transparent upfront pricing and same-day scheduling.", "valid"),
    ("An AI document analyzer using NLP to extract clauses, risk flags, and renewal dates from vendor contracts for mid-market legal teams saving hours of manual review.", "valid"),
    ("Farm-to-kitchen subscription box delivering fresh organic vegetables directly from smallholder farmers to busy families while cutting food spoilage and improving farmer margins.", "valid"),
    ("Adaptive exam preparation platform for university students offering personalized quizzes, spaced repetition flashcards, and peer study groups.", "valid"),
    ("Smart waste sorting and recycling pickup platform helping residential societies track plastic diversion, earn rewards, and connect with certified recyclers.", "valid"),
    ("Online storefront for sustainable handcrafted cotton apparel targeting Gen-Z consumers with transparent supply chain stories and low-waste packaging.", "valid"),
    ("Fleet route optimization software helping regional delivery companies reduce fuel costs, monitor live driver ETAs, and automate proof of delivery.", "valid"),
    ("Mental wellness app providing guided CBT journaling, mood tracking, and affordable video sessions with licensed therapists for working professionals.", "valid"),
    ("Verified zero-brokerage rental housing platform helping students and young professionals discover safe apartments with digital lease agreements and deposit tracking.", "valid"),
    ("A creator community platform where educators host cohort courses, run live Q&A sessions, and manage paid member subscriptions without algorithm clutter.", "valid"),
    ("Cloud inventory and demand forecasting tool for neighborhood pharmacies to prevent stockouts of essential medicines and reduce expired batch losses.", "valid"),
    ("Peer-to-peer camera and film equipment rental platform with ID verification, damage protection insurance, and flexible weekend bookings for indie filmmakers.", "valid"),
    ("Renewable solar analytics platform allowing commercial buildings to monitor rooftop generation, detect inverter faults early, and export ESG reports.", "valid"),
    ("Automated expense approval and corporate card control tool enabling CFOs of growing startups to cap team software spend and close monthly books faster.", "valid"),
    ("Precision irrigation advisory using satellite soil moisture maps and SMS alerts to help small farms reduce water waste and improve seasonal crop yields.", "valid"),
    ("Cold chain telemetry sensor network tracking truck temperatures across highway routes to prevent spoilage of vaccines and dairy shipments.", "valid"),
    ("Subscription skincare box matching sensitive skin buyers with dermatologist-formulated travel cleansers and serums based on a quick diagnostic quiz.", "valid"),
    ("Remote speech coaching platform giving university graduates structured mock interview roleplays and pronunciation feedback before job placements.", "valid"),
    ("Private alumni directory and mentorship portal for business schools enabling graduates to post referrals, host city chapters, and organize annual reunions.", "valid"),
    ("Digital tenant ticketing and automated rent ledger software helping independent landlords collect monthly rent and schedule verified maintenance contractors.", "valid"),

    ("test test test asdfghjkl qwerty 12345 nothing here", "spam"),
    ("asdf jkl zxcv random letters testing form submit hello world", "spam"),
    ("make money fast guaranteed 10000 dollars daily click here free crypto airdrop", "spam"),
    ("buy cheap followers likes discount casino betting free bonus now", "spam"),
    ("aaa bbb ccc ddd eee fff just testing the app", "spam"),
    ("lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor", "spam"),
    ("idk something cool app idea maybe make money later whatever", "spam"),
    ("n/a none nothing blank dummy text example test", "spam"),
    ("my idea is an app that does everything and makes a billion dollars easy", "spam"),
    ("xxxyyyzzz 111222333 test idea demo placeholder", "spam"),
    ("free iphone giveaway winner claim prize urgently limited time offer", "spam"),
    ("hi hello good morning how are you doing today", "spam"),
    ("startup idea startup idea startup idea startup", "spam"),
    ("todo fill this later sample input dummy data", "spam"),
    ("earn passive income overnight zero effort secret method", "spam"),
    ("an amazing revolutionary next gen app like uber for everything in the world", "spam"),
    ("get rich quick double your bitcoin investment risk free join telegram link", "spam"),
    ("just checking if this website works properly ignore this entry", "spam"),
    ("some business selling stuff online to everyone who wants to buy", "spam"),
    ("1234567890 abcdefghij random input form check", "spam"),
    ("double your salary working 10 minutes a day guaranteed secret trick", "spam"),
    ("no idea yet just exploring the platform maybe food or tech", "spam"),
]
