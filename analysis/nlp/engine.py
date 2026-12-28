"""
StartupNLPEngine: Genuine multi-library local NLP diagnostics engine for StartupSphere.

Libraries integrated:
1. spaCy                 -> NER, POS tagging, lemmatization, noun-chunk parsing
2. NLTK                  -> Tokenization, Porter stemming, VADER sentiment, Flesch readability
3. scikit-learn          -> Seed taxonomy domain classification, intent classification, quality/spam detection
4. Gensim                -> Submission-grounded LDA topic modeling & LSI taxonomy similarity
5. YAKE                  -> Unsupervised keyword & keyphrase extraction (deduplicated)
6. Sentence Transformers -> Semantic embeddings, Problem-Solution Fit, Audience Fit,
                            taxonomy similarity, and internal DB novelty/overlap detection

IMPORTANT INTEGRITY GUARANTEE:
This engine NEVER fabricates market sizing (TAM/SAM/SOM), CAGR, competitors, unit economics,
revenue projections, success probabilities, risk scores/10, investor lists, brand names,
taglines, tech stacks, or roadmaps. Generative strategic fields are populated ONLY by live
AI enrichment (Gemini). When Gemini is unavailable or skipped, those fields stay honestly
empty / "Not assessed".
"""

import logging
import math
import re
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple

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

_WORD_STOP = {
    "the", "and", "for", "with", "that", "this", "from", "are", "was", "were",
    "have", "has", "had", "not", "but", "our", "your", "their", "its", "into",
    "will", "can", "also", "more", "most", "such", "than", "then", "them",
    "they", "you", "who", "all", "any", "per", "via", "about", "over", "each",
    "using", "use", "used", "through", "across", "within", "without", "help",
    "helps", "helping", "make", "making", "build", "building", "built",
}


