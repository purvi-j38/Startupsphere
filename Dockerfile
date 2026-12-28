FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    NLTK_DATA=/app/nltk_data \
    HF_HOME=/app/.cache/huggingface \
    SENTENCE_TRANSFORMERS_HOME=/app/.cache/huggingface \
    PORT=7860

# System libraries needed for building wheels cleanly + Unicode PDF fonts (INR ₹, EUR €, arrows)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ca-certificates \
    fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

# Hugging Face Spaces runs containers as non-root UID 1000
RUN useradd -m -u 1000 appuser
WORKDIR /app

COPY requirements.txt .

# Install CPU-only PyTorch first (~200 MB instead of ~2 GB CUDA drivers),
# then keep the CPU index so dependencies never swap torch for CUDA wheels.
# Install en_core_web_sm while root since it installs into global site-packages.
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu && \
    pip install --no-cache-dir -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu && \
    python -m spacy download en_core_web_sm

# Pre-create writable app directories and download HF/NLTK caches as appuser
# (avoids doubling image layer size with a late recursive chown -R /app)
RUN mkdir -p /app/nltk_data /app/.cache/huggingface /app/media /app/staticfiles && \
    chown -R appuser:appuser /app

USER appuser

# Pre-download NLTK corpora and SentenceTransformer model at build time as appuser
RUN python -m nltk.downloader -d /app/nltk_data punkt_tab stopwords vader_lexicon && \
    python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

# Force offline model loading at runtime for fast, deterministic startups
ENV HF_HUB_OFFLINE=1 \
    TRANSFORMERS_OFFLINE=1 \
    NLTK_OFFLINE=1

COPY --chown=appuser:appuser . .
RUN sed -i 's/\r$//' /app/entrypoint.sh && chmod +x /app/entrypoint.sh

# Collect static files for WhiteNoise (DEBUG=True used only during build step; no secrets needed)
RUN DEBUG=True NLP_PREWARM_ON_STARTUP=False python manage.py collectstatic --noinput

EXPOSE 7860

HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
    CMD python -c "import os, urllib.request; port = os.getenv('PORT', '7860'); urllib.request.urlopen(f'http://127.0.0.1:{port}/healthz/', timeout=4)"

CMD ["/app/entrypoint.sh"]
