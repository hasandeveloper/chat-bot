# PDF Ingestion Guide

This guide explains what makes a PDF ingest cleanly into this chatbot's knowledge base. Read this before adding documents — a poorly structured PDF leads to bad retrieval, hallucinations, or empty answers.

---

## How the Pipeline Works

Understanding the pipeline helps you understand why certain PDFs fail:

```
PDF file
   │
   ▼
PyPDFLoader          — extracts the text layer (fails on scanned/image PDFs)
   │
   ▼
RecursiveCharacterTextSplitter
  chunk_size=800, overlap=100
  separators: [\n\n, \n, ., " ", ""]   — prefers paragraph → line → sentence breaks
   │
   ▼
text-embedding-3-small   — each chunk becomes a vector
   │
   ▼
ChromaDB (cosine similarity)
```

Each chunk is retrieved **independently** at query time. The bot only sees 3 chunks per question, so each chunk must be self-contained and meaningful on its own.

---

## What Works Well

### Structure
| Practice | Why it helps |
|----------|-------------|
| Clear section headings followed by `\n\n` | Splitter uses paragraph breaks first — headings produce clean chunk boundaries |
| One topic per paragraph | Each chunk embeds a single idea, improving retrieval precision |
| Paragraphs of 100–300 words | Fits comfortably inside the 800-character chunk window |
| Numbered or flat bullet lists | Extracts as readable lines; nested bullets collapse poorly |
| Explicit subject in every sentence | Bot receives 3 chunks with no surrounding context — avoid heavy pronoun use ("it", "this", "they") |

### File Quality
| Practice | Why it helps |
|----------|-------------|
| Exported as text-based PDF (Word/Google Docs → Save as PDF) | `PyPDFLoader` reads the text layer directly — no OCR needed |
| Single-column layout | Multi-column PDFs extract left-to-right across columns, merging unrelated text |
| No headers/footers with page numbers | Page numbers get embedded mid-chunk (e.g. `"Page 4 of 12"` injected into a sentence) |
| UTF-8 friendly content | Ensures clean extraction for non-ASCII characters |

---

## What Breaks Ingestion

| Problem | What happens |
|---------|-------------|
| **Scanned PDF (image-only)** | `PyPDFLoader` extracts empty strings → zero chunks stored, status `done` with `total=0` |
| **Multi-column layout** | Columns merged mid-sentence → incoherent chunks, poor retrieval scores |
| **Tables for key information** | Extracted as tab/space-separated fragments, not readable sentences |
| **Dense paragraphs over 1000 characters** | Splitter falls back to cutting mid-sentence at `.` or ` ` |
| **Heavy pronoun use** | Retrieved chunk says "it applies to them" with no antecedent — LLM cannot answer correctly |
| **Password-protected PDF** | `PyPDFLoader` raises an exception → ingest fails, status saved as `failed` in Redis |
| **Arabic / RTL text in mixed layout** | Character order can reverse after text extraction in some PDF generators |
| **Repeated boilerplate on every page** | Headers, footers, and watermarks get chunked alongside content, diluting embedding relevance |

---

## Recommended PDF Structure

Use this structure when creating documents for ingestion:

```
Document Title

Section 1 Heading

First paragraph of section 1. Keep this to one clear topic. Write complete
sentences that make sense without needing the previous paragraph for context.

Second paragraph if needed. Each paragraph should be 100 to 300 words.

Section 2 Heading

First paragraph of section 2. Mention the subject explicitly in each paragraph
rather than using pronouns like "it" or "this policy".
```

**Key rules:**
- Separate sections with a blank line (`\n\n`) — this is the splitter's preferred break point
- Keep each paragraph focused on a single idea
- Avoid nesting: use flat lists over multi-level bullet hierarchies
- Put important facts in prose, not tables

---

## Quick Verification Before Ingesting

Run this script against any PDF before uploading to check what the pipeline will actually extract:

```python
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

pages = PyPDFLoader("your_document.pdf").load()

splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=100,
    separators=["\n\n", "\n", ".", " ", ""]
)
chunks = splitter.split_documents(pages)

print(f"Pages: {len(pages)} | Chunks: {len(chunks)}\n")
for i, chunk in enumerate(chunks[:5]):
    print(f"--- Chunk {i+1} ---")
    print(chunk.page_content[:300])
    print()
```

**Good output:** readable prose chunks, each making sense on its own.  
**Bad output:** garbled characters, merged columns, empty strings, or page-number fragments.

---

## Sample PDFs

The [`samples/`](../samples/) directory contains 5 ready-to-use example PDFs that follow all the guidelines above and ingest cleanly out of the box:

| File | Content |
|------|---------|
| `return_refund_policy.pdf` | Return eligibility, RMA process, refund timeline, exchanges |
| `shipping_policy.pdf` | Domestic and international shipping, tracking, lost parcels |
| `privacy_policy.pdf` | Data collection, usage, GDPR rights, cookies |
| `terms_and_conditions.pdf` | Platform use, pricing, intellectual property, liability |
| `customer_support_policy.pdf` | Support channels, response times, escalation process |

Use them to test the ingestion pipeline locally:

```bash
# Start the server
uvicorn main:app --reload

# Ingest a sample (replace with your actual hosted URL or local file server)
curl -X POST "http://127.0.0.1:8000/api/ingest" \
  -H "Content-Type: application/json" \
  -d '{"file_name": "return_refund_policy", "s3_url": "https://your-bucket.s3.amazonaws.com/return_refund_policy.pdf"}'

# Check ingest status
curl http://127.0.0.1:8000/api/ingest/status/return_refund_policy
```

---

## Checklist Before Uploading a PDF

- [ ] PDF was exported from a word processor (not scanned)
- [ ] Single-column layout
- [ ] No password protection
- [ ] Paragraphs are under 300 words each
- [ ] Each sentence explicitly names its subject (no dangling pronouns)
- [ ] No critical information stored only in tables
- [ ] Verified with the quick verification script above — chunks look readable
