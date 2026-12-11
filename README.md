# AI Knowledge Base

A document-grounded knowledge base for uploading PDF, DOCX, and TXT files and asking questions with traceable citations.

## Current status

Phase 1 establishes the Python package, environment-backed settings, a FastAPI application factory, and a liveness endpoint. Database access, authentication, document processing, chat, and the frontend are planned for later phases.

## Architecture plan

The target design keeps HTTP routing thin. Routers call services, services use repositories for PostgreSQL and typed provider interfaces for embeddings, vector search, and language generation. A background worker processes uploaded files outside the request lifecycle. ChromaDB stays behind a vector-store interface so it can be replaced without changing the RAG service.

~~~mermaid
flowchart LR
    UI[React and TypeScript] --> API[FastAPI API]
    API --> SVC[Application services]
    SVC --> DB[(PostgreSQL repositories)]
    SVC --> VEC[Vector-store interface]
    VEC --> CHROMA[(ChromaDB)]
    SVC --> LLM[LLM and embedding interfaces]
    LLM --> PROVIDERS[Configured providers or test mocks]
    API --> JOBS[Processing queue]
    JOBS --> WORKER[Document worker]
    WORKER --> DB
    WORKER --> VEC
~~~

### Planned project tree

~~~text
src/ai_knowledge_base/
  api/v1/            Versioned API routers
  core/              Settings, security, and logging
  db/                SQLAlchemy base and async sessions
  models/            SQLAlchemy models
  repositories/      Database queries and ownership filters
  services/          Authentication, documents, chat, and RAG logic
  workers/           Retry-safe document processing
  adapters/          ChromaDB, embeddings, and LLM implementations
  main.py            FastAPI application factory
migrations/          Alembic migrations
frontend/            React, TypeScript, and Vite application
tests/
  unit/
  integration/
~~~

The first-phase implementation creates only the package and health-check files needed to start the API. Future packages are added with their working features rather than empty placeholder modules.

## Database schema plan

| Table | Planned fields and constraints |
| --- | --- |
| users | UUID primary key, normalized unique email, Argon2 password hash, timestamps |
| documents | UUID primary key, owner foreign key, original and safe storage names, MIME type, byte size, processing status, error summary, timestamps; index by owner and status |
| conversations | UUID primary key, owner foreign key, title, timestamps; index by owner and updated time |
| messages | UUID primary key, conversation foreign key, role, content, citation metadata, created time; index by conversation and created time |

All ownership relationships are enforced in application queries as well as foreign keys. Vector records carry user and document identifiers for scoped retrieval; file paths and raw document contents are not exposed by the API.

## Development milestones

1. Workspace inspection, architecture, package scaffolding, and configuration.
2. PostgreSQL models and migrations, authentication, and authorization.
3. Validated document upload, private storage, and text extraction.
4. Chunking, embeddings, vector indexing, and retry-safe background processing.
5. Scoped retrieval, grounded responses, injection-resistant prompts, and citations.
6. Conversation history and completion of the versioned API.
7. React dashboard, upload status, chat, citations, and account views.
8. Docker, CI, security review, full test coverage, and final developer documentation.

## Local development

Python 3.13 is required. From this directory, create and activate a virtual environment, install the development dependencies, and copy the example environment file:

~~~powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
uvicorn ai_knowledge_base.main:app --reload --app-dir src
python -m pytest
~~~

The liveness endpoint is available at /api/v1/health. Interactive OpenAPI documentation is enabled in development at /docs. Database-backed readiness is added with the database phase.

The core dependencies in this phase are intentionally small. Feature-specific packages such as SQLAlchemy, Alembic, document parsers, ChromaDB, and provider SDKs will be introduced in the phases that implement them.
