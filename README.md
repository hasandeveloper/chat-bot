
<div align="center">

# AI Chatbot Backend Service

<<<<<<< Updated upstream
### Production-grade RAG chatbot with LangGraph orchestration, incremental ingestion, and hallucination prevention
=======
## 📋 Table of Contents

- [Project Overview](#-project-overview)
- [Why This Project](#-why-this-project)
- [Architecture](#-architecture)
- [How It Works](#-how-it-works)
- [Project Structure](#-project-structure)
- [Setup Instructions](#-setup-instructions)
- [Document Ingestion](#-6-document-ingestion-s3--chromadb)
- [Chat API](#-7-chat-api)
- [Health Check](#-8-health-check)
- [Core System Design](#-core-system-design)
- [Key Features](#-key-features)
- [TODO](#-todo-roadmap)
- [Tech Stack](#-tech-stack)

---

## 📌 Project Overview
>>>>>>> Stashed changes

[![Python](https://img.shields.io/badge/Python-3.10-blue?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![LangChain](https://img.shields.io/badge/LangChain-LLM%20Orchestration-orange)](https://langchain.com/)
[![ChromaDB](https://img.shields.io/badge/VectorDB-ChromaDB-purple)](https://www.trychroma.com/)
[![LLM](https://img.shields.io/badge/LLM-OpenAI%20%7C%20Anthropic%20%7C%20Groq-black)](https://openai.com/)
[![Redis](https://img.shields.io/badge/Cache-Redis-DC382D?logo=redis&logoColor=white)](https://redis.io/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)

</div>

---

## Table of Contents

- [Project Overview](#project-overview)
- [Why This Project](#why-this-project)
- [Architecture](#architecture)
- [How It Works](#how-it-works)
- [Project Structure](#project-structure)
- [Setup Instructions](#setup-instructions)
- [Document Ingestion](#document-ingestion-s3--chromadb)
- [Chat API](#chat-api)
- [Health Check](#health-check)
- [Core System Design](#core-system-design)
- [Key Features](#key-features)
- [TODO](#todo-roadmap)
- [Tech Stack](#tech-stack)

---

## Project Overview

A **production-style AI chatbot backend** built with:

| Component | Technology |
|-----------|-----------|
| Conversation orchestration | LangGraph |
| Vector search + RAG | ChromaDB |
| LLM providers | OpenAI, Anthropic, Groq |
| API layer | FastAPI |
| Memory store | Redis |

**Capabilities:**
- Conversational memory (short-term + long-term summarization)
- Document-based Q&A via RAG
- Hallucination prevention — strict knowledge-base-only answers
- Multilingual responses (Arabic / English)
- Incremental document ingestion (only re-embeds changed chunks)

---

## Why This Project

Most chatbot APIs are stateless and can't maintain long-term context. This project solves that by combining:

- **Stateful memory** — Redis stores full history + rolling summary
- **Long-term summarization** — conversation compresses automatically
- **RAG retrieval** — answers grounded in ingested documents
- **LangGraph orchestration** — deterministic, auditable pipeline

Making it suitable for real-world SaaS and support-bot integrations.

---

## Architecture

<div align="center">

```
┌─────────────────────────────────────────────────────┐
│                   User Query                        │
└────────────────────────┬────────────────────────────┘
                         │
                         ▼
              FastAPI  POST /api/chat
                         │
                         ▼
          ┌──────────────────────────────┐
          │     LangGraph Orchestrator   │
          │                              │
          │  1. load_memory   (Redis)    │
          │  2. retrieve_context (Chroma)│
          │  3. generate_answer  (LLM)   │
          │  4. summarize                │
          │  5. store_memory  (Redis)    │
          └──────────────────────────────┘
                         │
                         ▼
                  Response to User
```

</div>

---

## How It Works

1. User sends a question via `POST /api/chat`
2. LangGraph loads conversation history from Redis
3. ChromaDB retrieves relevant document chunks (RAG)
4. A score gate filters out off-topic questions before the LLM is called
5. MMR selects the 3 most relevant, diverse chunks
6. LLM generates a final grounded answer
7. Conversation history is updated and summarized for future turns

---

## Project Structure

```
chat-bot/
├── controllers/          # Route handlers (chat, ingest endpoints)
├── middlewares/          # Rate limiting, logging setup
├── db/                   # Redis and ChromaDB clients
├── graph/
│   ├── builder.py        # LangGraph pipeline definition
│   └── nodes/            # load_memory · retrieve_context · generate_answer
│                         # summarize · store_memory
├── ingest/               # Incremental document ingestion pipeline
├── prompts/
│   ├── answer.py         # Answer generation prompt
│   └── summarize.py      # Conversation summarization prompt
├── schemas/
│   ├── chat.py           # ChatRequest schema
│   └── ingest.py         # IngestRequest schema
├── tests/                # Pytest test suite (ingest pipeline)
├── main.py               # App entrypoint
├── config.py             # Settings (pydantic-settings)
├── requirements.txt
├── requirements-dev.txt  # Test dependencies (pytest, fakeredis, responses, fpdf2)
└── docker-compose.yml
```

---

## Setup Instructions

### 1. Install Miniconda

```bash
# macOS
bash ~/Downloads/Miniconda3-*.sh
source ~/miniconda3/bin/activate
```

> Full guide: https://www.anaconda.com/docs/getting-started/miniconda/install/mac-cli-install

### 2. Create Environment

```bash
conda create -n chat-bot python=3.10
conda activate chat-bot
```

### 3. Clone and Install Dependencies

```bash
git clone https://github.com/hasandeveloper/chat-bot.git
cd chat-bot
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
cp .env.example .env
```

Key variables:

```env
# LLM
OPENAI_API_KEY=your_openai_key_here     # https://platform.openai.com/account/api-keys
LLM_PROVIDER=openai                     # openai | anthropic | groq
LLM_MODEL=gpt-4o-mini

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379

# Retrieval
RETRIEVAL_SCORE_THRESHOLD=0.3           # raise to 0.7 for stricter grounding
```

See [.env.example](.env.example) for the full list of options.

> **LangSmith (optional):** Tracing is disabled by default (`LANGSMITH_TRACING=false`). Set `LANGSMITH_TRACING=true` and add a `LANGSMITH_API_KEY` from [smith.langchain.com](https://smith.langchain.com) to enable it.

### 5. Run the Server

```bash
uvicorn main:app --reload
```

Server runs at `http://127.0.0.1:8000`

**Or run with Docker (includes Redis):**

```bash
docker-compose up --build
```

---

## Document Ingestion (S3 → ChromaDB)

### Ingest a document

```bash
curl -X POST "http://127.0.0.1:8000/api/ingest" \
  -H "Content-Type: application/json" \
  -d '{"file_name": "terms_conditions", "s3_url": "https://your-s3-url.pdf"}'
```

### Check ingest status

```bash
curl http://127.0.0.1:8000/api/ingest/status/terms_conditions
```

### List all ingested documents

```bash
curl http://127.0.0.1:8000/api/ingest/docs
```

### Delete a document

```bash
curl -X DELETE http://127.0.0.1:8000/api/ingest/terms_conditions
```

---

## Chat API

**Endpoint:** `POST /api/chat`

```bash
curl -X POST "http://127.0.0.1:8000/api/chat" \
  -H "Content-Type: application/json" \
  -H "X-User-ID: user_123" \
  -d '{"q": "what is the return policy?"}'
```

**Response:**

```json
{
  "status": "success",
  "data": "Our return policy allows returns within 30 days...",
  "sources": ["terms_conditions.pdf"]
}
```

> `X-User-ID` identifies the user session — memory is stored and loaded per user. Defaults to `anonymous` if omitted.

---

## Health Check

```bash
curl http://127.0.0.1:8000/health
```

---

## Core System Design

### Memory System

Redis stores per-user:

| Key | Content |
|-----|---------|
| Full conversation history | Last N messages |
| Rolling summary | Compressed long-term context |
| TTL | Configurable via `REDIS_TTL_SECONDS` |

---

### RAG System — Incremental Ingestion + MMR Retrieval

#### Ingestion Flow

<div align="center">

```
POST /api/ingest  { file_name, s3_url }
         │
         ▼
┌─────────────────────────────────────────────────┐
│  STEP 1 — Download                              │
│  requests.get(s3_url, stream=True)              │
│  • Enforce MAX_FILE_SIZE_MB limit               │
│  • Write to temp .pdf file on disk              │
└────────────────────┬────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────┐
│  STEP 2 — File-level dedup check                │
│  SHA-256(file) → new_file_hash                  │
│                                                 │
│  Redis: GET ingest_status:{doc_id}.file_hash    │
│  ┌─ same hash? ──────────────────────────────┐  │
│  │  return { status: "skipped",              │  │
│  │           reason: "file unchanged" }      │  │
│  └───────────────────────────────────────────┘  │
│                                                 │
│  Redis: HGET ingest:content_hashes new_hash     │
│  ┌─ hash owned by different doc? ────────────┐  │
│  │  return { status: "skipped",              │  │
│  │           reason: "duplicate content      │  │
│  │           already ingested as '{doc}'" }  │  │
│  └───────────────────────────────────────────┘  │
└────────────────────┬────────────────────────────┘
                     │  (file is new or changed)
                     ▼
┌─────────────────────────────────────────────────┐
│  STEP 3 — Parse & chunk                         │
│  PyPDFLoader  →  raw pages                      │
│  RecursiveCharacterTextSplitter                 │
│    chunk_size=800, overlap=100                  │
│    separators: [\n\n, \n, ., " ", ""]           │
│  _clean_text() — collapse extra whitespace      │
│  MD5(chunk_text) → chunk_hash per chunk         │
└────────────────────┬────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────┐
│  STEP 4 — Chunk-level diff                      │
│                                                 │
│  old_hashes = Redis SMEMBERS doc_chunks:{id}    │
│  new_hashes = set of MD5s from step 3           │
│                                                 │
│  stale = old_hashes − new_hashes                │
│    └─► delete those chunk IDs from ChromaDB     │
│                                                 │
│  fresh = new_hashes − old_hashes                │
│    └─► embed + add only these to ChromaDB       │
│                                                 │
│  unchanged = intersection → skip (no API call)  │
└────────────────────┬────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────┐
│  STEP 5 — Update Redis registry                 │
│  DEL  doc_chunks:{doc_id}                       │
│  SADD doc_chunks:{doc_id}  ← new_hashes         │
│  SADD ingest:doc_ids       ← doc_id             │
│  HDEL ingest:content_hashes old_file_hash       │
│  HSET ingest:content_hashes new_hash → doc_id   │
│  HSET ingest_status:{doc_id} status/hash/counts │
└────────────────────┬────────────────────────────┘
                     │
                     ▼
         { status: "done", added, removed, total }
```

</div>

**Redis keys used by the ingest pipeline:**

| Key | Type | Purpose |
|-----|------|---------|
| `ingest_status:{doc_id}` | Hash | Status, file hash, version, chunk counts |
| `doc_chunks:{doc_id}` | Set | MD5 hash of every chunk in the current version |
| `ingest:doc_ids` | Set | Global list of all ingested doc IDs |
| `ingest:content_hashes` | Hash | Maps `file_hash → doc_id` — catches duplicate PDFs under different names |

---

#### Retrieval — Score Gate + MMR (Hallucination Prevention)

Retrieval runs in two steps to prevent the LLM from hallucinating against weak or unrelated matches:

<div align="center">

```
User question
      │
      ▼
Step 1 — Relevance gate
similarity_search k=1  →  score < 0.3 ?
      │                         │
      │                         └──► "I don't have information about
      │                               that in our knowledge base."
      │ score ≥ 0.3
      │ (question is on-topic)
      ▼
Step 2 — MMR retrieval
max_marginal_relevance_search k=3, fetch_k=10
      │
      ▼
3 diverse, relevant chunks → LLM → grounded answer
```

</div>

**Step 1 — Score gate:** fetches the single closest chunk and checks its cosine similarity. If the best match is below `0.3`, the question is off-topic and the LLM is never called.

**Step 2 — MMR:** fetches 10 candidates and selects the 3 that are both relevant and diverse — avoiding near-duplicate paragraphs being sent to the LLM.

**ChromaDB is configured with cosine distance** (`hnsw:space: cosine`). Without this, scores are L2-based and can go negative, making the threshold meaningless.

> Threshold is configurable via `RETRIEVAL_SCORE_THRESHOLD` in `.env` (default `0.3`). Raise to `0.7` for stricter grounding, lower to `0.2` if too many valid questions are being rejected.

---

### LLM Layer

Configurable via environment variables. Each response uses:

- **Long-term memory** — rolling conversation summary from Redis
- **Short-term memory** — recent message history
- **RAG context** — retrieved document chunks
- **Language detection** — auto-responds in Arabic or English

---

## Key Features

| Feature | Status |
|---------|--------|
| Conversational memory (short + long-term via Redis) | ✅ |
| RAG retrieval with cosine score gate + MMR diversity ranking | ✅ |
| Hallucination prevention — off-topic questions blocked before LLM | ✅ |
| Citations — every answer includes source documents | ✅ |
| Conversational follow-ups — context-aware when no docs match | ✅ |
| Incremental ingestion — only re-embeds changed chunks | ✅ |
| Ingestion safeguards — dedup, size limits, status polling | ✅ |
| Global duplicate detection — same PDF under different names | ✅ |
| Rate limiting — 60 req/min per IP, Redis-backed, 429 on breach | ✅ |
| Multi-LLM support (OpenAI, Anthropic, Groq) | ✅ |
| Multilingual responses (Arabic / English auto-detected) | ✅ |
| LangGraph workflow orchestration | ✅ |
| FastAPI production API layer | ✅ |
| Dockerized with Docker Compose (Redis AOF + named volume) | ✅ |
| Structured logging — console + rotating file (logs/app.log, 10 MB) | ✅ |

---

## TODO (Roadmap)

- [ ] Guardrails
- [ ] Evaluation (RAGAS)

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI |
| LLM | OpenAI / Anthropic / Groq |
| Orchestration | LangGraph |
| Framework | LangChain |
| Vector DB | ChromaDB |
| Cache / Memory | Redis |
| Runtime | Python 3.10 |
| Container | Docker + Docker Compose |

---

<div align="center">

**Built to demonstrate production-grade AI backend engineering**

> RAG · Memory · Hallucination Prevention · LLM Orchestration

</div>
