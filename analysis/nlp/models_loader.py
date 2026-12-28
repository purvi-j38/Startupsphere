"""
Thread-safe lazy model loader for StartupSphere's NLP libraries:
spaCy, NLTK, scikit-learn, Gensim, YAKE, and FastEmbed ONNX (all-MiniLM-L6-v2).
"""

import logging
import os
import threading
from typing import Dict, Any, Iterable, Optional

from .corpus import (
    STARTUP_ARCHETYPES,
    CATEGORY_TRAINING_DATA,
    INTENT_TRAINING_DATA,
    QUALITY_TRAINING_DATA,
)

logger = logging.getLogger(__name__)

_LOCK = threading.RLock()
_CACHE: Dict[str, Any] = {}
_PREWARM_STARTED = False
_EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
_EMBEDDING_DIM = 384


class _FastEmbedAdapter:
    """
    Lightweight ONNX Runtime wrapper over FastEmbed's all-MiniLM-L6-v2 that matches
    the `.encode(texts, normalize_embeddings=True)` interface without PyTorch.
    """

    def __init__(self, model: Any, batch_size: int = 16):
        self._model = model
        self._batch_size = max(1, int(batch_size))
        self._encode_lock = threading.Lock()

    def encode(self, sentences: Iterable[str], normalize_embeddings: bool = True):
        import numpy as np

        if isinstance(sentences, str):
            docs = [sentences]
        else:
            docs = ["" if s is None else str(s) for s in sentences]

        if not docs:
            return np.empty((0, _EMBEDDING_DIM), dtype=np.float32)

        with self._encode_lock:
            vectors = list(self._model.embed(docs, batch_size=self._batch_size))

        arr = np.asarray(vectors, dtype=np.float32)
        if arr.ndim == 1:
            arr = arr.reshape(1, -1)

        if normalize_embeddings:
            norms = np.linalg.norm(arr, axis=1, keepdims=True)
            safe_norms = np.where(norms > 1e-12, norms, 1.0)
            arr = arr / safe_norms

        return arr


def prewarm_nlp_models() -> None:
    """
    Loads all local NLP models once in a background daemon thread so the
    user's first submission does not pay a multi-second cold-start penalty.
    """
    global _PREWARM_STARTED
    with _LOCK:
        if _PREWARM_STARTED:
            return
        _PREWARM_STARTED = True

    def _warm():
        logger.info("Pre-warming local NLP models in background...")
        try:
            get_spacy_nlp()
            ensure_nltk_ready()
            get_sentence_transformer()
            get_sklearn_models()
            get_gensim_assets()
            logger.info("Local NLP model pre-warm complete.")
        except Exception as exc:
            logger.warning(f"NLP pre-warm encountered an issue: {exc}")

    t = threading.Thread(target=_warm, name="nlp-prewarm", daemon=True)
    t.start()


def get_spacy_nlp():
    """Load spaCy English model (en_core_web_sm) lazily."""
    if "spacy" in _CACHE:
        return _CACHE["spacy"]
    with _LOCK:
        if "spacy" in _CACHE:
            return _CACHE["spacy"]
        try:
            import spacy
            nlp = spacy.load("en_core_web_sm")
            _CACHE["spacy"] = nlp
            return nlp
        except Exception as exc:
            logger.warning(f"spaCy model load failed: {exc}")
            _CACHE["spacy"] = None
            return None


def ensure_nltk_ready() -> bool:
    """Ensure required NLTK data packages are available locally."""
    if _CACHE.get("nltk_ready") is not None:
        return _CACHE["nltk_ready"]
    with _LOCK:
        if _CACHE.get("nltk_ready") is not None:
            return _CACHE["nltk_ready"]
        try:
            import nltk
            resources = [
                ("tokenizers/punkt_tab", "punkt_tab"),
                ("corpora/stopwords", "stopwords"),
                ("sentiment/vader_lexicon", "vader_lexicon"),
            ]
            offline = os.getenv("NLTK_OFFLINE", "").lower() in ("1", "true", "yes")
            all_present = True
            for path, pkg in resources:
                try:
                    nltk.data.find(path)
                except LookupError:
                    if offline:
                        logger.warning(f"NLTK package '{pkg}' missing while NLTK_OFFLINE=1.")
                        all_present = False
                        continue
                    try:
                        nltk.download(pkg, quiet=True)
                        nltk.data.find(path)
                    except Exception as dl_exc:
                        logger.warning(f"Could not download NLTK package '{pkg}': {dl_exc}")
                        all_present = False
            _CACHE["nltk_ready"] = all_present
            return all_present
        except Exception as exc:
            logger.warning(f"NLTK initialization failed: {exc}")
            _CACHE["nltk_ready"] = False
            return False


