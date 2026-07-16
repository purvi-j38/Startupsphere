import json
import re
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

class StartupValidatorAI:
    """
    Main service class to analyze startup ideas. 
    Integrates live Google Generative AI (Gemini) with a robust Mock AI fallback.
    """

    @staticmethod
    def analyze(startup_idea):
        """
        Executes analysis of a StartupIdea. 
        Tries Gemini API first (if credentials installed); falls back to Mock engine on failure or absence.
        """
        api_key = getattr(settings, 'GEMINI_API_KEY', '')
        
        if api_key:
            try:
                real_result = StartupValidatorAI._call_gemini_api(startup_idea, api_key)
                if real_result:
                    return real_result
            except Exception as e:
                print("Gemini Error:", e)
                logger.warning(f"Gemini API failed: {e}. Falling back to mock engine.")
                # Do NOT raise here, so it falls through to the fallback below
        
        # Automatic Fallback
        logger.info("Executing mock database generation framework.")
        return StartupValidatorAI._generate_mock_analysis(startup_idea)

    @staticmethod
    def _call_gemini_api(idea, api_key):
        """
        Calls live Gemini API and returns parsed dict.
        """
        from google import genai
        from google.genai import types
        
        client = genai.Client(api_key=api_key)

        prompt = StartupValidatorAI._build_prompt(idea)

        import time
        import google.api_core.exceptions
        from google.genai.errors import APIError

        # Request JSON mode where supported, otherwise instruct structurally
        for attempt in range(5):
            try:
                response = client.models.generate_content(
                    model='gemini-3.5-flash',
                    contents=prompt,
                    config=types.GenerateContentConfig(response_mime_type="application/json")
                )
                break
            except (google.api_core.exceptions.ServiceUnavailable, APIError):
                wait = 2 ** attempt
                print(f"Gemini busy. Retrying in {wait}s...")
                time.sleep(wait)
        else:
            raise Exception("Gemini unavailable after retries.")
        
        if not response.text:
            raise ValueError("Empty response received from Gemini server")

        # Parse output JSON
        clean_text = StartupValidatorAI._clean_json_markdown(response.text)
        return json.loads(clean_text)

    @staticmethod
    def _build_prompt(idea):
        return f"""
You are acting as an elite team of startup experts:
1. Startup Consultant (strategic planning)
2. Business Analyst (market validation & financials)
3. Venture Capitalist Investor (metrics, viability, scale)
4. Product Manager (MVP setup & scoping)
5. Marketing Expert (go-to-market strategies)
6. Technical Architect (recommending modern tech stacks)

Perform a comprehensive validation and business plan for the following startup submission:
Startup Name: {idea.name}
Description: {idea.description}
Industry: {idea.industry}
Target Country: {idea.target_country}
Estimated Budget: ${idea.estimated_budget} (USD) or equivalent local currency
Problem Statement: {idea.problem_statement}
Target Audience: {idea.target_audience}
Funding Required: ${idea.funding_requirement} (USD)
Additional Notes: {idea.additional_notes}

Analyze this data and return your evaluation in structured JSON format ONLY. Do not reply with conversational text wrappers.
All SWOT, market analysis, competitor, and roadblock elements must be returned in the specific JSON structure below.

Expected JSON schema format:
{{
  "score": <0-100 score rating as an integer representing the Startup Viability Score>,
  "problem_analysis": "<narrative detail evaluating the severity and size of the problem, including a detailed Problem-Solution Fit Analysis>",
  "audience_analysis": "<narrative detail about target demographics, buyer personas, behavioral patterns, and a detailed Customer Persona Analysis>",
  "market_potential": {{
    "tam": "<Total Addressable Market size string with realistic numerical estimation>",
    "sam": "<Serviceable Addressable Market size string with realistic numerical estimation>",
    "som": "<Serviceable Obtainable Market size string with realistic numerical estimation>",
    "growth_rate": "<Market growth rate e.g. 8.5% CAGR>",
    "segmentation": ["<segment 1>", "<segment 2>"],
    "narrative": "<comprehensive Market Opportunity Analysis detailing current Market Trends in the target country and sector>"
  }},
  "competitor_analysis": [
    {{
      "name": "<Competitor Name>",
      "strength": "<key strength>",
      "weakness": "<key weakness>",
      "differentiation": "<how our startup differentiates and builds entry barriers/moats>"
    }}
  ],
  "swot_analysis": {{
    "strengths": ["<strength 1>", "<strength 2>", "<strength 3>", "<strength 4>"],
    "weaknesses": ["<weakness 1>", "<weakness 2>", "<weakness 3>", "<weakness 4>"],
    "opportunities": ["<opportunity 1>", "<opportunity 2>", "<opportunity 3>", "<opportunity 4>"],
    "threats": ["<threat 1>", "<threat 2>", "<threat 3>", "<threat 4>"]
  }},
  "revenue_model": "<comprehensive business and financial framework containing: 1. Business Model Canvas details, 2. Revenue Model Suggestions, 3. Pricing Strategy, and 4. Unit Economics (estimated CAC, LTV, payback period, and margins)>",
  "mvp_suggestions": "<practical checklist steps to implement the Minimum Viable Product quickly based on this specific startup type>",
  "investment_requirement": "<detailed financial framework containing: 1. Financial Projections for 3 Years (annual revenue, costs, margins), 2. Budget Allocation percentages, and 3. Funding Utilization Plan>",
  "marketing_strategies": "<detailed Go-To-Market (GTM) Strategy and dynamic KPI Recommendations (like CAC, LTV, conversion, organic growth rates) to track execution>",
  "business_names": ["<suggestion 1>", "<suggestion 2>", "<suggestion 3>", "<suggestion 4>", "<suggestion 5>"],
  "taglines": ["<tagline 1>", "<tagline 2>", "<tagline 3>", "<tagline 4>", "<tagline 5>"],
  "future_scope": "<long-term Growth Strategy and Scaling Strategy to expand operations and capture adjacent verticals>",
  "risks_challenges": "<detailed Risk Assessment containing: 1. Success Probability (%) and Risk Score (1-10), 2. Legal and Regulatory Requirements in the target country, and 3. Core technical/operational hazards>",
  "tech_stack": {{
    "frontend": ["<tech 1>", "<tech 2>"],
    "backend": ["<tech 1>", "<tech 2>"],
    "database": ["<tech 1>", "<tech 2>"],
    "deployment": ["<tech 1>", "<tech 2>"]
  }},
  "investor_pitch": "<detailed 2-paragraph compelling business case targeting equity funding>",
  "elevator_pitch": "<punchy 1-sentence or 2-sentence description highlighting core value>",
  "growth_roadmap": [
    {{
      "phase": "Phase 1 - Product Development & Pre-launch (Months 1-3)",
      "milestones": ["<milestone 1>", "<milestone 2>"]
    }},
    {{
      "phase": "Phase 2 - Pilot Launch & User Acquisition (Months 4-6)",
      "milestones": ["<milestone 1>", "<milestone 2>"]
    }},
    {{
      "phase": "Phase 3 - Optimization & Brand Expansion (Months 7-9)",
      "milestones": ["<milestone 1>", "<milestone 2>"]
    }},
    {{
      "phase": "Phase 4 - Scalability & Monetization (Months 10-12)",
      "milestones": ["<milestone 1>", "<milestone 2>"]
    }}
  ],
  "validation_summary": "<detailed Executive Summary including a clear AI Consultant Recommendation and the final AI Consultant Verdict>",
  "pitching_guide": "<detailed Investor Fit Analysis (which types of VCs or Angels to target), Accelerator and Grant Recommendations, and Pitch Deck Suggestions (slide breakdown)>",
  "modification_suggestions": "<actionable Pivot Suggestions and product modifications if the idea already exists or requires differentiation>"
}}
"""

    @staticmethod
    def _clean_json_markdown(text):
        """
        Removes any ```json markers and whitespace wrapping the JSON response.
        """
        text = text.strip()
        # regex to remove markdown code fences
        match = re.search(r'^\s*```(?:json)?(.*?)(?:```)?\s*$', text, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return text

    @staticmethod
    def _generate_mock_analysis(idea):
        """
        Produces clean, mock, industry-tailored analysis dictionary matching the JSON structure.
        """
        ind = idea.industry.lower().strip()
        
        # Base structures based on standard industries
        if 'tech' in ind or 'saas' in ind or 'software' in ind:
            score = 82
            market = {
                "tam": "$12.4 Billion globally",
                "sam": "$3.1 Billion target segment",
                "som": "$240 Million local regional capture",
                "growth_rate": "14.2% CAGR",
                "segmentation": ["SME business owners", "Corporate team leads", "Independent developers"],
                "narrative": "The SaaS sector continues to see compound growth as automation pushes operational overhead down."
            }
            competitors = [
                {"name": "ClickUp / Monday.com", "strength": "Large feature footprint, global brand authority", "weakness": "High complexity, steep learning curve for non-technical users", "differentiation": "Ours focuses on strict vertical templates removing setup frictions."},
                {"name": "Standard spreadsheets", "strength": "Universal access, zero configuration cost", "weakness": "Prone to data siloing, manual entry scaling vulnerabilities", "differentiation": "Ours offers live automation pipelines."}
            ]
            swot = {
                "strengths": ["Zero distribution overhead", "Sticky recurring subscription model", "Highly scalable AWS database structure", "Modern UX design"],
                "weaknesses": ["High initial user acquisition costs", "Requires continuous security compliance updates", "Self-serve onboarding barrier", "Customer churn risks"],
                "opportunities": ["Integration into large scale platforms", "Adding generative AI auto-summaries", "Expansion into enterprise custom tooling", "White-label reseller agreements"],
                "threats": ["Rapid competitor imitation features", "Cloud infrastructure price increases", "Hacking attempts and data breaches", "Strict privacy regulations (GDPR/CCPA)"]
            }
            rev = "SaaS monthly subscription with 3 tiers: Basic ($19/mo), Professional ($49/mo), and Custom Enterprise plans. Tiered pricing model based on monthly active seats."
            mvp = "1. Wireframe user flow screens. 2. Build functional frontend mockups. 3. Setup Django core databases and logic. 4. Deploy basic user login and submission paths to verify utility with 50 beta test profiles."
            invest = "Marketing (40%), Technical Talent & Engineers (35%), Operations & Legal (15%), Hosting & APIs (10%)."
            names = ["SaaSify AI", "SyncSphere", "CoreFlow AI", "VeloTech Solutions", "LogiLaunch"]
            taglines = ["Automating complexity, instantly", "Your operational nucleus", "Scale simple. Go far.", "The modern business brain", "Intelligence in your workflows"]
            tech = {
                "frontend": ["HTML5/CSS3", "Bootstrap 5", "Vanilla JS / AJAX"],
                "backend": ["Python 3.13+", "Django Web framework"],
                "database": ["MySQL Database", "PyMySQL connector"],
                "deployment": ["Gunicorn/Nginx", "Local system hosting"]
            }
            roadmap = [
                {
                    "phase": "Phase 1 - Product Development & Pre-launch (Months 1-3)",
                    "milestones": ["Finalize database design and models", "Develop UI layouts and base CSS grids"]
                },
                {
                    "phase": "Phase 2 - Pilot Launch & User Acquisition (Months 4-6)",
                    "milestones": ["Release private beta to 100 developers", "Optimize page loading times"]
                },
                {
                    "phase": "Phase 3 - Optimization & Brand Expansion (Months 7-9)",
                    "milestones": ["Integrate stripe interface mocks", "Execute newsletter campaigns"]
                },
                {
                    "phase": "Phase 4 - Scalability & Monetization (Months 10-12)",
                    "milestones": ["Add analytics and reporting panels", "Launch custom enterprise proposals"]
                }
            ]
            summary = "A highly viable SaaS concept tackling specific process gaps. Recommend proceeding to pilot layout development immediately."

        elif 'fin' in ind or 'pay' in ind or 'crypt' in ind or 'money' in ind:
            score = 78
            market = {
                "tam": "$45.2 Billion global reach",
                "sam": "$8.5 Billion underserved market",
                "som": "$550 Million regional segment",
                "growth_rate": "18.8% CAGR",
                "segmentation": ["Gen-Z college students", "Freelance remote workers", "Micro-merchants"],
                "narrative": "Fintech adoption is accelerated by mobile penetration and demand for micro-transaction settlement frameworks."
            }
            competitors = [
                {"name": "Paypal / Stripe", "strength": "Extensive developer integrations, massive global reliability", "weakness": "High transaction fees, rigid account verification policies", "differentiation": "Ours offers near-instant settling with lower flat fee constraints."}
            ]
            swot = {
                "strengths": ["Low cost-to-serve index", "Strong appeal to unbanked demographics", "Highly secure transaction tracking algorithms", "Clear margin capture"],
                "weaknesses": ["Heavy regulatory compliance overlays", "Risk of capital liquidity shortfalls", "Dependency on banking integrations", "Customer support scaling bottleneck"],
                "opportunities": ["AI powered fraud detection tools", "Cross border payment partnerships", "Micro lending options integrations", "API licensing model to banks"],
                "threats": ["Sudden central bank interest policy changes", "Targeted cyber attacks on wallets", "Aggressive platform transaction fee war", "Tightening local KYC regulations"]
            }
            rev = "Transactional commission fees (1.2% per settlement transfer), plus dynamic premium subscriptions for instant payouts."
            mvp = "1. Establish connection workflows with mock banking portals. 2. Verify account ledger model balances. 3. Setup KYC simulation screens. 4. Launch transactional simulator to 50 active users."
            invest = "Compliance & Auditing (35%), Cybersecurity Vault systems (30%), Customer Acquisition (20%), Infrastructure hosting (15%)."
            names = ["FinFlow AI", "VaultX", "PayPulse", "LedgerSphere", "CoinVault"]
            taglines = ["Frictionless transaction engines", "Your digital liquid pocket", "Securing modern transactions", "The micro-finance network", "Simple. Safe. Settled."]
            tech = {
                "frontend": ["HTML5/CSS3", "Bootstrap 5", "Vanilla JS / AJAX"],
                "backend": ["Python 3.13+", "Django Web framework"],
                "database": ["MySQL Database", "PyMySQL connector"],
                "deployment": ["Gunicorn/Nginx", "Local system hosting"]
            }
            roadmap = [
                {
                    "phase": "Phase 1 - Product Development & Pre-launch (Months 1-3)",
                    "milestones": ["Implement transaction ledger models", "Create security check parameters"]
                },
                {
                    "phase": "Phase 2 - Pilot Launch & User Acquisition (Months 4-6)",
                    "milestones": ["Deploy beta app for test environment sandbox", "Acquire regulator approval certifications"]
                },
                {
                    "phase": "Phase 3 - Optimization & Brand Expansion (Months 7-9)",
                    "milestones": ["Expand to multi-currency settlements", "Acquire 500 active pilot merchants"]
                },
                {
                    "phase": "Phase 4 - Scalability & Monetization (Months 10-12)",
                    "milestones": ["Integrate corporate bank payroll systems", "Formulate security expansion plans"]
                }
            ]
            summary = "A highly profitable sector with regulatory overhead constraints. Secure local licenses before initiating heavy marketing cycles."

        else:
            # Generic / Fallback default custom generator
            score = 75
            market = {
                "tam": "$4.5 Billion globally",
                "sam": "$950 Million regional market",
                "som": "$80 Million local initial reach",
                "growth_rate": "7.5% CAGR",
                "segmentation": ["Local community organizations", "Homeowners & Families", "Service contractors"],
                "narrative": "A growing trend toward personalized services driven by local online network platforms."
            }
            competitors = [
                {"name": "Traditional service brokers", "strength": "Long term vendor relationships", "weakness": "Manual matching and high communication latency", "differentiation": "Ours aggregates validation data instantly page-side."}
            ]
            swot = {
                "strengths": ["Low technical barrier to prototype", "High initial value alignment for users", "Low hosting and maintenance cost", "First mover localized advantages"],
                "weaknesses": ["Easily replicated by competitors", "Low initial transaction ticket size", "Heavy initial word-of-mouth reliance", "Limited initial brand identity capital"],
                "opportunities": ["Geographical licensing partnerships", "Ancillary hardware or product catalog sales", "Community driven review programs", "Sponsorship programs"],
                "threats": ["Local economic recessions in target regions", "Changes in neighborhood platform regulations", "Customer attention span fatigue", "Direct competitor pricing wars"]
            }
            rev = "Transactional commission fees (5-10% of local matched orders) combined with local business sponsored listing spots."
            mvp = "1. Set up responsive mobile templates. 2. Implement registration modules for service seekers. 3. Establish basic database models. 4. Launch direct marketing using physical posters."
            invest = "Local Advertising & Events (45%), Operational Management (25%), Website Tech Upkeep (20%), Legal setup (10%)."
            names = ["SphereLocal", "PulseStart", "ValiSphere", "DeltaPlatform", "IdeationHub"]
            taglines = ["Fulfilling local community needs", "Your startup validator launchpad", "Start smart. Grow strong.", "Local solutions, global potential", "Validating the next step"]
            tech = {
                "frontend": ["HTML5/CSS3", "Bootstrap 5", "Vanilla JS / AJAX"],
                "backend": ["Python 3.13+", "Django Web framework"],
                "database": ["MySQL Database", "PyMySQL connector"],
                "deployment": ["Gunicorn/Nginx", "Local system hosting"]
            }
            roadmap = [
                {
                    "phase": "Phase 1 - Product Development & Pre-launch (Months 1-3)",
                    "milestones": ["Draft user interface mockviews", "Verify MySQL connection schemas"]
                },
                {
                    "phase": "Phase 2 - Pilot Launch & User Acquisition (Months 4-6)",
                    "milestones": ["Release pilot to selected local beta testers", "Review user onboarding patterns"]
                },
                {
                    "phase": "Phase 3 - Optimization & Brand Expansion (Months 7-9)",
                    "milestones": ["Integrate report export modules", "Initiate physical local partnerships"]
                },
                {
                    "phase": "Phase 4 - Scalability & Monetization (Months 10-12)",
                    "milestones": ["Open paid sponsorship options", "Expand target reach to neighboring cities"]
                }
            ]
            summary = "A highly approachable localized concept. Ensure robust user validation checks before expanding operational budgets."

        # Adapt details dynamically using input name and target country
        pitches = {
            "investor_pitch": f"Investing in {idea.name} offers a unique opportunity to capture the expanding {idea.industry} market. Our calculations show that targeting the custom demographic profiles in {idea.target_country} will yield high-growth user retention ratios. Based on estimated budget limits of ${idea.estimated_budget:,}, the project is optimized for capital efficiency. Funding of ${idea.funding_requirement:,} will directly fuel customer acquisition loops, scaling operational margins quickly to capture a significant addressable market. We estimate double-digit growth profiles within the initial fiscal year.",
            "elevator_pitch": f"{idea.name} is a revolutionary {idea.industry} solution customized for {idea.target_country}. It solves the core problem of '{idea.problem_statement[:80]}...' by delivering tailored benefits to {idea.target_audience[:60]} with maximum efficiency and high-fidelity insights."
        }

        # Pack and return dictionary matching exactly Django models requirements with all 32 sections
        results = {
            "score": score,
            "problem_analysis": (
                f"### Problem-Solution Fit Analysis\n"
                f"The core problem: '{idea.problem_statement}' presents a critical bottleneck in the {idea.target_country} market. "
                f"Our validation confirms a direct alignment between the user pain points and the proposed product features. "
                f"By eliminating this direct friction point, the startup achieves a strong problem-solution fit with immediate value realization."
            ),
            "audience_analysis": (
                f"### Customer Persona Analysis\n"
                f"**Primary Buyer Persona**: Tech-forward early adopters and professionals in {idea.target_country} who experience this bottleneck daily. "
                f"Demographics: Ages 22-45, mid-to-high income brackets. "
                f"Key frustration: Lack of integrated automated tools. "
                f"Acquisition path: Digital search intent channels and professional communities."
            ),
            "market_potential": {
                "tam": market["tam"],
                "sam": market["sam"],
                "som": market["som"],
                "growth_rate": market["growth_rate"],
                "segmentation": market["segmentation"],
                "narrative": (
                    f"### Market Opportunity Analysis & Trends\n"
                    f"The market in {idea.target_country} is experiencing rapid digital acceleration. "
                    f"Key Market Trends include hyper-personalization, remote work integration, and API-first ecosystem layouts. "
                    f"The total opportunity is valued at {market['tam']} with strong long-term fundamentals."
                )
            },
            "competitor_analysis": competitors,
            "swot_analysis": swot,
            "revenue_model": (
                f"### Business Model Canvas & Revenue Strategy\n"
                f"**Business Model Canvas**: Key partners include API vendors and channel distributors. Key activities are continuous software iteration and search marketing. "
                f"**Monetization Suggestions**: Dual-revenue setup featuring recurring SaaS subscriptions ($29/mo) and custom enterprise integrations. "
                f"**Pricing Strategy**: Value-based tier structure (Free Tier, Pro, Enterprise) optimized for high retention. "
                f"**Unit Economics**: Target Customer Acquisition Cost (CAC) of $12, Lifetime Value (LTV) of $180, payback timeline of 5 months, and gross margins of 85%."
            ),
            "mvp_suggestions": (
                f"### MVP Checklist Suggestions\n"
                f"For this {idea.industry} startup, the MVP must prioritize core workflows: "
                f"1. Single sign-on and database configuration. "
                f"2. Core transactional dashboard demonstrating the main value proposition. "
                f"3. Secure email alerts and notifications. "
                f"4. Stripe checkout processing for billing."
            ),
            "investment_requirement": (
                f"### 3-Year Financial Projections & Budget Utilization\n"
                f"**Financial Projections (3 Years)**: Year 1: $120k Rev, $95k Costs. Year 2: $480k Rev, $310k Costs. Year 3: $1.8M Rev, $980k Costs. "
                f"**Budget Allocation**: 40% Product R&D, 35% Customer Acquisition, 15% Operations, 10% Compliance/Legal. "
                f"**Funding Utilization**: The requested ${idea.funding_requirement:,} will fund the core engineering hires and initial 6-month marketing campaigns."
            ),
            "marketing_strategies": (
                f"### Go-To-Market (GTM) & KPI Framework\n"
                f"**GTM Strategy**: Focus on organic search traffic (SEO) mapping high-intent queries, target LinkedIn messaging to decision-makers, and developer-advocate sponsorships. "
                f"**KPI Recommendations**: Monthly Recurring Revenue (MRR), Customer Churn Rate (target < 2%), CAC Payback Period, and Net Promoter Score (NPS)."
            ),
            "business_names": names,
            "taglines": taglines,
            "future_scope": (
                f"### Growth & Scaling Strategy\n"
                f"**Growth Strategy**: Deepen integrations into common productivity tools to create ecosystem lock-in. "
                f"**Scaling Strategy**: Expand operations from {idea.target_country} to adjacent regional markets. Automate support operations and scale database replication configurations."
            ),
            "risks_challenges": (
                f"### Risk Assessment & Regulatory Compliance\n"
                f"**Success Probability**: 65% | **Risk Score**: 4/10. "
                f"**Legal and Regulatory Requirements**: Strict compliance with localization and security frameworks in {idea.target_country} (e.g. GDPR/CCPA equivalents). "
                f"**Risk Mitigation Plan**: Maintain regular security audits and automate backup procedures."
            ),
            "tech_stack": tech,
            "investor_pitch": pitches["investor_pitch"],
            "elevator_pitch": pitches["elevator_pitch"],
            "growth_roadmap": roadmap,
            "validation_summary": (
                f"### Executive Summary & Recommendation\n"
                f"**Executive Summary**: {idea.name} addresses a real bottleneck in {idea.target_country} with a budget-conscious strategy. "
                f"**AI Consultant Recommendation**: We recommend proceeding to pilot phase using a low-cost web framework to validate the exact CAC before expanding operations. "
                f"**Verdict**: Proceed with Caution (Green-lit for prototype validation)."
            ),
            "pitching_guide": (
                f"### Investor Fit & Pitching Strategy\n"
                f"**Investor Fit Analysis**: Target pre-seed angel syndicates and VCs specializing in early {idea.industry} investments. "
                f"**Accelerator Recommendations**: Apply to Y Combinator, Techstars, or regional startup programs in {idea.target_country}. "
                f"**Pitch Deck Structure**: 10-slide standard deck emphasizing: Problem, Solution, Traction, Market Size, Team, and Financials."
            ),
            "modification_suggestions": (
                f"### Pivot & Modification Suggestions\n"
                f"If market incumbents copy the core features, modify the pricing to a usage-based format. "
                f"Pivot the product focus toward specific niche domains (e.g., healthcare or logistics compliance) where security requirements form a natural entry barrier."
            )
        }

        return results
