from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from pydantic import ValidationError

from analysis.models import GeminiAnalysisCache, StartupAnalysis
from analysis.schemas import StartupGeminiResponse, VerdictEnum
from analysis.services import (
    CACHE_TTL_DAYS,
    PROMPT_VERSION,
    StartupValidatorAI,
    _apply_verdict_rules,
)
from reports.utils import PDFReportGenerator
from startup.models import StartupIdea


def _sample_gemini_payload(
    verdict="CONDITIONAL_GO",
    competition="MODERATE",
    differentiation="CLEAR",
    demand_evidence="MODERATE",
    switching_reason="MODERATE",
    budget_feasibility="FEASIBLE",
):
    return {
        "executive": {
            "verdict": verdict,
            "headline": "Viable only if agency retention holds past month 3.",
            "confidence_note": "Founder claims are treated as unverified.",
            "summary": "Niche workflow pain exists, but incumbent bundling remains the top threat.",
            "failure_reasons": [
                "Incumbents could bundle automated payment reminders for free.",
                "Small agencies have high churn and tight software budgets.",
            ],
            "top_reasons": [
                "Specific target segment with recurring invoice pain.",
                "Lean budget aligns with web SaaS build.",
            ],
            "immediate_actions": [
                "Collect 5 paid pre-orders from target agencies.",
                "Ship a clickable invoicing reminder prototype.",
            ],
        },
        "rubric": {
            "competition": {"rating": competition, "reason": "Multiple invoicing tools exist locally."},
            "differentiation": {"rating": differentiation, "reason": "Focused on UPI + WhatsApp agency nudges."},
            "demand_evidence": {"rating": demand_evidence, "reason": "No independent third-party demand proof yet."},
            "switching_reason": {"rating": switching_reason, "reason": "Saves manual follow-up hours weekly."},
            "budget_feasibility": {"rating": budget_feasibility, "reason": "Adequate for lean MVP, tight for CAC."},
        },
        "problem_fit": {
            "summary": "Manual payment chasing wastes hours every week.",
            "pain_points": ["Late invoices", "Scattered follow-up emails"],
            "value_prop": "Automate reminders and collect payments faster.",
        },
        "audience": {
            "primary_persona": "Founder of a 5-20 person agency.",
            "buyer_segments": ["Design studios", "Boutique marketing agencies"],
            "acquisition_channels": ["Cold outbound", "LinkedIn content"],
            "willingness_to_pay": "$29-$79/month",
        },
        "market_potential": {
            "tam": "$12B global (est.)",
            "sam": "$900M India & SEA (est.)",
            "som": "$4M 3-year target (est.)",
            "growth_rate": "14% CAGR",
            "segmentation": ["Freelance studios", "SMBs"],
            "narrative": "Growing digital services sector increases demand for lightweight finance ops.",
        },
        "competitor_analysis": [
            {
                "name": "Zoho Invoice",
                "strength": "Strong India presence",
                "weakness": "Less focused on automated agency nudges",
                "differentiation": "Purpose-built follow-up workflows for agencies",
            },
            {
                "name": "FreshBooks",
                "strength": "Polished UX",
                "weakness": "Pricing scales steeply",
                "differentiation": "Simpler flat pricing for small teams",
            },
        ],
        "swot_analysis": {
            "strengths": ["Clear niche", "Low infrastructure cost"],
            "weaknesses": ["Crowded horizontal market", "Low switching moat early"],
            "opportunities": ["UPI autopay adoption", "Agency communities"],
            "threats": ["Incumbent bundling", "Price sensitivity"],
        },
        "revenue": {
            "model_type": "B2B SaaS Subscription",
            "pricing_tiers": ["Starter $19/mo", "Studio $49/mo"],
            "unit_economics": "Estimated LTV/CAC ~3.5x with self-serve onboarding.",
            "margin_note": "75-85% gross margin typical for SaaS.",
        },
        "mvp_steps": [
            {"step": 1, "title": "Invoice CRUD", "detail": "Create and send branded invoices.", "est_weeks": 2},
            {"step": 2, "title": "Reminder Engine", "detail": "Automated email & WhatsApp nudges.", "est_weeks": 2},
            {"step": 3, "title": "Payment Links", "detail": "UPI & Stripe checkout hooks.", "est_weeks": 2},
        ],
        "investment": {
            "year1_target": "$60K ARR / $45K spend",
            "year3_target": "$450K ARR / $280K spend",
            "runway_note": "12-month lean runway at current budget and target raise.",
            "allocations": [
                {"category": "Product & Eng", "percent": 50, "amount_note": "$18.5K"},
                {"category": "GTM & Marketing", "percent": 30, "amount_note": "$11K"},
                {"category": "Ops & Buffer", "percent": 20, "amount_note": "$7.5K"},
            ],
        },
        "marketing": {
            "launch_hook": "Stop chasing late invoices every Friday.",
            "channels": ["LinkedIn", "Agency Slack groups"],
            "seo_keywords": ["agency invoicing", "payment reminder automation"],
            "kpis": ["Trial-to-paid %", "DSO reduction", "Monthly churn"],
        },
        "business_names": ["FlowDesk", "NudgePay", "BillCraft"],
        "taglines": ["Get paid without the awkward follow-up.", "Invoices that chase themselves.", "Cashflow for creative teams."],
        "future_scope": ["Expand to retainers & contracts.", "Add multi-currency tax reporting."],
        "risks": {
            "risk_score_out_of_10": 6,
            "regulations": ["India DPDP Act", "GST e-invoicing rules"],
            "items": [
                {"risk": "Incumbent feature overlap", "severity": "HIGH", "mitigation": "Focus on agency-specific workflows."},
                {"risk": "Payment gateway compliance", "severity": "MEDIUM", "mitigation": "Use PCI-compliant PSPs."},
            ],
        },
        "tech_stack": {
            "frontend": ["React", "Tailwind CSS"],
            "backend": ["Django", "DRF"],
            "database": ["MySQL"],
            "deployment": ["Railway"],
        },
        "investor_pitch": "FlowDesk automates invoicing follow-ups for boutique agencies, turning unpredictable cashflow into automated collections.",
        "elevator_pitch": "Automated invoicing and payment follow-ups built specifically for small creative agencies.",
        "growth_roadmap": [
            {"phase": "Phase 1 (Months 1-3)", "milestones": ["Ship MVP", "Onboard 15 beta agencies"]},
            {"phase": "Phase 2 (Months 4-6)", "milestones": ["Launch UPI links", "Hit 50 paying teams"]},
            {"phase": "Phase 3 (Months 7-9)", "milestones": ["Add WhatsApp nudges", "Partner with 3 communities"]},
            {"phase": "Phase 4 (Months 10-12)", "milestones": ["Scale SEO", "Reach $5K MRR"]},
        ],
        "pitching": {
            "ask_summary": "Raising $25K pre-seed for 12 months of product and GTM.",
            "target_investors": [
                {"name": "100X.VC", "focus": "Early India SaaS", "stage": "Pre-seed"},
                {"name": "SaaSBOOMi Angels", "focus": "B2B SaaS founders", "stage": "Angel"},
            ],
            "deck_outline": ["Problem", "Solution", "Product", "Market (est.)", "Go-To-Market"],
        },
        "modification_suggestions": [
            "Bundle client approval workflows to boost stickiness.",
            "Offer a free invoice template generator for SEO acquisition.",
        ],
    }


