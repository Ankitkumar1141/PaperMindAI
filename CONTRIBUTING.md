# Contributing to PaperMindAI

Thank you for your interest in contributing to **PaperMindAI**! Whether you are fixing a bug, improving RAG grounding, adding tests, polishing accessibility, or updating documentation, your contributions are welcome.

---

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Local Development Setup](#local-development-setup)
- [Branch & Commit Conventions](#branch--commit-conventions)
- [Code Quality & Testing Checks](#code-quality--testing-checks)
- [Pull Request Process](#pull-request-process)
- [Finding Issues to Work On](#finding-issues-to-work-on)

---

## Code of Conduct

All contributors and maintainers are expected to follow our [Code of Conduct](CODE_OF_CONDUCT.md). Please keep discussions respectful, constructive, and welcoming.

---

## Getting Started

1. **Fork** the repository on GitHub (`sat-06/PaperMindAI`).
2. **Clone** your fork locally:
   ```bash
   git clone https://github.com/<your-username>/PaperMindAI.git
   cd PaperMindAI
   ```
3. **Add the upstream remote**:
   ```bash
   git remote add upstream https://github.com/sat-06/PaperMindAI.git
   ```
4. Read [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) to understand the backend, frontend, and memory-constrained AI pipeline.

---

## Local Development Setup

### Prerequisites

- Python 3.11+ (3.12 or 3.13 recommended)
- Node.js 20+ and npm
- Git
- Optional for live AI features: a Sarvam AI API key (`SARVAM_API_KEY`). **Note:** All unit/integration tests and Demo Mode run offline without an API key.

### 1. Backend Setup

```bash
cd backend
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1

pip install -r requirements-dev.txt
cp .env.example .env
```

Download and verify the quantized ONNX embedding model (~23 MB):

```bash
python scripts/download_onnx_model.py --output-dir ./models/all-MiniLM-L6-v2-onnx
```

Run database migrations (defaults to local SQLite if `DATABASE_URL` is not PostgreSQL):

```bash
python -m alembic upgrade head
```

Start the FastAPI dev server:

```bash
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend Setup

In a separate terminal:

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

The Vite dev server runs at `http://localhost:5173` and proxies `/api` requests to `http://localhost:8000`.

---

## Branch & Commit Conventions

### Branch Naming

Create a descriptive branch from the default branch before making changes:

- `feat/<short-description>` — new features or enhancements (e.g. `feat/export-bibtex-citations`)
- `fix/<short-description>` — bug fixes (e.g. `fix/rag-citation-filtering`)
- `docs/<short-description>` — documentation updates (e.g. `docs/setup-troubleshooting`)
- `test/<short-description>` — test coverage additions (e.g. `test/ocr-fallback-cases`)
- `refactor/<short-description>` — internal code cleanup without behavior changes
- `ci/<short-description>` — CI/CD workflow improvements

### Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```text
<type>(<optional-scope>): <concise imperative summary>
```

Examples:
- `fix(rag): filter out low-similarity chunks below score threshold`
- `feat(frontend): add keyboard escape handling to modal dialogs`
- `test(backend): cover malformed Sarvam JSON responses`
- `docs(readme): align tech stack table with pypdf and Sarvam Doc AI`

---

## Code Quality & Testing Checks

Please run all checks locally before opening a Pull Request:

### Backend

```bash
cd backend
ruff check app tests scripts
pytest -v
```

### Frontend

```bash
cd frontend
npm run typecheck
npm test
npm run build
```

### Important Constraints for Contributors

- **Memory Budget Awareness:** The backend targets free-tier deployment (512 MB RAM). Avoid adding heavy ML frameworks (PyTorch, Transformers, SentenceTransformers) to `requirements.txt` or eager-importing heavy libraries at app startup (`test_lazy_startup_imports_without_heavy_libs` enforces this).
- **Secrets:** Never commit `.env` files, API keys, tokens, or local database/upload artifacts.
- **User Isolation:** All database queries and FAISS vector lookups must remain strictly scoped by `user_id`.

---

## Pull Request Process

1. Ensure your branch is up to date with `upstream`.
2. Keep PRs focused and well-scoped; link the related issue (`Closes #123`).
3. Fill out the [Pull Request Template](.github/PULL_REQUEST_TEMPLATE.md).
4. Ensure all GitHub Actions CI checks pass (`Backend Lint & Test` and `Frontend Typecheck, Test & Build`).
5. Respond to maintainer review feedback promptly.

---

## Finding Issues to Work On

- Look for issues labeled **`good first issue`** if you are new to the codebase.
- Browse [docs/ROADMAP.md](docs/ROADMAP.md) for curated beginner, intermediate, and advanced contribution ideas across Backend, AI/ML, Frontend, Testing, and Documentation.
