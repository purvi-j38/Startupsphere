import json
import re
import logging
import time
from django.conf import settings
from analysis.nlp import StartupNLPEngine

logger = logging.getLogger(__name__)

# Fields Gemini is allowed to generate/enrich (strictly grounded in local NLP outputs).
# Local NLP ALWAYS owns: score, nlp_insights (spaCy, NLTK, scikit-learn, Gensim, YAKE, Sentence Transformers).
_GEMINI_ENRICHED_FIELDS = {
    "problem_analysis": str,
    "audience_analysis": str,
    "market_potential": dict,
    "competitor_analysis": list,
    "swot_analysis": dict,
    "revenue_model": str,
    "mvp_suggestions": str,
    "investment_requirement": str,
    "marketing_strategies": str,
    "business_names": list,
    "taglines": list,
    "future_scope": str,
    "risks_challenges": str,
    "tech_stack": dict,
    "investor_pitch": str,
    "elevator_pitch": str,
    "growth_roadmap": list,
    "validation_summary": str,
    "pitching_guide": str,
    "modification_suggestions": str,
}

# Transparent field-level provenance map recorded in nlp_insights
_FIELD_PROVENANCE = {
    "score": "NLP (weighted composite of all 6 libraries)",
    "nlp_insights": "NLP (spaCy, NLTK, scikit-learn, Gensim, YAKE, Sentence Transformers)",
    "problem_analysis": "Hybrid (Sentence Transformers similarity + NLTK VADER urgency + Gemini prose)",
    "audience_analysis": "Hybrid (spaCy noun chunks + Sentence Transformers fit + Gemini persona)",
    "market_potential": "Hybrid (NLP archetype/category/keywords + Gemini country-specific TAM/SAM/SOM)",
    "competitor_analysis": "Hybrid (Gemini real-world competitors + Sentence Transformers DB matches)",
    "swot_analysis": "Hybrid (Gemini bespoke SWOT grounded in NLP strengths/weaknesses/threats)",
    "revenue_model": "Hybrid (scikit-learn intent + Gemini pricing/unit economics)",
    "mvp_suggestions": "LLM (Gemini bespoke MVP steps tailored to product & budget)",
    "investment_requirement": "Hybrid (NLP budget/funding/score scaling + Gemini allocation breakdown)",
    "marketing_strategies": "Hybrid (YAKE extracted SEO keywords + Gemini GTM plan & KPIs)",
    "business_names": "LLM (Gemini brand suggestions; YAKE fallback)",
    "taglines": "LLM (Gemini taglines; YAKE fallback)",
    "future_scope": "LLM (Gemini scaling & expansion strategy)",
    "risks_challenges": "Hybrid (NLP quality/readability/risk score + Gemini country regulations)",
    "tech_stack": "LLM (Gemini architecture tailored to product & budget)",
    "investor_pitch": "Hybrid (NLP score/fit metrics + Gemini investor narrative)",
    "elevator_pitch": "LLM (Gemini punchy pitch)",
    "growth_roadmap": "LLM (Gemini 4-phase 12-month milestone roadmap)",
    "validation_summary": "Hybrid (locked NLP score & verdict + Gemini executive synthesis)",
    "pitching_guide": "LLM (Gemini country/sector VCs, accelerators & deck outline)",
    "modification_suggestions": "Hybrid (Sentence Transformers DB novelty check + Gemini pivot advice)",
}