def _fake_nlp_result(score=78, quality_label="valid", db_matches=None):
    return {
        "score": score,
        "problem_analysis": "Local NLP problem analysis.",
        "audience_analysis": "Local NLP audience analysis.",
        "market_potential": {"tam": "$1B", "sam": "$100M", "som": "$5M", "growth_rate": "10%", "narrative": "Local market."},
        "competitor_analysis": [],
        "swot_analysis": {"strengths": ["S1"], "weaknesses": ["W1"], "opportunities": ["O1"], "threats": ["T1"]},
        "revenue_model": "Local revenue model.",
        "mvp_suggestions": "1. Build core MVP.",
        "investment_requirement": "Local investment.",
        "marketing_strategies": "Local marketing.",
        "business_names": ["LocalName"],
        "taglines": ["Local tagline"],
        "future_scope": "Local future scope.",
        "risks_challenges": "Local risks.",
        "tech_stack": {"backend": ["Django"]},
        "investor_pitch": "Local investor pitch.",
        "elevator_pitch": "Local elevator pitch.",
        "growth_roadmap": [{"phase": "Phase 1", "milestones": ["Launch"]}],
        "validation_summary": "Local NLP validation summary.",
        "pitching_guide": "Local pitching guide.",
        "modification_suggestions": "Local modifications.",
        "nlp_insights": {
            "libraries_active": {"spacy": True},
            "score_breakdown": {
                "problem_solution_fit": 20,
                "audience_alignment": 16,
                "clarity_quality": 16,
                "domain_fit": 15,
                "financial_feasibility": 11,
            },
            "matched_archetype": {"label": "B2B SaaS", "confidence": 0.8},
            "sklearn": {"predicted_intent": "SaaS", "intent_confidence": 0.8, "quality_label": quality_label},
            "nltk": {"problem_urgency_label": "High", "problem_sentiment": {"compound": -0.4}, "word_count": 60, "flesch_reading_ease": 55},
            "spacy": {"entities": [], "audience_phrases": ["agencies"]},
            "yake": {"keywords": [{"keyword": "invoicing", "score": 0.1}]},
            "gensim": {"topics": [{"label": "saas billing"}]},
            "sentence_transformers": {
                "problem_solution_sim": 0.72,
                "problem_solution_label": "Strong",
                "audience_solution_sim": 0.68,
                "audience_solution_label": "Good",
                "similar_existing": db_matches or [],
            },
        },
    }