class StartupNLPEngine:
    """Runs local NLP diagnostics over a StartupIdea instance with zero fabricated market claims."""

    @staticmethod
    def analyze(idea, existing_ideas: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        name = (getattr(idea, "name", "") or "").strip()
        industry = (getattr(idea, "industry", "") or "").strip()
        venture_type = (getattr(idea, "venture_type", "software") or "software").strip().lower()
        location_area = (getattr(idea, "location_area", "") or "").strip()
        country = (getattr(idea, "target_country", "") or "").strip()
        budget = int(getattr(idea, "estimated_budget", 0) or 0)
        funding = int(getattr(idea, "funding_requirement", 0) or 0)
        currency = (getattr(idea, "currency", "USD") or "USD").strip().upper()
        currency_symbol = getattr(idea, "currency_symbol", "$") or "$"
        description = (getattr(idea, "description", "") or "").strip()
        problem = (getattr(idea, "problem_statement", "") or "").strip()
        audience = (getattr(idea, "target_audience", "") or "").strip()
        notes = (getattr(idea, "additional_notes", "") or "").strip()

        full_text = ". ".join(p.rstrip(".") for p in [name, industry, description, problem, audience, notes] if p)
        core_pitch_text = ". ".join(p.rstrip(".") for p in [description, problem, audience] if p)

        if existing_ideas is None:
            existing_ideas = StartupNLPEngine._fetch_existing_ideas(idea)

        # 1. spaCy analysis
        spacy_res = StartupNLPEngine._run_spacy(full_text, audience, problem)

        # 2. NLTK analysis
        nltk_res = StartupNLPEngine._run_nltk(full_text, problem, description, audience)

        # 3. YAKE keyword extraction
        yake_res = StartupNLPEngine._run_yake(full_text, problem, description)

        # 4. scikit-learn classification (seed taxonomy, intent, spam/quality)
        sklearn_res = StartupNLPEngine._run_sklearn(full_text, core_pitch_text, industry)

        # 5. Gensim submission-grounded topics & LSI taxonomy similarity
        gensim_res = StartupNLPEngine._run_gensim(full_text)

        # 6. Sentence Transformers semantic similarity & DB novelty check
        st_res = StartupNLPEngine._run_sentence_transformers(
            description, problem, audience, full_text, existing_ideas
        )

        # Ensemble taxonomy match (domain hint for Gemini & NLP telemetry only)
        matched_key, match_confidence, ensemble_scores = StartupNLPEngine._select_archetype(
            industry, sklearn_res, gensim_res, st_res
        )
        archetype = _ARCH_BY_KEY.get(matched_key, STARTUP_ARCHETYPES[0])

        # Compute transparent Input Clarity & Fit Score (0–100) — NOT market viability
        score, score_breakdown = StartupNLPEngine._compute_score(
            problem=problem,
            description=description,
            audience=audience,
            budget=budget,
            funding=funding,
            venture_type=venture_type,
            spacy_res=spacy_res,
            nltk_res=nltk_res,
            sklearn_res=sklearn_res,
            st_res=st_res,
            match_confidence=match_confidence,
        )

        top_keywords = [kw["keyword"] for kw in yake_res["keywords"][:8]]
        entities_summary = (
            ", ".join(f"{e['text']} ({e['label']})" for e in spacy_res["entities"][:6])
            if spacy_res["entities"]
            else "None detected"
        )
        topics_summary = (
            "; ".join(t["label"] for t in gensim_res["topics"][:3])
            if gensim_res["topics"]
            else "Insufficient text for multi-topic extraction"
        )
        audience_entities = (
            ", ".join(spacy_res["audience_phrases"][:5])
            if spacy_res["audience_phrases"]
            else "No specific noun-phrase segments detected"
        )

        # Honest, data-only NLP diagnostic prose (no fake market facts!)
        problem_analysis = (
            f"### Problem-Solution Diagnostics (Local NLP)\n"
            f"**Semantic Alignment (MiniLM)**: {round(st_res['problem_solution_sim'] * 100)}% "
            f"({st_res['problem_solution_label']}) between your stated problem and solution.\n"
            f"**Problem Urgency (NLTK VADER)**: Compound `{nltk_res['problem_sentiment']['compound']}` "
            f"({nltk_res['problem_urgency_label']}).\n"
            f"**Problem Keyphrases (YAKE)**: {', '.join(yake_res['problem_keywords'][:5]) or 'None extracted'}.\n"
            f"**Action Verbs (spaCy)**: {', '.join(spacy_res['problem_verbs'][:5]) or 'None extracted'}."
        )

        loc_note = f"{location_area}, {country}".strip(", ") if location_area else (country or "Unspecified")
        audience_analysis = (
            f"### Audience Input Diagnostics (Local NLP)\n"
            f"**Audience-Solution Alignment (MiniLM)**: {round(st_res['audience_solution_sim'] * 100)}% "
            f"({st_res['audience_solution_label']}).\n"
            f"**Extracted Buyer Phrases (spaCy)**: {audience_entities}.\n"
            f"**Target Geography Provided**: {loc_note}."
        )

        # Real internal DB similarity matches only (computed diffs, zero canned advice!)
        competitors = StartupNLPEngine._build_internal_overlap_list(st_res, full_text)

        # Only evidence-backed observations derived from the submission itself
        swot = StartupNLPEngine._build_observed_swot(
            budget=budget,
            funding=funding,
            venture_type=venture_type,
            nltk_res=nltk_res,
            sklearn_res=sklearn_res,
            st_res=st_res,
            spacy_res=spacy_res,
        )

        # Honest financial statement (NO fake 7x revenue multipliers!)
        investment_req = StartupNLPEngine._build_stated_financials(
            budget=budget,
            funding=funding,
            currency_symbol=currency_symbol,
            currency_code=currency,
        )

        # Real observed risk flags (NO fake risk_score/10 or fake success_probability!)
        risk_flags = StartupNLPEngine._build_observed_risk_flags(
            budget=budget,
            funding=funding,
            venture_type=venture_type,
            nltk_res=nltk_res,
            sklearn_res=sklearn_res,
            st_res=st_res,
            spacy_res=spacy_res,
        )
        risks_challenges = (
            "### Observed Submission Signals (Local NLP)\n"
            + "\n".join(f"- {flag}" for flag in risk_flags)
            + f"\n\n**Readability (NLTK Flesch)**: `{nltk_res['flesch_reading_ease']}` across {nltk_res['word_count']} words "
            f"(lexical diversity `{nltk_res['lexical_diversity']}`).\n"
            "**Regulatory & Market Risk Score**: Not assessed — requires live AI enrichment."
        )

        if st_res["similar_existing"]:
            sim_lines = "\n".join(
                f"- **{m['name']}** ({m['industry']}) — {round(m['similarity'] * 100)}% overlap. "
                f"{m['diff_note']}"
                for m in st_res["similar_existing"]
            )
            mod_text = (
                "### Internal Novelty Check (Sentence Transformers)\n"
                "Similar submissions found in your workspace:\n"
                f"{sim_lines}"
            )
        else:
            mod_text = (
                "### Internal Novelty Check (Sentence Transformers)\n"
                "No submissions in your workspace exceeded the 55% semantic similarity threshold."
            )

        if score >= 80:
            clarity_band = "High input clarity & internal coherence."
        elif score >= 60:
            clarity_band = "Moderate input clarity — tighten problem, audience, or financial specifics."
        else:
            clarity_band = "Low input clarity — submission needs concrete problem, buyer, and budget detail."

        validation_summary = (
            f"### Local NLP Input Diagnostics (No AI Enrichment)\n"
            f"**{name or 'Untitled'}** was scanned locally with **spaCy, NLTK, scikit-learn, Gensim, YAKE, and Sentence Transformers**.\n"
            f"**Taxonomy Match (Seed Classifier)**: {archetype['label']} | **Intent**: {sklearn_res['predicted_intent']} | "
            f"**Input Clarity Score (NLP)**: **{score}/100**.\n"
            f"**Breakdown**: "
            f"Problem Fit ({score_breakdown['problem_solution_fit']}/25), "
            f"Audience Alignment ({score_breakdown['audience_alignment']}/20), "
            f"Clarity & Quality ({score_breakdown['clarity_quality']}/20), "
            f"Domain Fit ({score_breakdown['domain_fit']}/20), "
            f"Financial Signal ({score_breakdown['financial_feasibility']}/15).\n"
            f"**Key Themes (Submission-Grounded)**: {topics_summary}.\n"
            f"**Entities (spaCy)**: {entities_summary}.\n"
            f"**Summary**: {clarity_band}\n\n"
            "*Strategic verdict, market sizing, competitors, SWOT strategy, pricing, projections, and roadmap are intentionally left "
            "unpopulated when Gemini enrichment is unavailable so no fabricated template data is shown.*"
        )

        # Market potential stays honestly empty in local-only mode (no fake $315B templates!)
        market_potential = {
            "tam": "",
            "sam": "",
            "som": "",
            "growth_rate": "",
            "segmentation": [],
            "narrative": (
                "Not assessed — market sizing requires live AI enrichment. "
                f"Detected submission themes: {topics_summary}. "
                f"Top keywords (YAKE): {', '.join(top_keywords[:6]) or 'None'}. "
                f"Named entities (spaCy): {entities_summary}."
            ),
        }

        nlp_insights = {
            "engine": "StartupNLPEngine (Local Diagnostics Only — No Templates)",
            "libraries_active": {
                "spacy": spacy_res["available"],
                "nltk": nltk_res["available"],
                "scikit_learn": sklearn_res["available"],
                "gensim": gensim_res["available"],
                "yake": yake_res["available"],
                "sentence_transformers": st_res["available"],
            },
            "taxonomy_note": f"Seed taxonomy ({len(STARTUP_ARCHETYPES)} categories); NOT trained on live startup outcomes.",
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
            "revenue_model": "Not assessed — requires live AI enrichment (no static pricing templates shown).",
            "mvp_suggestions": "Not assessed — requires live AI enrichment.",
            "investment_requirement": investment_req,
            "marketing_strategies": (
                f"Not assessed — requires live AI enrichment.\n\n"
                f"**Extracted SEO/Topic Keywords (YAKE)**: {', '.join(top_keywords[:8]) or 'None extracted'}."
            ),
            "business_names": [],
            "taglines": [],
            "future_scope": "Not assessed — requires live AI enrichment.",
            "risks_challenges": risks_challenges,
            "tech_stack": {},
            "investor_pitch": "Not assessed — requires live AI enrichment.",
            "elevator_pitch": "",
            "growth_roadmap": [],
            "validation_summary": validation_summary,
            "pitching_guide": "Not assessed — requires live AI enrichment.",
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
                "sentence_count": max(1, len(re.findall(r"[.!?]+", full_text))),
                "unique_tokens": unique,
                "lexical_diversity": round(unique / max(wc, 1), 3),
                "flesch_reading_ease": 0.0,
                "top_stems": [],
                "overall_sentiment": {"compound": 0.0, "pos": 0.0, "neu": 1.0, "neg": 0.0},
                "problem_sentiment": {"compound": 0.0, "pos": 0.0, "neu": 1.0, "neg": 0.0},
                "description_sentiment": {"compound": 0.0, "pos": 0.0, "neu": 1.0, "neg": 0.0},
                "problem_urgency_label": "Unavailable (NLTK fallback)",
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
            sentences = [s for s in re.split(r"[.!?]+", full_text) if s.strip()] or [full_text]

        try:
            sw = set(stopwords.words("english"))
        except Exception:
            sw = _WORD_STOP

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
            urgency = "High Friction Language Detected"
        elif prob_s["compound"] < 0.1:
            urgency = "Moderate Problem Framing"
        else:
            urgency = "Mild / Opportunity-Framed"

        wc = len(tokens)
        sc = max(len(sentences), 1)
        syllables = sum(StartupNLPEngine._count_syllables(w) for w in tokens)
        flesch = 206.835 - 1.015 * (wc / sc) - 84.6 * (syllables / max(wc, 1)) if wc > 0 else 0.0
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
    def _dedupe_keywords(raw_kws: List[Tuple[str, float]], limit: int = 10) -> List[Dict[str, Any]]:
        """Removes exact duplicates and single-word/sub-phrase echoes of higher-ranked phrases."""
        kept: List[Dict[str, Any]] = []
        seen_norms = set()
        seen_token_sets: List[set] = []
        deferred: List[Dict[str, Any]] = []

        for kw, sc in raw_kws:
            clean = re.sub(r"\s+", " ", str(kw or "")).strip()
            norm = clean.lower()
            if not clean or norm in seen_norms:
                continue
            seen_norms.add(norm)
            tokens = set(re.findall(r"[a-z0-9]+", norm))
            entry = {"keyword": clean, "score": round(float(sc), 4)}
            if tokens and any(tokens.issubset(prev) for prev in seen_token_sets):
                deferred.append(entry)
                continue
            kept.append(entry)
            if tokens:
                seen_token_sets.append(tokens)
            if len(kept) >= limit:
                break

        if len(kept) < 4:
            for entry in deferred:
                kept.append(entry)
                if len(kept) >= min(4, limit):
                    break
        return kept

    @staticmethod
    def _run_yake(full_text: str, problem: str, description: str) -> Dict[str, Any]:
        try:
            import yake
            extractor = yake.KeywordExtractor(lan="en", n=3, dedupLim=0.55, top=20)
            raw_kws = extractor.extract_keywords(full_text)
            keywords = StartupNLPEngine._dedupe_keywords(raw_kws, limit=12)

            prob_extractor = yake.KeywordExtractor(lan="en", n=2, dedupLim=0.6, top=12)
            raw_prob_kws = prob_extractor.extract_keywords(problem) if problem else []
            prob_kws = [item["keyword"] for item in StartupNLPEngine._dedupe_keywords(raw_prob_kws, limit=6)]
            return {
                "available": True,
                "keywords": keywords,
                "problem_keywords": prob_kws,
            }
        except Exception as exc:
            logger.warning(f"YAKE extraction failed: {exc}")
            return {"available": False, "keywords": [], "problem_keywords": []}

    # ------------------------------------------------------------------
    # 4. scikit-learn: Seed Taxonomy, Intent, and Quality/Spam Classifier
    # ------------------------------------------------------------------
    @staticmethod
    def _run_sklearn(full_text: str, core_pitch_text: str, user_industry: str) -> Dict[str, Any]:
        models = get_sklearn_models()
        if not models:
            return {
                "available": False,
                "feature_mode": "unavailable",
                "predicted_category": "unknown",
                "category_confidence": 0.0,
                "top_categories": [],
                "predicted_intent": "Unclassified",
                "intent_confidence": 0.0,
                "quality_label": "low_quality_or_spam" if len(re.findall(r"\b[a-zA-Z]{3,}\b", core_pitch_text)) < 6 else "valid",
                "valid_probability": 0.0,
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
        cat_ranked = sorted(zip(cat_classes, cat_probs), key=lambda x: x[1], reverse=True)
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

        # Guard against ultra-short gibberish
        alpha_words = re.findall(r"\b[a-zA-Z]{3,}\b", core_pitch_text)
        if len(alpha_words) < 6:
            valid_prob = min(valid_prob, 0.15)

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
    # 5. Gensim: Submission-Grounded Topic Extraction & LSI Taxonomy Match
    # ------------------------------------------------------------------
    @staticmethod
    def _run_gensim(full_text: str) -> Dict[str, Any]:
        assets = get_gensim_assets()
        if not assets:
            return {"available": False, "topics": [], "similar_archetypes": [], "topic_source": "unavailable"}

        from gensim import corpora, models
        from gensim.utils import simple_preprocess
        from gensim.parsing.preprocessing import STOPWORDS

        all_tokens = [
            t for t in simple_preprocess(full_text, deacc=True)
            if t not in STOPWORDS and t not in _WORD_STOP and len(t) > 2
        ]
        if not all_tokens:
            return {"available": True, "topics": [], "similar_archetypes": [], "topic_source": "none"}

        # LSI Document Similarity strictly against the 15 taxonomy classes
        dictionary = assets["dictionary"]
        tfidf = assets["tfidf"]
        lsi = assets["lsi"]
        sim_index = assets["sim_index"]

        query_bow = dictionary.doc2bow(all_tokens)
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

        # Submission-grounded topics: run LDA directly over the USER'S OWN sentences
        # (never over the static 12/15 taxonomy descriptions!)
        topics = []
        topic_source = "submission_terms"
        try:
            raw_sents = [s.strip() for s in re.split(r"[.!?\n]+", full_text) if s.strip()]
            sent_docs = []
            for s in raw_sents:
                toks = [
                    t for t in simple_preprocess(s, deacc=True)
                    if t not in STOPWORDS and t not in _WORD_STOP and len(t) > 2
                ]
                if len(toks) >= 2:
                    sent_docs.append(toks)

            if len(sent_docs) >= 3:
                local_dict = corpora.Dictionary(sent_docs)
                if len(local_dict) >= 6:
                    local_bow = [local_dict.doc2bow(d) for d in sent_docs]
                    num_topics = min(3, max(2, len(sent_docs) // 4))
                    lda = models.LdaModel(
                        local_bow,
                        num_topics=num_topics,
                        id2word=local_dict,
                        passes=8,
                        random_state=42,
                    )
                    # Weight topics by how prominently they appear across the user's sentences
                    agg_weights = Counter()
                    for bow in local_bow:
                        for tid, wt in lda.get_document_topics(bow):
                            agg_weights[tid] += float(wt)
                    total_w = sum(agg_weights.values()) or 1.0
                    for tid, _ in agg_weights.most_common(3):
                        terms = [w for w, _ in lda.show_topic(tid, topn=4)]
                        if terms:
                            topics.append({
                                "topic_id": int(tid),
                                "weight": round(agg_weights[tid] / total_w, 4),
                                "terms": terms,
                                "label": ", ".join(terms),
                            })
                    topic_source = "submission_lda"

            if not topics:
                top_terms = [w for w, _ in Counter(all_tokens).most_common(6)]
                if top_terms:
                    topics.append({
                        "topic_id": 0,
                        "weight": 1.0,
                        "terms": top_terms,
                        "label": ", ".join(top_terms),
                    })
                    topic_source = "submission_terms"
        except Exception as exc:
            logger.warning(f"Submission-grounded topic extraction warning: {exc}")

        return {
            "available": True,
            "topics": topics,
            "topic_source": topic_source,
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
                    diff_note = StartupNLPEngine._compute_overlap_diff(full_text, item["text"])
                    similar_existing.append({
                        "name": item["name"],
                        "industry": item["industry"],
                        "similarity": round(sf, 4),
                        "diff_note": diff_note,
                    })

        return {
            "available": True,
            "backend": bundle.get("backend", "fastembed_onnx"),
            "problem_solution_sim": round(ps_sim, 4),
            "problem_solution_label": StartupNLPEngine._sim_label(ps_sim),
            "audience_solution_sim": round(as_sim, 4),
            "audience_solution_label": StartupNLPEngine._sim_label(as_sim),
            "top_archetypes": top_archetypes,
            "similar_existing": similar_existing,
            "max_existing_similarity": round(max_existing, 4),
        }

    # ------------------------------------------------------------------
    # Dynamic Term-Diff Helper for Internal DB Matches (NO canned line!)
    # ------------------------------------------------------------------
    @staticmethod
    def _extract_content_terms(text: str) -> Counter:
        words = re.findall(r"\b[a-z]{4,}\b", (text or "").lower())
        return Counter(w for w in words if w not in _WORD_STOP)

    @staticmethod
    def _compute_overlap_diff(new_text: str, existing_text: str) -> str:
        c_new = StartupNLPEngine._extract_content_terms(new_text)
        c_old = StartupNLPEngine._extract_content_terms(existing_text)
        shared = sorted((set(c_new) & set(c_old)), key=lambda w: c_new[w] + c_old[w], reverse=True)[:4]
        unique_new = sorted((set(c_new) - set(c_old)), key=lambda w: c_new[w], reverse=True)[:4]
        if not unique_new and shared:
            return f"Nearly identical vocabulary ({', '.join(shared)}); define a distinct buyer segment, geography, or wedge."
        parts = []
        if shared:
            parts.append(f"Shared terms: {', '.join(shared)}")
        if unique_new:
            parts.append(f"Distinct terms in this submission: {', '.join(unique_new)}")
        return " | ".join(parts) if parts else "Review target customer and scope differences manually."

    # ------------------------------------------------------------------
    # Ensemble Taxonomy Selection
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

        for item in st_res.get("top_archetypes", []):
            scores[item["key"]] += w_st * item["similarity"]

        for item in sklearn_res.get("top_categories", []):
            if item["category"] in scores:
                scores[item["category"]] += w_sk * item["probability"]

        for item in gensim_res.get("similar_archetypes", []):
            scores[item["key"]] += w_ge * item["similarity"]

        ind_low = (user_industry or "").lower()
        keyword_hints = {
            "fintech": ("fin", "pay", "bank", "lending", "insur"),
            "healthtech": ("health", "med", "clinic", "wellness", "telemed"),
            "edtech": ("edu", "learn", "school", "course", "tutor"),
            "cleantech": ("clean", "green", "sustain", "solar", "climate", "energy"),
            "ecommerce": ("ecom", "retail", "d2c", "store", "shop"),
            "hardware_iot": ("hardware", "iot", "robot", "sensor", "embedded", "device", "drone"),
            "manufacturing_industrial": ("manufactur", "industrial", "factory", "industry 4", "plant", "scada", "plc"),
            "local_physical": ("cafe", "coffee", "bakery", "restaurant", "gym", "salon", "spa", "local", "boutique"),
        }
        for a in STARTUP_ARCHETYPES:
            key = a["key"]
            if key in ind_low or any(h in ind_low for h in keyword_hints.get(key, ())):
                scores[key] += 0.12

        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        best_key, best_score = ranked[0]
        confidence = min(0.99, round(best_score / 0.72, 4)) if best_score > 0 else 0.0
        top_map = {k: round(v, 4) for k, v in ranked[:4]}
        return best_key, confidence, top_map

    # ------------------------------------------------------------------
    # Continuous, Venture-Aware Input Clarity & Fit Score (0–100)
    # ------------------------------------------------------------------
    @staticmethod
    def _compute_score(
        problem: str,
        description: str,
        audience: str,
        budget: int,
        funding: int,
        venture_type: str,
        spacy_res: Dict[str, Any],
        nltk_res: Dict[str, Any],
        sklearn_res: Dict[str, Any],
        st_res: Dict[str, Any],
        match_confidence: float,
    ) -> Tuple[int, Dict[str, int]]:
        is_valid = sklearn_res.get("quality_label") == "valid"

        # 1. Problem-Solution Fit (0–25): semantic similarity + continuous VADER friction scaling
        ps_sim = st_res.get("problem_solution_sim", 0.0)
        ps_base = ps_sim * 20.0
        # Map VADER compound [-0.6 .. +0.2] smoothly to [5.0 .. 0.0] points
        compound = float((nltk_res.get("problem_sentiment") or {}).get("compound", 0.0))
        urgency_pts = max(0.0, min(5.0, (0.2 - compound) / 0.8 * 5.0)) if problem else 0.0
        ps_score = round(min(25.0, max(0.0, ps_base + urgency_pts)))

        # 2. Audience Alignment & Specificity (0–20): semantic fit + noun-phrase richness
        as_sim = st_res.get("audience_solution_sim", 0.0)
        aud_phrases_n = len(spacy_res.get("audience_phrases", []))
        aud_len_pts = min(6.0, aud_phrases_n * 2.0) if aud_phrases_n else min(4.0, len(audience.split()) * 0.4)
        aud_score = round(min(20.0, max(0.0, as_sim * 14.0 + aud_len_pts)))

        # 3. Submission Quality & Clarity (0–20): continuous valid_prob + smooth word-count curve
        valid_p = float(sklearn_res.get("valid_probability", 0.0))
        wc = int(nltk_res.get("word_count", 0))
        len_bonus = min(6.0, math.log1p(wc) / math.log1p(120) * 6.0) if wc > 0 else 0.0
        clarity_score = round(min(20.0, max(0.0, valid_p * 14.0 + len_bonus)))

        # 4. Taxonomy / Domain Fit (0–20): no artificial floor of 5!
        novelty_adj = 2.0 if st_res.get("max_existing_similarity", 0.0) < 0.78 else 0.0
        domain_score = round(min(20.0, max(0.0, match_confidence * 18.0 + (novelty_adj if is_valid else 0.0))))

        # 5. Financial Signal (0–15): continuous log-ratio curve centered by venture type
        fin_score = StartupNLPEngine._compute_financial_signal(budget, funding, venture_type)

        # Honest spam/low-quality penalty — gibberish drops near 0 instead of 25–35!
        if not is_valid:
            clarity_score = min(clarity_score, round(valid_p * 10.0))
            ps_score = min(ps_score, 3)
            aud_score = min(aud_score, 3)
            domain_score = min(domain_score, 3)
            fin_score = min(fin_score, 2)

        total = int(max(0, min(100, ps_score + aud_score + clarity_score + domain_score + fin_score)))
        breakdown = {
            "problem_solution_fit": int(ps_score),
            "audience_alignment": int(aud_score),
            "clarity_quality": int(clarity_score),
            "domain_fit": int(domain_score),
            "financial_feasibility": int(fin_score),
        }
        return total, breakdown

    @staticmethod
    def _compute_financial_signal(budget: int, funding: int, venture_type: str) -> int:
        """
        Continuous 0–15 input-completeness & ratio-balance signal (NOT market viability).
        Target funding/budget sweet-spot varies smoothly by venture type.
        """
        if budget <= 0 and funding <= 0:
            return 0
        if budget <= 0 or funding <= 0:
            return 6
        ratio = funding / float(budget)
        # Expected log10(funding/budget) center by venture type
        ideal_log_ratio = {
            "software": math.log10(3.0),
            "physical": math.log10(2.0),
            "hardware": math.log10(6.0),
            "hybrid": math.log10(4.5),
        }.get((venture_type or "software").lower(), math.log10(3.0))
        dist = abs(math.log10(max(ratio, 0.01)) - ideal_log_ratio)
        # Smooth Gaussian decay around the venture's typical raise-to-budget ratio
        return int(round(max(2.0, min(15.0, 15.0 * math.exp(-0.28 * (dist ** 2))))))

    # ------------------------------------------------------------------
    # Data-Only Fallback Helpers (ZERO fabricated market templates!)
    # ------------------------------------------------------------------
    @staticmethod
    def _build_observed_swot(
        *,
        budget: int,
        funding: int,
        venture_type: str,
        nltk_res: Dict[str, Any],
        sklearn_res: Dict[str, Any],
        st_res: Dict[str, Any],
        spacy_res: Dict[str, Any],
    ) -> Dict[str, List[str]]:
        strengths: List[str] = []
        weaknesses: List[str] = []
        opportunities: List[str] = []
        threats: List[str] = []

        ps = st_res.get("problem_solution_sim", 0.0)
        as_ = st_res.get("audience_solution_sim", 0.0)
        if ps >= 0.55:
            strengths.append(f"Strong text alignment between problem and solution ({round(ps * 100)}% MiniLM cosine).")
        elif ps < 0.35:
            weaknesses.append(f"Low text alignment between problem and solution ({round(ps * 100)}% MiniLM cosine).")

        if len(spacy_res.get("audience_phrases", [])) >= 2:
            strengths.append(f"Specific buyer segments identified ({len(spacy_res['audience_phrases'])} noun phrases).")
        else:
            weaknesses.append("Target audience description is sparse; add concrete buyer roles or segments.")

        if as_ < 0.35:
            weaknesses.append(f"Low alignment between stated audience and solution ({round(as_ * 100)}% MiniLM cosine).")

        if budget <= 0 and funding <= 0:
            weaknesses.append("Neither budget nor funding requirement was provided.")
        elif budget > 0 and funding > budget * 12:
            weaknesses.append(f"Funding ask ({funding:,}) exceeds stated budget ({budget:,}) by {round(funding / budget, 1)}x.")

        if sklearn_res.get("quality_label") != "valid":
            weaknesses.append("Submission flagged as low-detail or placeholder text by local quality classifier.")

        if st_res.get("max_existing_similarity", 0.0) >= 0.65:
            threats.append(
                f"High overlap ({round(st_res['max_existing_similarity'] * 100)}%) with an existing concept in your workspace."
            )
        if venture_type in ("hardware", "hybrid") and budget > 0 and funding == 0:
            threats.append("Hardware/hybrid ventures typically incur upfront prototyping and certification costs.")

        return {
            "strengths": strengths,
            "weaknesses": weaknesses,
            "opportunities": opportunities,
            "threats": threats,
        }

    @staticmethod
    def _build_observed_risk_flags(
        *,
        budget: int,
        funding: int,
        venture_type: str,
        nltk_res: Dict[str, Any],
        sklearn_res: Dict[str, Any],
        st_res: Dict[str, Any],
        spacy_res: Dict[str, Any],
    ) -> List[str]:
        flags: List[str] = []
        if sklearn_res.get("quality_label") != "valid":
            flags.append("Input failed the local quality filter; enrich submission details before assessing viability.")
        if budget <= 0:
            flags.append("No estimated starting budget provided.")
        if funding <= 0:
            flags.append("No funding target provided.")
        if budget > 0 and funding > budget * 10:
            flags.append(f"Funding ask is {round(funding / budget, 1)}x the stated founder budget.")
        if st_res.get("problem_solution_sim", 0.0) < 0.35:
            flags.append(f"Weak problem-solution text alignment ({round(st_res.get('problem_solution_sim', 0.0) * 100)}%).")
        if st_res.get("max_existing_similarity", 0.0) >= 0.65:
            flags.append(f"Significant overlap with a saved workspace idea ({round(st_res['max_existing_similarity'] * 100)}%).")
        if int(nltk_res.get("word_count", 0)) < 40:
            flags.append(f"Very brief submission ({nltk_res.get('word_count', 0)} words) limits diagnostic accuracy.")
        if not flags:
            flags.append("No obvious structural red flags detected in text diagnostics (market & regulatory risks require live AI enrichment).")
        return flags

    @staticmethod
    def _build_internal_overlap_list(st_res: Dict[str, Any], full_text: str) -> List[Dict[str, str]]:
        comps = []
        for match in st_res.get("similar_existing", [])[:3]:
            comps.append({
                "name": f"{match['name']} (Workspace Similarity Match)",
                "strength": f"Existing saved concept in {match['industry']}",
                "weakness": f"{round(match['similarity'] * 100)}% semantic overlap detected locally",
                "differentiation": match.get("diff_note") or "Compare target segment and scope manually.",
            })
        return comps

    @staticmethod
    def _build_stated_financials(budget: int, funding: int, currency_symbol: str, currency_code: str) -> str:
        lines = [
            "### Stated Capital Inputs (No Fabricated Projections)",
            f"- **Estimated Starting Budget**: {currency_symbol}{budget:,} {currency_code}" if budget > 0 else "- **Estimated Starting Budget**: Not provided",
            f"- **Funding Requirement**: {currency_symbol}{funding:,} {currency_code}" if funding > 0 else "- **Funding Requirement**: Not provided",
        ]
        if budget > 0 and funding > 0:
            lines.append(f"- **Funding-to-Budget Ratio**: {round(funding / budget, 2)}x")
        lines.append("")
        lines.append("*3-year revenue/cost projections and allocation percentages are not computed in local-only mode (requires live AI enrichment; no hardcoded growth multipliers are shown).*")
        return "\n".join(lines)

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
