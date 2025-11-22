Allergy Detection Service - FastAPI (Next.js-style src layout)
============================================================

Overview
--------
This repository is a starter production-style FastAPI project that:
- Accepts dish items and enqueues them for batch LLM-based ingredient extraction.
- Stores dish master records and restaurant-dish mappings in Postgres.
- Uses LangChain + LlamaCpp (configurable) as the LLM backend (local).
- Uses sentence-transformers for embeddings and similarity.

Quickstart (local with Docker Compose)
-------------------------------------
1. Copy .env.example to .env and fill values (DB_URL, LLM_MODEL_PATH).
2. Build and run:
   - Install deps: pip install -r requirements.txt
   - Start Postgres (example provided via docker-compose.yml)
   - Run migrations (if using alembic)
   - Start app: uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

Files & Structure
-----------------
See the `src/` directory for a Next.js-like layout (per-feature folders).

Notes
-----
- Replace LLM model path with a ggml compatible model or configure Ollama/HF.
- This package is a blueprint. For production, add proper auth, monitoring, and CI.