def _grounded_ok():
    return {
        "status": "grounded",
        "sources": [{"title": "Example Market Report", "uri": "https://example.com/report"}],
        "web_search_queries": ["agency invoicing india"],
        "search_entry_point_html": "<div>Google Search Suggestions</div>",
        "error": "",
    }


class StructuredValidationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testoperator", password="securepassword123")
        self.idea = StartupIdea.objects.create(
            user=self.user,
            name="FlowDesk CRM",
            description="Automated invoicing and follow-up SaaS for boutique marketing agencies.",
            industry="saas",
            target_country="India",
            estimated_budget=12000,
            problem_statement="Small agencies lose hours chasing late client payments manually.",
            target_audience="Small marketing agencies, team size 5-20.",
            funding_requirement=25000,
            additional_notes="Support UPI and Stripe.",
        )

    def test_pydantic_schema_and_verdict_enum(self):
        resp = StartupGeminiResponse.model_validate(_sample_gemini_payload("GO"))
        self.assertEqual(resp.executive.verdict, VerdictEnum.GO)
        self.assertNotIn("success_probability_pct", resp.risks.model_dump())
        self.assertTrue(resp.executive.failure_reasons)

        bad = _sample_gemini_payload("MAYBE")
        with self.assertRaises(ValidationError):
            StartupGeminiResponse.model_validate(bad)

        too_many_names = _sample_gemini_payload()
        too_many_names["business_names"] = ["A", "B", "C", "D", "E", "F"]
        with self.assertRaises(ValidationError):
            StartupGeminiResponse.model_validate(too_many_names)

    def test_python_verdict_rules(self):
        # 1. Crowded + NONE differentiation -> NO_GO
        r1 = StartupGeminiResponse.model_validate(
            _sample_gemini_payload(verdict="CONDITIONAL_GO", competition="CROWDED", differentiation="NONE")
        )
        final1, raw1, rules1 = _apply_verdict_rules(r1, grounding_ok=True, venture_type="software")
        self.assertEqual(raw1, "CONDITIONAL_GO")
        self.assertEqual(final1, "NO_GO")
        self.assertTrue(rules1)

        # 2. Crowded + WEAK differentiation + unproven demand -> at most PIVOT (not auto NO_GO)
        r2 = StartupGeminiResponse.model_validate(
            _sample_gemini_payload(verdict="GO", competition="CROWDED", differentiation="WEAK", demand_evidence="UNPROVEN")
        )
        final2, _, _ = _apply_verdict_rules(r2, grounding_ok=True, venture_type="hybrid")
        self.assertEqual(final2, "PIVOT")

        # 3. Moderate competition + GO + unproven demand -> capped at CONDITIONAL_GO
        r3 = StartupGeminiResponse.model_validate(
            _sample_gemini_payload(verdict="GO", competition="MODERATE", differentiation="STRONG", demand_evidence="UNPROVEN")
        )
        final3, _, _ = _apply_verdict_rules(r3, grounding_ok=True, venture_type="physical")
        self.assertEqual(final3, "CONDITIONAL_GO")

        # 4. Strong everything + grounding failed: allowed with note by default, capped when strict=True
        r4 = StartupGeminiResponse.model_validate(
            _sample_gemini_payload(verdict="GO", competition="LOW", differentiation="STRONG", demand_evidence="STRONG")
        )
        final4_default, _, notes4 = _apply_verdict_rules(r4, grounding_ok=False, require_search_for_go=False)
        self.assertEqual(final4_default, "GO")
        self.assertTrue(any("grounding" in r.lower() for r in notes4))

        final4_strict, _, rules4 = _apply_verdict_rules(r4, grounding_ok=False, require_search_for_go=True)
        self.assertEqual(final4_strict, "CONDITIONAL_GO")
        self.assertTrue(any("grounding" in r.lower() for r in rules4))

        # 5. Strong everything + grounding ok -> GO allowed with no override notes
        final5, _, rules5 = _apply_verdict_rules(r4, grounding_ok=True)
        self.assertEqual(final5, "GO")
        self.assertEqual(rules5, [])

    def test_cache_ttl_is_7_days_and_key_sensitive(self):
        self.assertEqual(CACHE_TTL_DAYS, 7)
        nlp = _fake_nlp_result()
        k1 = StartupValidatorAI._compute_cache_key(self.idea, nlp, "model-a", "v3.0")
        k2 = StartupValidatorAI._compute_cache_key(self.idea, nlp, "model-a", "v3.0")
        k_model = StartupValidatorAI._compute_cache_key(self.idea, nlp, "model-b", "v3.0")
        k_prompt = StartupValidatorAI._compute_cache_key(self.idea, nlp, "model-a", "v3.1")
        self.assertEqual(k1, k2)
        self.assertNotEqual(k1, k_model)
        self.assertNotEqual(k1, k_prompt)

    @patch("analysis.services.StartupNLPEngine.analyze")
    @patch("analysis.services.StartupValidatorAI._call_gemini_api")
    def test_cache_hit_skips_gemini_call(self, mock_gemini, mock_nlp):
        mock_nlp.return_value = _fake_nlp_result(score=81)
        mock_gemini.return_value = (
            StartupGeminiResponse.model_validate(_sample_gemini_payload("GO")),
            {"latency_ms": 1200, "total_tokens": 2000},
            _grounded_ok(),
        )
        with self.settings(USE_GEMINI_ENRICHMENT=True, GEMINI_API_KEY="fake-key", GEMINI_MODEL="test-model"):
            res1 = StartupValidatorAI.analyze(self.idea)
            res2 = StartupValidatorAI.analyze(self.idea)

        mock_gemini.assert_called_once()
        self.assertFalse(res1["nlp_insights"]["cache_hit"])
        self.assertTrue(res2["nlp_insights"]["cache_hit"])
        self.assertEqual(res2["nlp_insights"]["execution_mode"], "hybrid_nlp_plus_gemini_cached")
        self.assertEqual(res2["verdict"], "GO")
        self.assertEqual(res2["score"], 81)
        self.assertEqual(len(res2["structured_output"]["grounding"]["sources"]), 1)
        entry = GeminiAnalysisCache.objects.get(cache_key=res1["cache_key"])
        self.assertEqual(entry.hit_count, 1)

    @patch("analysis.services.StartupNLPEngine.analyze")
    @patch("analysis.services.StartupValidatorAI._call_gemini_api")
    def test_expired_and_invalid_cache_treated_as_misses(self, mock_gemini, mock_nlp):
        mock_nlp.return_value = _fake_nlp_result(score=76)
        payload = _sample_gemini_payload("PIVOT")
        mock_gemini.return_value = (
            StartupGeminiResponse.model_validate(payload),
            {"latency_ms": 900, "total_tokens": 1800},
            _grounded_ok(),
        )

        with self.settings(USE_GEMINI_ENRICHMENT=True, GEMINI_API_KEY="fake-key", GEMINI_MODEL="test-model"):
            key = StartupValidatorAI._compute_cache_key(self.idea, _fake_nlp_result(score=76), "test-model", PROMPT_VERSION)
            old = GeminiAnalysisCache.objects.create(
                cache_key=key,
                model_name="test-model",
                prompt_version=PROMPT_VERSION,
                response_json={"data": payload, "grounding": _grounded_ok()},
            )
            GeminiAnalysisCache.objects.filter(pk=old.pk).update(
                created_at=timezone.now() - timedelta(days=CACHE_TTL_DAYS + 1)
            )
            res1 = StartupValidatorAI.analyze(self.idea)
            self.assertFalse(res1["nlp_insights"]["cache_hit"])
            self.assertEqual(mock_gemini.call_count, 1)

            GeminiAnalysisCache.objects.filter(cache_key=key).update(response_json={"broken": True})
            res2 = StartupValidatorAI.analyze(self.idea)
            self.assertFalse(res2["nlp_insights"]["cache_hit"])
            self.assertEqual(mock_gemini.call_count, 2)

    @patch("analysis.services.StartupNLPEngine.analyze")
    @patch("analysis.services.StartupValidatorAI._call_gemini_api")
    def test_fallback_and_spam_do_not_derive_verdict(self, mock_gemini, mock_nlp):
        mock_nlp.return_value = _fake_nlp_result(score=88, quality_label="valid")
        mock_gemini.side_effect = RuntimeError("timeout")
        with self.settings(USE_GEMINI_ENRICHMENT=True, GEMINI_API_KEY="fake-key"):
            fallback_res = StartupValidatorAI.analyze(self.idea)
        self.assertEqual(fallback_res["verdict"], "")
        self.assertEqual(fallback_res["structured_output"], {})
        self.assertEqual(fallback_res["nlp_insights"]["execution_mode"], "local_nlp_only_fallback")

        mock_gemini.reset_mock()
        mock_nlp.return_value = _fake_nlp_result(score=20, quality_label="spam")
        with self.settings(USE_GEMINI_ENRICHMENT=True, GEMINI_API_KEY="fake-key"):
            spam_res = StartupValidatorAI.analyze(self.idea)
        mock_gemini.assert_not_called()
        self.assertEqual(spam_res["verdict"], "")
        self.assertEqual(spam_res["nlp_insights"]["execution_mode"], "local_nlp_only_spam_skipped")

    def test_report_detail_renders_rubric_grounding_and_legacy_and_pdf(self):
        self.client.force_login(self.user)

        merged = StartupValidatorAI._merge_results(
            _fake_nlp_result(score=81),
            StartupGeminiResponse.model_validate(_sample_gemini_payload("GO", competition="MODERATE", differentiation="CLEAR", demand_evidence="STRONG")),
            model_name="test-model",
            cache_key="k1",
            cache_hit=True,
            grounding={"status": "failed", "sources": [], "web_search_queries": [], "search_entry_point_html": "", "error": "429"},
        )
        # Grounding failed with default setting -> GO stays GO with transparent note; strict mode caps to CONDITIONAL_GO
        self.assertEqual(merged["verdict"], "GO")

        structured = StartupAnalysis.objects.create(
            startup_idea=self.idea,
            score=merged["score"],
            problem_analysis=merged["problem_analysis"],
            audience_analysis=merged["audience_analysis"],
            market_potential=merged["market_potential"],
            competitor_analysis=merged["competitor_analysis"],
            swot_analysis=merged["swot_analysis"],
            revenue_model=merged["revenue_model"],
            mvp_suggestions=merged["mvp_suggestions"],
            investment_requirement=merged["investment_requirement"],
            marketing_strategies=merged["marketing_strategies"],
            business_names=merged["business_names"],
            taglines=merged["taglines"],
            future_scope=merged["future_scope"],
            risks_challenges=merged["risks_challenges"],
            tech_stack=merged["tech_stack"],
            investor_pitch=merged["investor_pitch"],
            elevator_pitch=merged["elevator_pitch"],
            growth_roadmap=merged["growth_roadmap"],
            validation_summary=merged["validation_summary"],
            pitching_guide=merged["pitching_guide"],
            modification_suggestions=merged["modification_suggestions"],
            nlp_insights=merged["nlp_insights"],
            verdict=merged["verdict"],
            structured_output=merged["structured_output"],
            cache_key=merged["cache_key"],
        )
        resp = self.client.get(reverse("analysis:report_detail", args=[structured.id]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Submission score")
        self.assertContains(resp, "VERDICT: GO")
        self.assertContains(resp, "Strongest Reasons for Failure")
        self.assertContains(resp, "Critical Investor Rubric")
        self.assertContains(resp, "Unverified AI estimate")
        self.assertNotContains(resp, "success_probability_pct")

        pdf_bytes = PDFReportGenerator.generate(structured)
        self.assertTrue(pdf_bytes.startswith(b"%PDF"))

        legacy_idea = StartupIdea.objects.create(
            user=self.user,
            name="Legacy Venture",
            description="Old report fixture.",
            industry="fintech",
            target_country="USA",
            estimated_budget=5000,
            problem_statement="Old problem.",
            target_audience="Old audience.",
            funding_requirement=10000,
        )
        legacy = StartupAnalysis.objects.create(
            startup_idea=legacy_idea,
            score=72,
            problem_analysis="Legacy problem prose.",
            audience_analysis="Legacy audience prose.",
            market_potential={"tam": "$2B", "sam": "$200M", "som": "$5M", "growth_rate": "9%", "narrative": "Legacy."},
            competitor_analysis=[],
            swot_analysis={"strengths": ["S"], "weaknesses": ["W"], "opportunities": ["O"], "threats": ["T"]},
            revenue_model="Legacy rev.",
            mvp_suggestions="Legacy MVP.",
            investment_requirement="Legacy inv.",
            marketing_strategies="Legacy mkt.",
            business_names=["Legacy"],
            taglines=["Tag"],
            future_scope="Legacy scope.",
            risks_challenges="Legacy risks.",
            tech_stack={"backend": ["Django"]},
            investor_pitch="Legacy pitch.",
            elevator_pitch="Legacy elevator.",
            growth_roadmap=[{"phase": "P1", "milestones": ["M1"]}],
            validation_summary="Legacy summary.",
        )
        resp2 = self.client.get(reverse("analysis:report_detail", args=[legacy.id]))
        self.assertEqual(resp2.status_code, 200)
        self.assertContains(resp2, "Not assessed")
        self.assertContains(resp2, "Submission score")

    def test_markdown_filters_render_cleanly_and_escape_html(self):
        from analysis.templatetags.markdown_extras import render_inline_md, render_md, strip_md

        raw = (
            "# Title\n"
            "### Sub **bold** and *italic*\n"
            "- Item `code`\n"
            "1. Step one\n"
            "<script>alert(1)</script>\n"
            "---\n"
            "Paragraph with **emphasis**."
        )
        html = str(render_md(raw))
        self.assertIn("<h4>Title</h4>", html)
        self.assertIn("<h4>Sub <strong>bold</strong> and <em>italic</em></h4>", html)
        self.assertIn("<ul><li>Item <code>code</code></li></ul>", html)
        self.assertIn("<ol><li>Step one</li></ol>", html)
        self.assertIn("<hr>", html)
        self.assertIn("<p>Paragraph with <strong>emphasis</strong>.</p>", html)
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn("###", html)
        self.assertNotIn("**", html)

        self.assertEqual(str(render_inline_md("### **Hello** `world`")), "<strong>Hello</strong> <code>world</code>")
        self.assertEqual(strip_md("## **Clean** *text* `now`"), "Clean text now")