class StartupValidatorAI:
    """
    Hybrid Startup Validation Engine:
    1. ALWAYS runs the local 6-library NLP engine FIRST (spaCy, NLTK, scikit-learn,
       Gensim, YAKE, Sentence Transformers) to produce deterministic scores, metrics,
       classifications, entities, sentiment, keywords, topics, and DB novelty checks.
    2. When USE_GEMINI_ENRICHMENT=True and GEMINI_API_KEY is configured, calls Gemini
       to generate ONLY the bespoke strategic/creative fields (real-world competitors,
       MVP steps, tech stack, SWOT, TAM/SAM/SOM, roadmap, country regulations, pitches),
       strictly grounded in the local NLP outputs.
    3. Never overwrites the local NLP viability score or nlp_insights diagnostics.
    """

    @staticmethod
    def analyze(startup_idea):
        """
        Executes NLP-first hybrid validation on a StartupIdea.
        Falls back cleanly to pure local NLP if Gemini is disabled or fails.
        """
        nlp_result = StartupNLPEngine.analyze(startup_idea)
        nlp_insights = nlp_result["nlp_insights"]

        use_gemini = getattr(settings, "USE_GEMINI_ENRICHMENT", True)
        api_key = getattr(settings, "GEMINI_API_KEY", "")
        model_name = getattr(settings, "GEMINI_MODEL", "gemini-3.5-flash-lite")

        # Skip Gemini call for obvious spam/junk submissions to save latency & API cost
        is_spam = nlp_insights.get("sklearn", {}).get("quality_label") != "valid"

        if use_gemini and api_key and not is_spam:
            try:
                gemini_data = StartupValidatorAI._call_gemini_api(
                    startup_idea, api_key, model_name, nlp_result
                )
                merged = StartupValidatorAI._merge_results(nlp_result, gemini_data, model_name)
                return merged
            except Exception as e:
                logger.warning(f"Gemini enrichment failed ({e}); returning local NLP result.")
                nlp_insights["execution_mode"] = "local_nlp_only_fallback"
                nlp_insights["gemini_error"] = str(e)[:200]
                return nlp_result

        if is_spam:
            nlp_insights["execution_mode"] = "local_nlp_only_spam_skipped"
        else:
            nlp_insights["execution_mode"] = "local_nlp_only"
        return nlp_result

    @staticmethod
    def _merge_results(nlp_result: dict, gemini_data: dict, model_name: str) -> dict:
        """
        Safely merges Gemini's validated fields on top of the local NLP baseline.
        Always preserves locked local NLP score, nlp_insights, and DB duplicate matches.
        """
        merged = dict(nlp_result)
        enriched_fields = []

        for field, expected_type in _GEMINI_ENRICHED_FIELDS.items():
            val = gemini_data.get(field)
            # Normalize list-of-strings into clean numbered/newline text when schema expects str
            if expected_type is str and isinstance(val, list) and val:
                if field == "mvp_suggestions":
                    val = "\n".join(
                        f"{i + 1}. {str(item).lstrip('0123456789.- ')}"
                        for i, item in enumerate(val)
                    )
                else:
                    val = "\n".join(str(item) for item in val)
            if isinstance(val, expected_type) and val:
                # Extra sanity check for dict/list structures expected by templates
                if field == "swot_analysis":
                    if all(isinstance(val.get(k), list) and val.get(k) for k in ("strengths", "weaknesses", "opportunities", "threats")):
                        merged[field] = val
                        enriched_fields.append(field)
                elif field == "market_potential":
                    if val.get("tam") and val.get("sam") and val.get("som"):
                        merged[field] = val
                        enriched_fields.append(field)
                elif field == "tech_stack":
                    if any(isinstance(v, list) and v for v in val.values()):
                        merged[field] = val
                        enriched_fields.append(field)
                elif field == "growth_roadmap":
                    if all(isinstance(p, dict) and p.get("phase") for p in val):
                        merged[field] = val
                        enriched_fields.append(field)
                elif field == "competitor_analysis":
                    if all(isinstance(c, dict) and c.get("name") for c in val):
                        # Preserve any real internal DB duplicate matches from Sentence Transformers
                        db_matches = nlp_result["nlp_insights"]["sentence_transformers"].get("similar_existing", [])
                        comps = list(val)
                        for m in db_matches[:2]:
                            comps.append({
                                "name": f"{m['name']} (Internal DB Similarity Match)",
                                "strength": f"Existing concept in {m['industry']}",
                                "weakness": f"{round(m['similarity'] * 100)}% semantic overlap detected by Sentence Transformers",
                                "differentiation": "Differentiate via narrower vertical niche, pricing model, or localized GTM.",
                            })
                        merged[field] = comps
                        enriched_fields.append(field)
                else:
                    merged[field] = val
                    enriched_fields.append(field)

        # Always keep deterministic local NLP score & insights locked
        merged["score"] = nlp_result["score"]
        ins = dict(nlp_result["nlp_insights"])
        ins["execution_mode"] = "hybrid_nlp_plus_gemini"
        ins["gemini_model"] = model_name
        ins["gemini_enriched_fields"] = enriched_fields
        ins["field_provenance"] = _FIELD_PROVENANCE
        merged["nlp_insights"] = ins
        return merged

    @staticmethod
    def _call_gemini_api(idea, api_key: str, model_name: str, nlp_baseline: dict) -> dict:
        """
        Fast Gemini call (max 2 attempts) returning structured JSON grounded in local NLP outputs.
        """
        from google import genai
        from google.genai import types

        timeout_ms = int(getattr(settings, "GEMINI_TIMEOUT_MS", 25000))
        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=timeout_ms),
        )
        prompt = StartupValidatorAI._build_prompt(idea, nlp_baseline)

        last_err = None
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.3,
                    ),
                )
                if not response or not response.text:
                    raise ValueError("Empty response received from Gemini")
                clean_text = StartupValidatorAI._clean_json_markdown(response.text)
                return json.loads(clean_text)
            except Exception as exc:
                last_err = exc
                if attempt == 0:
                    time.sleep(0.5)
        raise last_err

    @staticmethod
    def _build_prompt(idea, nlp_baseline: dict) -> str:
        ins = nlp_baseline.get("nlp_insights", {})
        sb = ins.get("score_breakdown", {})
        sk = ins.get("sklearn", {})
        nk = ins.get("nltk", {})
        sp = ins.get("spacy", {})
        yk = [k["keyword"] for k in ins.get("yake", {}).get("keywords", [])[:8]]
        ge = [t["label"] for t in ins.get("gensim", {}).get("topics", [])[:3]]
        st = ins.get("sentence_transformers", {})
        db_dups = st.get("similar_existing", [])
        entities = [f"{e['text']} ({e['label']})" for e in sp.get("entities", [])[:8]]
        aud_phrases = sp.get("audience_phrases", [])[:6]

        return f"""
You are a senior startup strategist, VC analyst, product manager, and technical architect.
Generate a sharp, accurate, non-generic business validation report in JSON ONLY.
Do NOT invent a different viability score — ground EVERY section in the real local NLP outputs below.

=== STARTUP SUBMISSION ===
Name: {idea.name}
Industry (user input): {idea.industry}
Target Country: {idea.target_country}
Estimated Budget: ${idea.estimated_budget:,}
Funding Required: ${idea.funding_requirement:,}
Description: {idea.description}
Problem Statement: {idea.problem_statement}
Target Audience: {idea.target_audience}
Additional Notes: {idea.additional_notes}

=== VERIFIED LOCAL NLP SIGNALS (DO NOT CONTRADICT) ===
- Locked Viability Score: {nlp_baseline.get('score')}/100
- Score Breakdown: Problem-Solution {sb.get('problem_solution_fit')}/25, Audience {sb.get('audience_alignment')}/20, Clarity {sb.get('clarity_quality')}/20, Domain {sb.get('domain_fit')}/20, Financial {sb.get('financial_feasibility')}/15
- Classified Archetype (Ensemble): {ins.get('matched_archetype', {}).get('label')} (confidence {ins.get('matched_archetype', {}).get('confidence')})
- Business Model Intent (scikit-learn): {sk.get('predicted_intent')} ({sk.get('intent_confidence')})
- Quality Check (scikit-learn): {sk.get('quality_label')} (valid probability {sk.get('valid_probability')})
- Semantic Problem-Solution Fit (Sentence Transformers): {round(st.get('problem_solution_sim', 0) * 100)}% ({st.get('problem_solution_label')})
- Semantic Audience-Solution Fit (Sentence Transformers): {round(st.get('audience_solution_sim', 0) * 100)}% ({st.get('audience_solution_label')})
- Problem Urgency (NLTK VADER): {nk.get('problem_urgency_label')} (compound {nk.get('problem_sentiment', {}).get('compound')})
- Readability (NLTK): {nk.get('word_count')} words, Flesch {nk.get('flesch_reading_ease')}, lexical diversity {nk.get('lexical_diversity')}
- Named Entities (spaCy NER): {entities}
- Target Audience Phrases (spaCy): {aud_phrases}
- Top Keywords (YAKE): {yk}
- Latent Topics (Gensim LDA): {ge}
- Similar Existing DB Startups (Sentence Transformers): {db_dups}

=== STRICT REQUIREMENTS ===
- Name REAL, accurate competitors operating in {idea.target_country} or globally for this exact niche (no generic placeholders).
- Tailor tech_stack specifically to this product type and ${idea.estimated_budget:,} budget.
- Tailor mvp_suggestions as concrete, numbered product-specific steps (not generic "build auth/DB" fluff).
- Tailor risks_challenges to real laws/regulations in {idea.target_country} for this industry, referencing the NLP score ({nlp_baseline.get('score')}/100).
- Tailor pitching_guide to real VCs, angel syndicates, or accelerators relevant to {idea.target_country} and this sector.
- Incorporate the YAKE keywords naturally into marketing_strategies.
- If Similar Existing DB Startups is non-empty, address differentiation specifically in modification_suggestions.
- Return ONLY valid JSON matching this exact schema (no markdown fences, no commentary):

{{
  "problem_analysis": "<concise, sharp problem-solution fit narrative referencing NLP fit & urgency>",
  "audience_analysis": "<specific buyer personas, demographics, and channels tailored to target_country>",
  "market_potential": {{
    "tam": "<realistic TAM with USD estimate>",
    "sam": "<realistic SAM for target_country/segment>",
    "som": "<realistic 3-year obtainable SOM>",
    "growth_rate": "<realistic CAGR>",
    "segmentation": ["<segment 1>", "<segment 2>", "<segment 3>"],
    "narrative": "<country-specific market trends and opportunity analysis>"
  }},
  "competitor_analysis": [
    {{
      "name": "<real competitor name>",
      "strength": "<specific strength>",
      "weakness": "<specific weakness>",
      "differentiation": "<how {idea.name} wins against them>"
    }}
  ],
  "swot_analysis": {{
    "strengths": ["<4 specific strengths>"],
    "weaknesses": ["<4 specific weaknesses>"],
    "opportunities": ["<4 specific opportunities>"],
    "threats": ["<4 specific threats>"]
  }},
  "revenue_model": "<tailored pricing tiers, monetization model, and realistic CAC/LTV/margin estimates>",
  "mvp_suggestions": "<5 concrete, numbered product-specific MVP steps>",
  "investment_requirement": "<realistic 3-year projections scaled to budget ${idea.estimated_budget:,} & funding ${idea.funding_requirement:,} + % allocation>",
  "marketing_strategies": "<specific GTM channels, SEO strategy using YAKE keywords, and 4-5 KPIs>",
  "business_names": ["<5 sharp brandable alternatives>"],
  "taglines": ["<5 crisp taglines>"],
  "future_scope": "<12-36 month scaling & adjacent vertical expansion>",
  "risks_challenges": "<success probability %, risk score /10, real {idea.target_country} regulations, operational hazards>",
  "tech_stack": {{
    "frontend": ["<specific tech>"],
    "backend": ["<specific tech>"],
    "database": ["<specific tech>"],
    "deployment": ["<specific tech>"]
  }},
  "investor_pitch": "<compelling 2-paragraph equity pitch grounded in NLP metrics>",
  "elevator_pitch": "<punchy 1-2 sentence pitch>",
  "growth_roadmap": [
    {{"phase": "Phase 1 - Product Development & Pre-launch (Months 1-3)", "milestones": ["<m1>", "<m2>"]}},
    {{"phase": "Phase 2 - Pilot Launch & User Acquisition (Months 4-6)", "milestones": ["<m1>", "<m2>"]}},
    {{"phase": "Phase 3 - Optimization & Brand Expansion (Months 7-9)", "milestones": ["<m1>", "<m2>"]}},
    {{"phase": "Phase 4 - Scalability & Monetization (Months 10-12)", "milestones": ["<m1>", "<m2>"]}}
  ],
  "validation_summary": "<executive summary citing the exact NLP score {nlp_baseline.get('score')}/100 and clear Go / Conditional Go / Pivot verdict>",
  "pitching_guide": "<real target VCs/accelerators for {idea.target_country} + concise 10-slide deck plan>",
  "modification_suggestions": "<actionable pivot & differentiation ideas>"
}}
"""

    @staticmethod
    def _clean_json_markdown(text: str) -> str:
        """Removes markdown code fences wrapping a JSON response."""
        text = text.strip()
        match = re.search(r"^\s*```(?:json)?(.*?)(?:```)?\s*$", text, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return text