def get_sklearn_models() -> Optional[Dict[str, Any]]:
    """
    Train and cache scikit-learn classification models:
    - Uses dense FastEmbed MiniLM ONNX embeddings + LogisticRegression when available
      for far stronger generalization on unseen/paraphrased real-world startup text.
    - Automatically falls back to TF-IDF + LogisticRegression if embeddings are unavailable.
    """
    if "sklearn" in _CACHE:
        return _CACHE["sklearn"]
    with _LOCK:
        if "sklearn" in _CACHE:
            return _CACHE["sklearn"]
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.linear_model import LogisticRegression
            from sklearn.pipeline import Pipeline

            cat_texts = [t for t, _ in CATEGORY_TRAINING_DATA]
            cat_labels = [y for _, y in CATEGORY_TRAINING_DATA]

            int_texts = [t for t, _ in INTENT_TRAINING_DATA]
            int_labels = [y for _, y in INTENT_TRAINING_DATA]

            q_texts = [t for t, _ in QUALITY_TRAINING_DATA]
            q_labels = [y for _, y in QUALITY_TRAINING_DATA]

            st_bundle = get_sentence_transformer()
            if st_bundle is not None:
                model = st_bundle["model"]

                cat_X = model.encode(cat_texts, normalize_embeddings=True)
                category_clf = LogisticRegression(max_iter=1000, C=5.0)
                category_clf.fit(cat_X, cat_labels)

                int_X = model.encode(int_texts, normalize_embeddings=True)
                intent_clf = LogisticRegression(max_iter=1000, C=5.0)
                intent_clf.fit(int_X, int_labels)

                q_X = model.encode(q_texts, normalize_embeddings=True)
                quality_clf = LogisticRegression(max_iter=1000, C=4.0)
                quality_clf.fit(q_X, q_labels)

                bundle = {
                    "feature_mode": "sentence_embeddings",
                    "category_clf": category_clf,
                    "intent_clf": intent_clf,
                    "quality_clf": quality_clf,
                }
            else:
                category_clf = Pipeline([
                    ("tfidf", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, stop_words="english")),
                    ("clf", LogisticRegression(max_iter=1000, C=3.0)),
                ])
                category_clf.fit(cat_texts, cat_labels)

                intent_clf = Pipeline([
                    ("tfidf", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, stop_words="english")),
                    ("clf", LogisticRegression(max_iter=1000, C=3.0)),
                ])
                intent_clf.fit(int_texts, int_labels)

                quality_clf = Pipeline([
                    ("tfidf", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)),
                    ("clf", LogisticRegression(max_iter=1000, C=2.5)),
                ])
                quality_clf.fit(q_texts, q_labels)

                bundle = {
                    "feature_mode": "tfidf",
                    "category_clf": category_clf,
                    "intent_clf": intent_clf,
                    "quality_clf": quality_clf,
                }

            _CACHE["sklearn"] = bundle
            return bundle
        except Exception as exc:
            logger.warning(f"scikit-learn models init failed: {exc}")
            _CACHE["sklearn"] = None
            return None


def get_gensim_assets() -> Optional[Dict[str, Any]]:
    """Build and cache Gensim Dictionary, TF-IDF, LSI, and Similarity index over startup archetypes."""
    if "gensim" in _CACHE:
        return _CACHE["gensim"]
    with _LOCK:
        if "gensim" in _CACHE:
            return _CACHE["gensim"]
        try:
            from gensim import corpora, models, similarities
            from gensim.utils import simple_preprocess
            from gensim.parsing.preprocessing import STOPWORDS

            corpus_tokens = []
            for arch in STARTUP_ARCHETYPES:
                doc_text = f"{arch['label']} {arch['description']}"
                tokens = [t for t in simple_preprocess(doc_text, deacc=True) if t not in STOPWORDS and len(t) > 2]
                corpus_tokens.append(tokens)

            dictionary = corpora.Dictionary(corpus_tokens)
            bow_corpus = [dictionary.doc2bow(tokens) for tokens in corpus_tokens]
            tfidf = models.TfidfModel(bow_corpus)
            tfidf_corpus = tfidf[bow_corpus]

            num_topics = min(6, len(STARTUP_ARCHETYPES))
            lsi = models.LsiModel(tfidf_corpus, id2word=dictionary, num_topics=num_topics)
            lsi_corpus = lsi[tfidf_corpus]
            sim_index = similarities.MatrixSimilarity(lsi_corpus, num_features=num_topics)

            assets = {
                "dictionary": dictionary,
                "tfidf": tfidf,
                "lsi": lsi,
                "sim_index": sim_index,
                "bow_corpus": bow_corpus,
                "corpus_tokens": corpus_tokens,
            }
            _CACHE["gensim"] = assets
            return assets
        except Exception as exc:
            logger.warning(f"Gensim assets init failed: {exc}")
            _CACHE["gensim"] = None
            return None


def get_sentence_transformer():
    """Load all-MiniLM-L6-v2 via FastEmbed (ONNX Runtime, no PyTorch) and precompute archetype embeddings."""
    if "st_bundle" in _CACHE:
        return _CACHE["st_bundle"]
    with _LOCK:
        if "st_bundle" in _CACHE:
            return _CACHE["st_bundle"]
        try:
            from fastembed import TextEmbedding

            cache_dir = os.getenv("FASTEMBED_CACHE_PATH", "").strip() or None
            offline = (
                os.getenv("FASTEMBED_OFFLINE", "").strip().lower() in ("1", "true", "yes")
                or os.getenv("HF_HUB_OFFLINE", "").strip().lower() in ("1", "true", "yes")
            )
            threads = max(1, int(os.getenv("FASTEMBED_THREADS", "1")))
            batch_size = max(1, int(os.getenv("FASTEMBED_BATCH_SIZE", "16")))

            raw_model = TextEmbedding(
                model_name=_EMBEDDING_MODEL_NAME,
                cache_dir=cache_dir,
                threads=threads,
                providers=["CPUExecutionProvider"],
                cuda=False,
                local_files_only=offline,
                enable_cpu_mem_arena=False,
            )
            model = _FastEmbedAdapter(raw_model, batch_size=batch_size)
            arch_texts = [
                f"{arch['label']}: {arch['description']}" for arch in STARTUP_ARCHETYPES
            ]
            arch_embeddings = model.encode(arch_texts, normalize_embeddings=True)
            bundle = {
                "backend": "fastembed_onnx",
                "model_name": _EMBEDDING_MODEL_NAME,
                "model": model,
                "archetype_embeddings": arch_embeddings,
            }
            _CACHE["st_bundle"] = bundle
            return bundle
        except Exception as exc:
            logger.warning(f"FastEmbed MiniLM load failed: {exc}")
            _CACHE["st_bundle"] = None
            return None
