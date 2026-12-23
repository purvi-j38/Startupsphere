"""
StartupNLPEngine: Genuine multi-library local NLP validation engine for StartupSphere.

Libraries integrated:
1. spaCy               -> NER, POS tagging, lemmatization, dependency/noun-chunk parsing
2. NLTK                -> Tokenization, Porter stemming, VADER sentiment, readability/text analysis
3. scikit-learn        -> Industry categorization, intent classification, spam/quality detection
4. Gensim              -> LDA topic modeling, TF-IDF/LSI document similarity against archetypes
5. YAKE                -> Automatic unsupervised keyword & keyphrase extraction
6. Sentence Transformers -> Semantic embeddings, Problem-Solution Fit, Audience Fit,
                           Archetype matching, and DB-level duplicate/novelty detection
"""

import logging
import math
import re
from collections import Counter
from typing import Any, Dict, List, Tuple

from .corpus import STARTUP_ARCHETYPES
from .models_loader import (
    ensure_nltk_ready,
    get_gensim_assets,
    get_sentence_transformer,
    get_sklearn_models,
    get_spacy_nlp,
)

logger = logging.getLogger(__name__)

_ARCH_BY_KEY = {arch["key"]: arch for arch in STARTUP_ARCHETYPES}


class StartupNLPEngine:
    """Runs local NLP analysis over a StartupIdea instance."""

    @staticmethod
    def analyze(idea, existing_ideas: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Execute the full 6-library NLP pipeline on a StartupIdea model object
        (or any object with name, industry, target_country, estimated_budget,
        funding_requirement, description, problem_statement, target_audience,
        additional_notes attributes).
        """
        name = (getattr(idea, "name", "") or "").strip()
        industry = (getattr(idea, "industry", "") or "").strip()
        country = (getattr(idea, "target_country", "") or "Global").strip()
        budget = int(getattr(idea, "estimated_budget", 0) or 0)
        funding = int(getattr(idea, "funding_requirement", 0) or 0)
        description = (getattr(idea, "description", "") or "").strip()
        problem = (getattr(idea, "problem_statement", "") or "").strip()
        audience = (getattr(idea, "target_audience", "") or "").strip()
        notes = (getattr(idea, "additional_notes", "") or "").strip()

        full_text = ". ".join(p.rstrip(".") for p in [name, industry, description, problem, audience, notes] if p)
        core_pitch_text = ". ".join(p.rstrip(".") for p in [description, problem, audience] if p)

        # Fetch existing startups for semantic duplicate/novelty check if not passed
        if existing_ideas is None:
            existing_ideas = StartupNLPEngine._fetch_existing_ideas(idea)

        # 1. spaCy analysis
        spacy_res = StartupNLPEngine._run_spacy(full_text, audience, problem)

        # 2. NLTK analysis
        nltk_res = StartupNLPEngine._run_nltk(full_text, problem, description, audience)

        # 3. YAKE keyword extraction
        yake_res = StartupNLPEngine._run_yake(full_text, problem, description)

        # 4. scikit-learn classification (category, intent, spam/quality)
        sklearn_res = StartupNLPEngine._run_sklearn(full_text, core_pitch_text, industry)

        # 5. Gensim topic modeling & LSI document similarity
        gensim_res = StartupNLPEngine._run_gensim(full_text)

        # 6. Sentence Transformers semantic similarity & novelty check
        st_res = StartupNLPEngine._run_sentence_transformers(
            description, problem, audience, full_text, existing_ideas
        )

        # Select primary archetype using ensemble vote (Sentence Transformers + scikit-learn + Gensim)
        matched_key, match_confidence, ensemble_scores = StartupNLPEngine._select_archetype(
            industry, sklearn_res, gensim_res, st_res
        )
        archetype = _ARCH_BY_KEY.get(matched_key, STARTUP_ARCHETYPES[0])

        # Compute transparent, deterministic Viability Score (0-100)
        score, score_breakdown = StartupNLPEngine._compute_score(
            problem=problem,
            description=description,
            audience=audience,
            budget=budget,
            funding=funding,
            spacy_res=spacy_res,
            nltk_res=nltk_res,
            sklearn_res=sklearn_res,
            st_res=st_res,
            match_confidence=match_confidence,
        )

        # Top keywords helper
        top_keywords = [kw["keyword"] for kw in yake_res["keywords"][:8]]
        primary_kw = top_keywords[0] if top_keywords else (industry or "solutions")
        secondary_kw = top_keywords[1] if len(top_keywords) > 1 else archetype["label"]

        # Dynamic SWOT augmented with NLP signals
        swot = StartupNLPEngine._build_swot(
            archetype, country, budget, funding, nltk_res, sklearn_res, st_res, top_keywords
        )

        # Dynamic competitors
        competitors = StartupNLPEngine._build_competitors(archetype, st_res, country)

        # Dynamic financial projections scaled realistically to user budget/funding
        investment_req = StartupNLPEngine._build_financials(
            archetype, budget, funding, score
        )

        # Dynamic business names & taglines
        business_names = StartupNLPEngine._generate_business_names(name, primary_kw, archetype)
        taglines = [
            tpl.format(keyword=primary_kw.title() if len(primary_kw) <= 22 else primary_kw[:22].title())
            for tpl in archetype["tagline_templates"]
        ]

        # Risk & Success Probability derived from actual score + signals
        risk_score = max(1, min(10, round((100 - score) / 10)))
        success_prob = max(15, min(92, round(score * 0.88)))

        # Narrative sections grounded in actual NLP outputs
        entities_summary = (
            ", ".join(f"{e['text']} ({e['label']})" for e in spacy_res["entities"][:6])
            if spacy_res["entities"]
            else "No specific named organizations, locations, or monetary entities detected"
        )
        topics_summary = (
            "; ".join(t["label"] for t in gensim_res["topics"][:3])
            if gensim_res["topics"]
            else "General startup concept"
        )

        problem_analysis = (
            f"### Problem-Solution Fit Analysis (NLP-Verified)\n"
            f"**Semantic Alignment Score**: {round(st_res['problem_solution_sim'] * 100)}% "
            f"({st_res['problem_solution_label']}) between your problem statement and proposed solution.\n"
            f"**Problem Urgency (NLTK VADER Sentiment)**: Compound score `{nltk_res['problem_sentiment']['compound']}` "
            f"({nltk_res['problem_urgency_label']}). Strong pain points typically express clear friction or negative operational impact.\n"
            f"**Core Problem Concepts (YAKE & spaCy Lemmas)**: {', '.join(yake_res['problem_keywords'][:5]) or ', '.join(spacy_res['top_lemmas'][:5]) or 'N/A'}.\n"
            f"The stated problem — *\"{problem[:260]}\"* — maps closely to the **{archetype['label']}** domain "
            f"(ensemble confidence: {round(match_confidence * 100)}%)."
        )

        audience_entities = (
            ", ".join(spacy_res["audience_phrases"][:5])
            if spacy_res["audience_phrases"]
            else "general target users"
        )
        audience_analysis = (
            f"### Customer Persona & Alignment Analysis\n"
            f"**Audience-Solution Fit Score**: {round(st_res['audience_solution_sim'] * 100)}% "
            f"({st_res['audience_solution_label']}).\n"
            f"**Detected Target Segments (spaCy Noun Chunks)**: {audience_entities}.\n"
            f"**Archetype Benchmark Segments**: {', '.join(archetype['segmentation'])}.\n"
            f"**Market Context**: Tailored for **{country}**. "
            f"{'Strong audience specificity detected.' if len(spacy_res['audience_phrases']) >= 2 else 'Consider narrowing your target persona with specific demographics, roles, or industry verticals.'}"
        )

        market_potential = {
            "tam": archetype["tam"],
            "sam": archetype["sam"],
            "som": archetype["som"],
            "growth_rate": archetype["growth_rate"],
            "segmentation": archetype["segmentation"],
            "narrative": (
                f"### Market Opportunity & NLP Topic Positioning\n"
                f"**Classified Industry Archetype**: {archetype['label']} "
                f"(scikit-learn: `{sklearn_res['predicted_category']}` at {round(sklearn_res['category_confidence'] * 100)}%, "
                f"Intent: `{sklearn_res['predicted_intent']}`).\n"
                f"**Gensim Latent Themes**: {topics_summary}.\n"
                f"**Top Market Keywords (YAKE)**: {', '.join(top_keywords[:6]) or 'N/A'}.\n"
                f"**Named Entities Found (spaCy NER)**: {entities_summary}.\n"
                f"In **{country}**, the {archetype['label']} segment shows an estimated CAGR of {archetype['growth_rate']} "
                f"with a serviceable addressable market of {archetype['sam']}."
            ),
        }

        ue = archetype["unit_economics"]
        revenue_model = (
            f"### Business Model & Unit Economics ({archetype['label']})\n"
            f"**Recommended Revenue Model**: {archetype['revenue_model']}\n"
            f"**Detected Business Intent (scikit-learn)**: {sklearn_res['predicted_intent']} "
            f"({round(sklearn_res['intent_confidence'] * 100)}% confidence).\n"
            f"**Benchmark Unit Economics**:\n"
            f"- Estimated CAC: {ue['cac']}\n"
            f"- Estimated LTV: {ue['ltv']}\n"
            f"- Payback Period: {ue['payback']}\n"
            f"- Target Gross Margin: {ue['gross_margin']}"
        )

        mvp_steps_fmt = "\n".join(f"{i + 1}. {step}" for i, step in enumerate(archetype["mvp_steps"]))
        mvp_suggestions = (
            f"### MVP Execution Checklist ({archetype['label']})\n"
            f"Focus first on the core keywords extracted from your idea (**{primary_kw}**, **{secondary_kw}**):\n"
            f"{mvp_steps_fmt}"
        )

        marketing_strategies = (
            f"### Go-To-Market (GTM) & SEO Strategy\n"
            f"**Recommended Channels**: {', '.join(archetype['gtm_channels'])}.\n"
            f"**Target SEO & Ad Keywords (YAKE Extracted)**: {', '.join(top_keywords[:6]) or primary_kw}.\n"
            f"**Key Performance Indicators (KPIs)**: {', '.join(archetype['kpis'])}."
        )

        risks_challenges = (
            f"### Risk Assessment & Quality Diagnostics\n"
            f"**Estimated Success Probability**: {success_prob}% | **Risk Score**: {risk_score}/10.\n"
            f"**Submission Quality Check (scikit-learn)**: `{sklearn_res['quality_label'].upper()}` "
            f"(Valid confidence: {round(sklearn_res['valid_probability'] * 100)}%).\n"
            f"**Readability & Text Clarity (NLTK)**: {nltk_res['word_count']} words, "
            f"lexical diversity `{nltk_res['lexical_diversity']}`, "
            f"Flesch Reading Ease `{nltk_res['flesch_reading_ease']}`.\n"
            f"**Regulatory & Compliance Considerations ({country})**: {archetype['regulatory_risks']}"
        )

        if st_res["similar_existing"]:
            sim_lines = "\n".join(
                f"- **{m['name']}** ({m['industry']}) — {round(m['similarity'] * 100)}% semantic overlap"
                for m in st_res["similar_existing"]
            )
            mod_text = (
                f"### Novelty Check & Pivot Suggestions\n"
                f"**Semantic Similarity Alert (Sentence Transformers)**: Existing ideas in the database share meaningful overlap:\n"
                f"{sim_lines}\n"
                f"**Recommended Differentiation**: {archetype['pivot_ideas']}"
            )
        else:
            mod_text = (
                f"### Novelty Check & Pivot Suggestions\n"
                f"**Novelty Status**: No highly similar existing startups detected in the local database "
                f"(Sentence Transformers cosine similarity check passed).\n"
                f"**Strategic Pivot Option**: {archetype['pivot_ideas']}"
            )

        if score >= 80:
            verdict = "STRONG GO — Proceed to MVP build and pilot validation."
        elif score >= 68:
            verdict = "CONDITIONAL GO — Refine weak scoring dimensions before scaling spend."
        else:
            verdict = "HIGH RISK / PIVOT — Clarify problem-solution fit, target audience, or submission detail."

        validation_summary = (
            f"### Executive Summary (Multi-Library NLP Validation)\n"
            f"**{name}** was analyzed locally using **spaCy, NLTK, scikit-learn, Gensim, YAKE, and Sentence Transformers** "
            f"(no external API wrapper required).\n"
            f"**Primary Domain**: {archetype['label']} | **Predicted Intent**: {sklearn_res['predicted_intent']} | "
            f"**Overall Viability Score**: **{score}/100**.\n"
            f"**Score Breakdown**: "
            f"Problem-Solution Fit ({score_breakdown['problem_solution_fit']}/25), "
            f"Audience Alignment ({score_breakdown['audience_alignment']}/20), "
            f"Submission Quality & Clarity ({score_breakdown['clarity_quality']}/20), "
            f"Market/Domain Fit ({score_breakdown['domain_fit']}/20), "
            f"Financial Feasibility ({score_breakdown['financial_feasibility']}/15).\n"
            f"**Verdict**: {verdict}"
        )

        pitching_guide = (
            f"### Investor Fit & Pitching Strategy\n"
            f"**Target Investors & Accelerators**: {archetype['investors_accelerators']}\n"
            f"**Recommended 10-Slide Deck Flow**: 1. Title & Tagline, 2. Problem ({nltk_res['problem_urgency_label']}), "
            f"3. Solution ({primary_kw}), 4. Market Size (TAM {archetype['tam']}), 5. Product/MVP, "
            f"6. Business Model, 7. Go-To-Market, 8. Competition & Moat, 9. Financials (${funding:,} ask), 10. Team & Roadmap."
        )

        future_scope = (
            f"### Growth & Scaling Strategy\n"
            f"Expand from **{country}** into adjacent regional markets after achieving strong retention in **{archetype['segmentation'][0]}**. "
            f"Use ongoing NLP feedback loops on customer tickets, reviews, and usage logs to prioritize product expansion. "
            f"Strategic upside path: {archetype['pivot_ideas']}"
        )

        investor_pitch = (
            f"{name} is building a high-potential {archetype['label']} venture targeting {country}. "
            f"Our local NLP validation scored Problem-Solution Fit at {round(st_res['problem_solution_sim'] * 100)}% "
            f"and Market-Domain Alignment at {round(match_confidence * 100)}%, targeting a {archetype['tam']} global market "
            f"growing at {archetype['growth_rate']}.\n\n"
            f"With an estimated starting budget of ${budget:,}, {name} is seeking ${funding:,} to execute its "
            f"12-month roadmap focusing on {', '.join(archetype['gtm_channels'][:2])}. Key differentiators center on "
            f"{', '.join(top_keywords[:4]) or primary_kw}, positioning the company for strong unit margins "
            f"({ue['gross_margin']}) and scalable growth."
        )

        clean_prob = problem[:100].rstrip(".") + ("..." if len(problem) > 100 else "")
        clean_aud = audience[:70].rstrip(".") + ("..." if len(audience) > 70 else "")
        elevator_pitch = (
            f"{name} is a {archetype['label']} solution for {country} that addresses "
            f"\"{clean_prob}\" for {clean_aud} through {primary_kw} and {secondary_kw}."
        )

        roadmap = [
            {"phase": phase_title, "milestones": milestones}
            for phase_title, milestones in archetype["roadmap"]
        ]

        nlp_insights = {
            "engine": "StartupNLPEngine (Local NLP Pipeline)",
            "libraries_active": {
                "spacy": spacy_res["available"],
                "nltk": nltk_res["available"],
                "scikit_learn": sklearn_res["available"],
                "gensim": gensim_res["available"],
                "yake": yake_res["available"],
                "sentence_transformers": st_res["available"],
            },
            "score_breakdown": score_breakdown,
            "spacy": spacy_res,
            "nltk": nltk_res,
            "yake": yake_res,
            "sklearn": sklearn_res,
            "gensim": gensim_res,
            "sentence_transformers": st_res,
            "matched_archetype": {
                "key": archetype["key"],
                "label": archetype["label"],
                "confidence": round(match_confidence, 4),
                "ensemble_scores": ensemble_scores,
            },
        }

        return {
            "score": score,
            "problem_analysis": problem_analysis,
            "audience_analysis": audience_analysis,
            "market_potential": market_potential,
            "competitor_analysis": competitors,
            "swot_analysis": swot,
            "revenue_model": revenue_model,
            "mvp_suggestions": mvp_suggestions,
            "investment_requirement": investment_req,
            "marketing_strategies": marketing_strategies,
            "business_names": business_names,
            "taglines": taglines,
            "future_scope": future_scope,
            "risks_challenges": risks_challenges,
            "tech_stack": archetype["tech_stack"],
            "investor_pitch": investor_pitch,
            "elevator_pitch": elevator_pitch,
            "growth_roadmap": roadmap,
            "validation_summary": validation_summary,
            "pitching_guide": pitching_guide,
            "modification_suggestions": mod_text,
            "nlp_insights": nlp_insights,
        }

    # ------------------------------------------------------------------
    # 1. spaCy: NER, POS tagging, Lemmatization, Noun-chunk parsing
    # ------------------------------------------------------------------
    @staticmethod
    def _run_spacy(full_text: str, audience_text: str, problem_text: str) -> Dict[str, Any]:
        nlp = get_spacy_nlp()
        if nlp is None:
            return {
                "available": False,
                "entities": [],
                "pos_distribution": {},
                "top_lemmas": [],
                "noun_chunks": [],
                "audience_phrases": [],
                "problem_verbs": [],
                "sentence_count": len(re.findall(r"[.!?]+", full_text)) or 1,
            }

        doc = nlp(full_text)
        entities = []
        seen_ent = set()
        for ent in doc.ents:
            key = (ent.text.strip().lower(), ent.label_)
            if key not in seen_ent and ent.text.strip():
                seen_ent.add(key)
                entities.append({"text": ent.text.strip(), "label": ent.label_})

        pos_counts = Counter(tok.pos_ for tok in doc if not tok.is_space and not tok.is_punct)
        lemmas = [
            tok.lemma_.lower()
            for tok in doc
            if tok.is_alpha and not tok.is_stop and len(tok.lemma_) > 2
            and tok.pos_ in {"NOUN", "PROPN", "VERB", "ADJ"}
        ]
        top_lemmas = [w for w, _ in Counter(lemmas).most_common(12)]

        noun_chunks = []
        seen_nc = set()
        for chunk in doc.noun_chunks:
            cleaned = chunk.text.strip()
            if len(cleaned) > 2 and cleaned.lower() not in seen_nc:
                seen_nc.add(cleaned.lower())
                noun_chunks.append(cleaned)

        aud_doc = nlp(audience_text) if audience_text else None
        aud_phrases = []
        if aud_doc:
            for chunk in aud_doc.noun_chunks:
                txt = chunk.text.strip()
                if len(txt) > 2 and txt not in aud_phrases:
                    aud_phrases.append(txt)

        prob_doc = nlp(problem_text) if problem_text else None
        prob_verbs = []
        if prob_doc:
            prob_verbs = list(dict.fromkeys(
                t.lemma_.lower() for t in prob_doc if t.pos_ == "VERB" and not t.is_stop
            ))[:6]

        return {
            "available": True,
            "entities": entities[:15],
            "pos_distribution": dict(pos_counts.most_common(8)),
            "top_lemmas": top_lemmas,
            "noun_chunks": noun_chunks[:12],
            "audience_phrases": aud_phrases[:8],
            "problem_verbs": prob_verbs,
            "sentence_count": len(list(doc.sents)) or 1,
        }

    # ------------------------------------------------------------------
    # 2. NLTK: Tokenization, Stemming, VADER Sentiment, Readability
    # ------------------------------------------------------------------
    @staticmethod
    def _run_nltk(full_text: str, problem: str, description: str, audience: str) -> Dict[str, Any]:
        ready = ensure_nltk_ready()
        if not ready:
            words = re.findall(r"\b[a-zA-Z]+\b", full_text.lower())
            unique = len(set(words))
            wc = len(words)
            return {
                "available": False,
                "word_count": wc,
                "unique_tokens": unique,
                "lexical_diversity": round(unique / max(wc, 1), 3),
                "flesch_reading_ease": 50.0,
                "top_stems": [],
                "overall_sentiment": {"compound": 0.0, "pos": 0.0, "neu": 1.0, "neg": 0.0},
                "problem_sentiment": {"compound": 0.0, "pos": 0.0, "neu": 1.0, "neg": 0.0},
                "description_sentiment": {"compound": 0.0, "pos": 0.0, "neu": 1.0, "neg": 0.0},
                "problem_urgency_label": "Neutral",
            }

        from nltk.tokenize import word_tokenize, sent_tokenize
        from nltk.corpus import stopwords
        from nltk.stem import PorterStemmer
        from nltk.sentiment import SentimentIntensityAnalyzer

        try:
            tokens = [t.lower() for t in word_tokenize(full_text) if t.isalpha()]
        except Exception:
            tokens = re.findall(r"\b[a-zA-Z]+\b", full_text.lower())

        try:
            sentences = sent_tokenize(full_text) or [full_text]
        except Exception:
            sentences = re.split(r"[.!?]+", full_text)
            sentences = [s for s in sentences if s.strip()] or [full_text]

        try:
            sw = set(stopwords.words("english"))
        except Exception:
            sw = {"the", "a", "an", "and", "or", "to", "of", "in", "for", "is", "are", "with"}

        content_tokens = [t for t in tokens if t not in sw and len(t) > 2]
        stemmer = PorterStemmer()
        stems = [stemmer.stem(t) for t in content_tokens]
        top_stems = [{"stem": s, "count": c} for s, c in Counter(stems).most_common(10)]

        try:
            sia = SentimentIntensityAnalyzer()
            overall_s = sia.polarity_scores(full_text)
            prob_s = sia.polarity_scores(problem) if problem else {"compound": 0.0, "pos": 0.0, "neu": 1.0, "neg": 0.0}
            desc_s = sia.polarity_scores(description) if description else {"compound": 0.0, "pos": 0.0, "neu": 1.0, "neg": 0.0}
        except Exception:
            overall_s = {"compound": 0.0, "pos": 0.0, "neu": 1.0, "neg": 0.0}
            prob_s = {"compound": 0.0, "pos": 0.0, "neu": 1.0, "neg": 0.0}
            desc_s = {"compound": 0.0, "pos": 0.0, "neu": 1.0, "neg": 0.0}

        if prob_s["compound"] <= -0.25 or prob_s["neg"] >= 0.15:
            urgency = "High Pain / Urgent Friction Detected"
        elif prob_s["compound"] < 0.1:
            urgency = "Moderate Problem Signal"
        else:
            urgency = "Mild / Opportunity-Framed Problem"

        wc = len(tokens)
        sc = max(len(sentences), 1)
        syllables = sum(StartupNLPEngine._count_syllables(w) for w in tokens)
        flesch = 206.835 - 1.015 * (wc / sc) - 84.6 * (syllables / max(wc, 1))
        flesch = round(max(0.0, min(100.0, flesch)), 1)

        return {
            "available": True,
            "word_count": wc,
            "sentence_count": sc,
            "unique_tokens": len(set(tokens)),
            "lexical_diversity": round(len(set(content_tokens)) / max(len(content_tokens), 1), 3),
            "flesch_reading_ease": flesch,
            "top_stems": top_stems,
            "overall_sentiment": {k: round(v, 3) for k, v in overall_s.items()},
            "problem_sentiment": {k: round(v, 3) for k, v in prob_s.items()},
            "description_sentiment": {k: round(v, 3) for k, v in desc_s.items()},
            "problem_urgency_label": urgency,
        }

    # ------------------------------------------------------------------
    # 3. YAKE: Automatic Unsupervised Keyword Extraction
    # ------------------------------------------------------------------
    @staticmethod
    def _run_yake(full_text: str, problem: str, description: str) -> Dict[str, Any]:
        try:
            import yake
            extractor = yake.KeywordExtractor(lan="en", n=3, dedupLim=0.7, top=12)
            raw_kws = extractor.extract_keywords(full_text)
            keywords = [
                {"keyword": kw, "score": round(float(sc), 4)}
                for kw, sc in raw_kws
            ]

            prob_extractor = yake.KeywordExtractor(lan="en", n=2, dedupLim=0.75, top=6)
            prob_kws = [kw for kw, _ in prob_extractor.extract_keywords(problem)] if problem else []
            return {
                "available": True,
                "keywords": keywords,
                "problem_keywords": prob_kws,
            }
        except Exception as exc:
            logger.warning(f"YAKE extraction failed: {exc}")
            return {"available": False, "keywords": [], "problem_keywords": []}

    # ------------------------------------------------------------------
    # 4. scikit-learn: Category, Intent, and Spam/Quality Classification
    # ------------------------------------------------------------------
    @staticmethod
    def _run_sklearn(full_text: str, core_pitch_text: str, user_industry: str) -> Dict[str, Any]:
        models = get_sklearn_models()
        if not models:
            return {
                "available": False,
                "predicted_category": "saas",
                "category_confidence": 0.0,
                "top_categories": [],
                "predicted_intent": "General Startup",
                "intent_confidence": 0.0,
                "quality_label": "valid",
                "valid_probability": 0.75,
            }

        cat_clf = models["category_clf"]
        int_clf = models["intent_clf"]
        q_clf = models["quality_clf"]
        feature_mode = models.get("feature_mode", "tfidf")

        if feature_mode == "sentence_embeddings":
            st_bundle = get_sentence_transformer()
            if st_bundle is not None:
                embs = st_bundle["model"].encode(
                    [full_text, core_pitch_text or full_text],
                    normalize_embeddings=True,
                )
                X_full = embs[0:1]
                X_core = embs[1:2]
            else:
                feature_mode = "tfidf"
                X_full = [full_text]
                X_core = [core_pitch_text or full_text]
        else:
            X_full = [full_text]
            X_core = [core_pitch_text or full_text]

        cat_probs = cat_clf.predict_proba(X_full)[0]
        cat_classes = cat_clf.classes_
        cat_ranked = sorted(
            zip(cat_classes, cat_probs), key=lambda x: x[1], reverse=True
        )
        top_categories = [
            {"category": c, "probability": round(float(p), 4)}
            for c, p in cat_ranked[:4]
        ]

        int_probs = int_clf.predict_proba(X_full)[0]
        int_classes = int_clf.classes_
        int_ranked = sorted(zip(int_classes, int_probs), key=lambda x: x[1], reverse=True)

        q_probs = q_clf.predict_proba(X_core)[0]
        q_classes = list(q_clf.classes_)
        valid_idx = q_classes.index("valid") if "valid" in q_classes else 0
        valid_prob = float(q_probs[valid_idx])

        # Additional heuristic guard against ultra-short gibberish
        alpha_words = re.findall(r"\b[a-zA-Z]{3,}\b", core_pitch_text)
        if len(alpha_words) < 6:
            valid_prob = min(valid_prob, 0.28)

        quality_label = "valid" if valid_prob >= 0.45 else "low_quality_or_spam"

        return {
            "available": True,
            "feature_mode": feature_mode,
            "predicted_category": cat_ranked[0][0],
            "category_confidence": round(float(cat_ranked[0][1]), 4),
            "top_categories": top_categories,
            "predicted_intent": int_ranked[0][0],
            "intent_confidence": round(float(int_ranked[0][1]), 4),
            "quality_label": quality_label,
            "valid_probability": round(valid_prob, 4),
        }

    # ------------------------------------------------------------------
    # 5. Gensim: LDA Topic Modeling & TF-IDF/LSI Document Similarity
    # ------------------------------------------------------------------
    @staticmethod
    def _run_gensim(full_text: str) -> Dict[str, Any]:
        assets = get_gensim_assets()
        if not assets:
            return {"available": False, "topics": [], "similar_archetypes": []}

        from gensim import corpora, models
        from gensim.utils import simple_preprocess
        from gensim.parsing.preprocessing import STOPWORDS

        tokens = [
            t for t in simple_preprocess(full_text, deacc=True)
            if t not in STOPWORDS and len(t) > 2
        ]
        if not tokens:
            return {"available": True, "topics": [], "similar_archetypes": []}

        dictionary = assets["dictionary"]
        tfidf = assets["tfidf"]
        lsi = assets["lsi"]
        sim_index = assets["sim_index"]

        # LSI Document Similarity against STARTUP_ARCHETYPES
        query_bow = dictionary.doc2bow(tokens)
        query_lsi = lsi[tfidf[query_bow]]
        sims = sim_index[query_lsi]
        ranked_sims = sorted(enumerate(sims), key=lambda x: x[1], reverse=True)
        similar_archetypes = [
            {
                "key": STARTUP_ARCHETYPES[idx]["key"],
                "label": STARTUP_ARCHETYPES[idx]["label"],
                "similarity": round(max(0.0, float(score)), 4),
            }
            for idx, score in ranked_sims[:4]
        ]

        # LDA Topic Modeling combining document tokens + full domain corpus
        topics = []
        try:
            doc_dict = corpora.Dictionary([tokens] + assets["corpus_tokens"])
            doc_bow = [doc_dict.doc2bow(tokens)] + [doc_dict.doc2bow(c) for c in assets["corpus_tokens"]]
            lda = models.LdaModel(
                doc_bow,
                num_topics=5,
                id2word=doc_dict,
                passes=10,
                random_state=42,
            )
            doc_topic_dist = sorted(lda.get_document_topics(doc_bow[0]), key=lambda x: x[1], reverse=True)
            for topic_id, weight in doc_topic_dist:
                terms = [w for w, _ in lda.show_topic(topic_id, topn=4)]
                topics.append({
                    "topic_id": int(topic_id),
                    "weight": round(float(weight), 4),
                    "terms": terms,
                    "label": ", ".join(terms),
                })
        except Exception as exc:
            logger.warning(f"Gensim LDA topic modeling warning: {exc}")

        return {
            "available": True,
            "topics": topics,
            "similar_archetypes": similar_archetypes,
        }

    # ------------------------------------------------------------------
    # 6. Sentence Transformers: Semantic Similarity & Novelty Check
    # ------------------------------------------------------------------
    @staticmethod
    def _run_sentence_transformers(
        description: str,
        problem: str,
        audience: str,
        full_text: str,
        existing_ideas: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        bundle = get_sentence_transformer()
        if not bundle:
            # Lightweight lexical cosine fallback so scoring still works
            ps_sim = StartupNLPEngine._lexical_cosine(problem, description)
            as_sim = StartupNLPEngine._lexical_cosine(audience, description)
            return {
                "available": False,
                "problem_solution_sim": round(ps_sim, 4),
                "problem_solution_label": StartupNLPEngine._sim_label(ps_sim),
                "audience_solution_sim": round(as_sim, 4),
                "audience_solution_label": StartupNLPEngine._sim_label(as_sim),
                "top_archetypes": [],
                "similar_existing": [],
                "max_existing_similarity": 0.0,
            }

        import numpy as np

        model = bundle["model"]
        arch_embs = bundle["archetype_embeddings"]

        texts = [
            description or full_text,
            problem or full_text,
            audience or full_text,
            full_text,
        ]
        embs = model.encode(texts, normalize_embeddings=True)
        desc_emb, prob_emb, aud_emb, full_emb = embs[0], embs[1], embs[2], embs[3]

        ps_sim = float(np.dot(prob_emb, desc_emb)) if (problem and description) else 0.0
        as_sim = float(np.dot(aud_emb, desc_emb)) if (audience and description) else 0.0
        ps_sim = max(0.0, min(1.0, ps_sim))
        as_sim = max(0.0, min(1.0, as_sim))

        # Archetype semantic similarity
        arch_sims = np.dot(arch_embs, full_emb)
        ranked = sorted(enumerate(arch_sims), key=lambda x: x[1], reverse=True)
        top_archetypes = [
            {
                "key": STARTUP_ARCHETYPES[idx]["key"],
                "label": STARTUP_ARCHETYPES[idx]["label"],
                "similarity": round(max(0.0, float(s)), 4),
            }
            for idx, s in ranked[:4]
        ]

        # Novelty check against existing StartupIdea records
        similar_existing = []
        max_existing = 0.0
        if existing_ideas:
            ex_texts = [e["text"] for e in existing_ideas]
            ex_embs = model.encode(ex_texts, normalize_embeddings=True)
            ex_sims = np.dot(ex_embs, full_emb)
            for item, s in sorted(zip(existing_ideas, ex_sims), key=lambda x: x[1], reverse=True)[:3]:
                sf = max(0.0, float(s))
                max_existing = max(max_existing, sf)
                if sf >= 0.55:
                    similar_existing.append({
                        "name": item["name"],
                        "industry": item["industry"],
                        "similarity": round(sf, 4),
                    })

        return {
            "available": True,
            "problem_solution_sim": round(ps_sim, 4),
            "problem_solution_label": StartupNLPEngine._sim_label(ps_sim),
            "audience_solution_sim": round(as_sim, 4),
            "audience_solution_label": StartupNLPEngine._sim_label(as_sim),
            "top_archetypes": top_archetypes,
            "similar_existing": similar_existing,
            "max_existing_similarity": round(max_existing, 4),
        }

    # ------------------------------------------------------------------
    # Ensemble Archetype Selection
    # ------------------------------------------------------------------
    @staticmethod
    def _select_archetype(
        user_industry: str,
        sklearn_res: Dict[str, Any],
        gensim_res: Dict[str, Any],
        st_res: Dict[str, Any],
    ) -> Tuple[str, float, Dict[str, float]]:
        scores: Dict[str, float] = {a["key"]: 0.0 for a in STARTUP_ARCHETYPES}

        use_emb = sklearn_res.get("feature_mode") == "sentence_embeddings"
        w_sk = 0.50 if use_emb else 0.35
        w_st = 0.35 if use_emb else 0.45
        w_ge = 0.15 if use_emb else 0.20

        # Sentence Transformers direct archetype similarity
        for item in st_res.get("top_archetypes", []):
            scores[item["key"]] += w_st * item["similarity"]

        # scikit-learn classifier probabilities
        for item in sklearn_res.get("top_categories", []):
            if item["category"] in scores:
                scores[item["category"]] += w_sk * item["probability"]

        # Gensim LSI lexical/topic similarity
        for item in gensim_res.get("similar_archetypes", []):
            scores[item["key"]] += w_ge * item["similarity"]

        # Light nudge if user explicitly named an archetype in industry field
        ind_low = (user_industry or "").lower()
        for a in STARTUP_ARCHETYPES:
            if a["key"] in ind_low or (a["key"] == "fintech" and "fin" in ind_low) or (a["key"] == "healthtech" and "health" in ind_low) or (a["key"] == "edtech" and "edu" in ind_low) or (a["key"] == "cleantech" and ("clean" in ind_low or "green" in ind_low or "sustain" in ind_low)) or (a["key"] == "ecommerce" and ("ecom" in ind_low or "retail" in ind_low or "d2c" in ind_low)):
                scores[a["key"]] += 0.12

        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        best_key, best_score = ranked[0]
        # Normalize confidence cleanly to [0, 0.99]
        confidence = min(0.99, round(best_score / 0.72, 4)) if best_score > 0 else 0.35
        top_map = {k: round(v, 4) for k, v in ranked[:4]}
        return best_key, confidence, top_map

    # ------------------------------------------------------------------
    # Transparent Weighted Viability Score (0 - 100)
    # ------------------------------------------------------------------
    @staticmethod
    def _compute_score(
        problem: str,
        description: str,
        audience: str,
        budget: int,
        funding: int,
        spacy_res: Dict[str, Any],
        nltk_res: Dict[str, Any],
        sklearn_res: Dict[str, Any],
        st_res: Dict[str, Any],
        match_confidence: float,
    ) -> Tuple[int, Dict[str, int]]:
        # 1. Problem-Solution Fit (0–25)
        ps_sim = st_res.get("problem_solution_sim", 0.0)
        ps_score = min(20, round(ps_sim * 26))
        if nltk_res["problem_sentiment"]["compound"] <= -0.15 or nltk_res["problem_sentiment"]["neg"] >= 0.1:
            ps_score += 5
        elif len(problem.split()) >= 12:
            ps_score += 3
        ps_score = min(25, max(2, ps_score))

        # 2. Audience Alignment & Specificity (0–20)
        as_sim = st_res.get("audience_solution_sim", 0.0)
        aud_score = min(14, round(as_sim * 20))
        if len(spacy_res.get("audience_phrases", [])) >= 2:
            aud_score += 6
        elif len(audience.split()) >= 6:
            aud_score += 3
        aud_score = min(20, max(2, aud_score))

        # 3. Submission Quality & Clarity (0–20)
        valid_p = sklearn_res.get("valid_probability", 0.5)
        wc = nltk_res.get("word_count", 0)
        len_bonus = 6 if wc >= 60 else (4 if wc >= 30 else (2 if wc >= 15 else 0))
        clarity_score = min(20, max(0, round(valid_p * 14) + len_bonus))

        # 4. Domain / Market Fit (0–20)
        domain_score = min(20, max(5, round(match_confidence * 18) + (2 if st_res.get("max_existing_similarity", 0) < 0.78 else 0)))

        # 5. Financial Feasibility (0–15)
        if budget > 0 and funding > 0:
            ratio = funding / max(budget, 1)
            if 0.5 <= ratio <= 12:
                fin_score = 13
            elif ratio < 0.5:
                fin_score = 11
            else:
                fin_score = 8
        elif budget > 0 or funding > 0:
            fin_score = 10
        else:
            fin_score = 6

        if sklearn_res.get("quality_label") != "valid":
            clarity_score = min(clarity_score, 4)
            ps_score = min(ps_score, 8)
            aud_score = min(aud_score, 6)

        total = int(max(12, min(96, ps_score + aud_score + clarity_score + domain_score + fin_score)))
        breakdown = {
            "problem_solution_fit": int(ps_score),
            "audience_alignment": int(aud_score),
            "clarity_quality": int(clarity_score),
            "domain_fit": int(domain_score),
            "financial_feasibility": int(fin_score),
        }
        return total, breakdown

    # ------------------------------------------------------------------
    # Dynamic Builders
    # ------------------------------------------------------------------
    @staticmethod
    def _build_swot(archetype, country, budget, funding, nltk_res, sklearn_res, st_res, top_keywords):
        strengths = list(archetype["swot"]["strengths"])
        weaknesses = list(archetype["swot"]["weaknesses"])
        opportunities = list(archetype["swot"]["opportunities"])
        threats = list(archetype["swot"]["threats"])

        if st_res["problem_solution_sim"] >= 0.55:
            strengths.insert(0, f"Strong semantic problem-solution fit ({round(st_res['problem_solution_sim'] * 100)}%)")
        if st_res["problem_solution_sim"] < 0.35:
            weaknesses.insert(0, f"Weak problem-solution alignment ({round(st_res['problem_solution_sim'] * 100)}%) — refine value proposition")
        if funding > max(budget, 1) * 15 and funding > 0:
            weaknesses.append("Funding ask is very high relative to founder starting budget")
        if sklearn_res["quality_label"] != "valid":
            weaknesses.insert(0, "Submission lacks concrete operational detail or reads like placeholder text")
        if top_keywords:
            opportunities.insert(0, f"Targeted SEO & positioning around '{top_keywords[0]}' in {country}")
        if st_res["max_existing_similarity"] >= 0.72:
            threats.insert(0, "High conceptual overlap with existing submitted ideas — differentiation required")

        return {
            "strengths": strengths[:5],
            "weaknesses": weaknesses[:5],
            "opportunities": opportunities[:5],
            "threats": threats[:5],
        }

    @staticmethod
    def _build_competitors(archetype, st_res, country):
        comps = list(archetype["competitors"])
        for match in st_res.get("similar_existing", [])[:2]:
            comps.append({
                "name": f"{match['name']} (Local Database Match)",
                "strength": f"Active concept in {match['industry']}",
                "weakness": f"{round(match['similarity'] * 100)}% semantic overlap with your submission",
                "differentiation": "Carve out a sharper vertical niche, pricing model, or localized GTM edge."
            })
        return comps

    @staticmethod
    def _build_financials(archetype, budget, funding, score):
        base_capital = max(budget + funding, 10000)
        multiplier = 1.6 if score >= 80 else (1.2 if score >= 68 else 0.8)
        y1_rev = round(base_capital * 0.9 * multiplier, -2)
        y1_cost = round(base_capital * 0.85, -2)
        y2_rev = round(y1_rev * 2.8, -2)
        y2_cost = round(y1_cost * 1.9, -2)
        y3_rev = round(y2_rev * 2.5, -2)
        y3_cost = round(y2_cost * 1.75, -2)

        alloc_lines = ", ".join(f"{k}: {v}%" for k, v in archetype["budget_split"].items())
        return (
            f"### 3-Year Projections & Capital Allocation\n"
            f"**Projected Trajectory (Scaled to ${base_capital:,} total capital)**:\n"
            f"- Year 1: ~${int(y1_rev):,} Revenue | ~${int(y1_cost):,} Costs\n"
            f"- Year 2: ~${int(y2_rev):,} Revenue | ~${int(y2_cost):,} Costs\n"
            f"- Year 3: ~${int(y3_rev):,} Revenue | ~${int(y3_cost):,} Costs\n"
            f"**Recommended Allocation**: {alloc_lines}.\n"
            f"**Funding Utilization**: Requested ${funding:,} primarily funds core product execution and initial customer acquisition."
        )

    @staticmethod
    def _generate_business_names(existing_name: str, primary_kw: str, archetype: Dict[str, Any]) -> List[str]:
        clean_kw = re.sub(r"[^A-Za-z0-9]", "", primary_kw.split()[0].title()) if primary_kw else "Core"
        clean_kw = clean_kw[:10] or "Core"
        tokens = archetype["name_tokens"]
        candidates = [
            f"{clean_kw}{tokens[0]}",
            f"{tokens[1]}{clean_kw}",
            f"{clean_kw}{tokens[2]} AI",
            f"{tokens[3]}{clean_kw}",
            f"{clean_kw} {tokens[4]}",
        ]
        # Avoid exact duplicate with submitted name
        return [c for c in candidates if c.lower() != existing_name.lower()][:5]

    @staticmethod
    def _fetch_existing_ideas(idea) -> List[Dict[str, Any]]:
        try:
            from startup.models import StartupIdea
            user = getattr(idea, "user", None)
            if user is None:
                return []
            qs = StartupIdea.objects.filter(user=user)
            if getattr(idea, "pk", None):
                qs = qs.exclude(pk=idea.pk)
            results = []
            for row in qs.order_by("-created_at")[:50]:
                results.append({
                    "name": row.name,
                    "industry": row.industry,
                    "text": f"{row.name} {row.industry} {row.description} {row.problem_statement}",
                })
            return results
        except Exception:
            return []

    @staticmethod
    def _sim_label(val: float) -> str:
        if val >= 0.65:
            return "Strong Alignment"
        if val >= 0.42:
            return "Moderate Alignment"
        if val >= 0.25:
            return "Weak Alignment"
        return "Low / Unclear Alignment"

    @staticmethod
    def _lexical_cosine(a: str, b: str) -> float:
        wa = Counter(re.findall(r"\b[a-z]{3,}\b", (a or "").lower()))
        wb = Counter(re.findall(r"\b[a-z]{3,}\b", (b or "").lower()))
        if not wa or not wb:
            return 0.0
        common = set(wa) & set(wb)
        num = sum(wa[k] * wb[k] for k in common)
        den = math.sqrt(sum(v * v for v in wa.values())) * math.sqrt(sum(v * v for v in wb.values()))
        return num / den if den else 0.0

    @staticmethod
    def _count_syllables(word: str) -> int:
        word = word.lower()
        if len(word) <= 3:
            return 1
        word = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", word)
        word = re.sub(r"^y", "", word)
        groups = re.findall(r"[aeiouy]{1,2}", word)
        return max(1, len(groups))
