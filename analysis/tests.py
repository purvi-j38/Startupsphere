import io
from django.test import TestCase
from django.contrib.auth.models import User
from django.conf import settings
from unittest.mock import patch, MagicMock

from startup.models import StartupIdea
from analysis.models import StartupAnalysis
from analysis.services import StartupValidatorAI
from reports.utils import PDFReportGenerator

class StartupSphereAITests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testoperator", password="securepassword123")
        self.idea = StartupIdea.objects.create(
            user=self.user,
            name="AlphaTech CRM",
            description="A lightweight CRM for boutique marketing agencies in developing markets.",
            industry="saas",
            target_country="India",
            estimated_budget=12000,
            problem_statement="Small agencies lose client follow-ups due to complex, overpriced SaaS software.",
            target_audience="Small marketing agencies, team size 5-20.",
            funding_requirement=25000,
            additional_notes="Prioritize clean local hosting stack recommendations."
        )

    def test_mock_ai_engine_data_compliance(self):
        """
        Verify the mock analyzer generates realistic business plans complying with the exact schema.
        """
        result = StartupValidatorAI._generate_mock_analysis(self.idea)
        
        # Schema verification
        self.assertIn("score", result)
        self.assertTrue(70 <= result["score"] <= 95)
        
        self.assertIn("problem_analysis", result)
        self.assertIn("audience_analysis", result)
        
        # SWOT analysis structure
        self.assertIn("swot_analysis", result)
        self.assertIn("strengths", result["swot_analysis"])
        self.assertIn("weaknesses", result["swot_analysis"])
        self.assertIn("opportunities", result["swot_analysis"])
        self.assertIn("threats", result["swot_analysis"])
        
        # Market potential structure
        self.assertIn("market_potential", result)
        self.assertIn("tam", result["market_potential"])
        self.assertIn("sam", result["market_potential"])
        self.assertIn("som", result["market_potential"])
        self.assertIn("growth_rate", result["market_potential"])
        
        # Competitors & stack
        self.assertIn("competitor_analysis", result)
        self.assertIn("tech_stack", result)
        self.assertIn("growth_roadmap", result)
        self.assertIn("elevator_pitch", result)
        self.assertIn("investor_pitch", result)
        self.assertIn("validation_summary", result)
        self.assertIn("pitching_guide", result)
        self.assertIn("modification_suggestions", result)

    @patch('analysis.services.StartupValidatorAI._call_gemini_api')
    def test_ai_fallback_on_gemini_failure(self, mock_gemini_call):
        """
        Validate that the AI service gracefully falls back to mock engine if the Gemini API call raises an exception.
        """
        # Configure Gemini API key setting
        with self.settings(GEMINI_API_KEY="mock-api-key"):
            # Mock Gemini raising a connection or API error
            mock_gemini_call.side_effect = Exception("API quota exceeded or network timeout")
            
            # This should not raise an error, but successfully execute fallback
            result = StartupValidatorAI.analyze(self.idea)
            
            # Assert mock fallback was successfully called and returned valid data
            self.assertIsNotNone(result)
            self.assertEqual(result["score"], 82) # Should match the SaaS mock template score
            mock_gemini_call.assert_called_once()

    def test_ai_fallback_when_api_key_is_missing(self):
        """
        Verify the service directly uses Mock AI if GEMINI_API_KEY is not defined.
        """
        with self.settings(GEMINI_API_KEY=""):
            result = StartupValidatorAI.analyze(self.idea)
            self.assertIsNotNone(result)
            self.assertEqual(result["score"], 82)

    def test_pdf_report_compiles_successfully(self):
        """
        Validate that report generator can successfully compile report details into a PDF stream.
        """
        analysis_data = StartupValidatorAI._generate_mock_analysis(self.idea)
        
        analysis = StartupAnalysis.objects.create(
            startup_idea=self.idea,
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
            modification_suggestions=analysis_data.get('modification_suggestions', '')
        )
        
        pdf_bytes = PDFReportGenerator.generate(analysis)
        self.assertTrue(len(pdf_bytes) > 0)
        self.assertEqual(pdf_bytes[:4], b'%PDF') # Standard PDF header signature

    def test_full_user_flow_integration(self):
        """
        Simulate a complete user lifecycle: registration, logging in, 
        submitting an idea, viewing report detail, saving report, 
        verifying dashboard counts, and downloading report PDF.
        """
        from django.urls import reverse
        
        # 1. Access landing page
        response = self.client.get(reverse('core:landing'))
        self.assertEqual(response.status_code, 200)

        # 2. Register a new user
        reg_url = reverse('accounts:register')
        reg_data = {
            'username': 'newinnovator',
            'email': 'innovator@example.com',
            'password': 'securepassword789',
            'confirm_password': 'securepassword789'
        }
        response = self.client.post(reg_url, reg_data, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Welcome to StartupSphere AI")
        
        # 3. Submit a new startup idea
        submit_url = reverse('startup:submit')
        idea_data = {
            'name': 'SolTrack Solar',
            'industry': 'saas',
            'description': 'IoT tracking software for optimized solar panel efficiency angles.',
            'target_country': 'USA',
            'estimated_budget': 8000,
            'problem_statement': 'Residential solar panels lose 15% output due to fixed angles.',
            'target_audience': 'Residential solar installation companies.',
            'funding_requirement': 12000,
            'additional_notes': 'Recommend low power microcontrollers.'
        }
        response = self.client.post(submit_url, idea_data, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Analysis for target")
        self.assertContains(response, "SolTrack Solar")
        self.assertContains(response, "succeeded!")
        
        # We should be on the report detail page
        analysis = StartupAnalysis.objects.get(startup_idea__name='SolTrack Solar')
        self.assertRedirects(response, reverse('analysis:report_detail', args=[analysis.id]))
        
        # 4. Save/Bookmark the report
        toggle_url = reverse('reports:toggle_saved', args=[analysis.id])
        response = self.client.post(toggle_url, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Saved report for")
        self.assertContains(response, "SolTrack Solar")
        
        # 5. Verify the dashboard statistics & progression charts data
        dashboard_url = reverse('dashboard:index')
        response = self.client.get(dashboard_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "SolTrack Solar")
        self.assertEqual(response.context['total_ideas'], 1)
        self.assertEqual(response.context['total_reports'], 1)
        
        # 6. Download the generated PDF report
        download_url = reverse('reports:download_pdf', args=[analysis.id])
        response = self.client.get(download_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertTrue(response.content.startswith(b'%PDF'))
