FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    NLTK_DATA=/app/nltk_data \
    HF_HOME=/app/.cache/huggingface \
    FASTEMBED_CACHE_PATH=/app/.cache/fastembed \
    FASTEMBED_THREADS=1 \
    FASTEMBED_BATCH_SIZE=16 \
    OMP_NUM_THREADS=1 \
    OPENBLAS_NUM_THREADS=1 \
    MALLOC_ARENA_MAX=2 \
    PORT=7860

# System libraries needed for building wheels cleanly, OpenMP runtime (ONNX/scikit-learn),
# and Unicode PDF fonts (INR ₹, EUR €, arrows).
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ca-certificates \
    libgomp1 \
    fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

# Run container as non-root UID 1000
RUN useradd -m -u 1000 appuser
WORKDIR /app

COPY requirements.txt .

# Install lightweight dependencies (FastEmbed ONNX replaces PyTorch — ~1.5 GB smaller image).
# Install en_core_web_sm while root since it installs into global site-packages.
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt && \
    python -m spacy download en_core_web_sm

# Pre-create writable app directories before switching to appuser
# (avoids doubling image layer size with a late recursive chown -R /app)
RUN mkdir -p /app/nltk_data /app/.cache/huggingface /app/.cache/fastembed /app/media /app/staticfiles && \
    chown -R appuser:appuser /app

USER appuser

# Pre-download NLTK corpora and FastEmbed ONNX MiniLM model at build time as appuser
RUN python -m nltk.downloader -d /app/nltk_data punkt_tab stopwords vader_lexicon && \
    python -c "from fastembed import TextEmbedding; TextEmbedding(model_name='sentence-transformers/all-MiniLM-L6-v2', cache_dir='/app/.cache/fastembed', providers=['CPUExecutionProvider'], cuda=False)"

# Force offline model loading at runtime for fast, deterministic, leak-free startups
ENV HF_HUB_OFFLINE=1 \
    FASTEMBED_OFFLINE=1 \
    NLTK_OFFLINE=1

# Fail the build early if any NLP asset cannot load completely offline as appuser
RUN python -c "import nltk, spacy; spacy.load('en_core_web_sm'); [nltk.data.find(p) for p in ('tokenizers/punkt_tab','corpora/stopwords','sentiment/vader_lexicon')]; from fastembed import TextEmbedding; m=TextEmbedding(model_name='sentence-transformers/all-MiniLM-L6-v2', cache_dir='/app/.cache/fastembed', threads=1, providers=['CPUExecutionProvider'], cuda=False, local_files_only=True, enable_cpu_mem_arena=False); v=list(m.embed(['healthcheck'])); assert len(v)==1 and len(v[0])==384"

COPY --chown=appuser:appuser . .
RUN sed -i 's/\r$//' /app/entrypoint.sh && chmod +x /app/entrypoint.sh

# Collect static files for WhiteNoise (DEBUG=True used only during build step; no secrets needed)
RUN DEBUG=True NLP_PREWARM_ON_STARTUP=False python manage.py collectstatic --noinput

EXPOSE 7860

HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
    CMD python -c "import os, urllib.request; port = os.getenv('PORT', '7860'); urllib.request.urlopen(f'http://127.0.0.1:{port}/healthz/', timeout=4)"

CMD ["/app/entrypoint.sh"]
