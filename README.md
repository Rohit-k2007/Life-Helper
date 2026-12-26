# Multi-Mode AI Chatbot Backend

A FastAPI backend with Google Gemini and tenant-isolated ChromaDB retrieval.
It supports college tutoring, campus helpdesk, business support, and sales
lead workflows.

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and set `GEMINI_API_KEY`.
4. Start the API:

   ```bash
   uvicorn app.main:app --reload
   ```

The interactive API documentation is available at
`http://localhost:8000/docs`.

## API

### Health

`GET /health`

### Ingest knowledge

`POST /api/ingest` accepts `multipart/form-data` with:

- `tenant_id`: college or business identifier
- `mode`: `college_tutor`, `campus_helpdesk`, `business_support`, or
  `sales_lead`
- `file`: PDF, TXT, or MD document

The tenant and mode are used to select an isolated ChromaDB collection.

### Chat

`POST /api/chat` accepts JSON:

```json
{
  "tenant_id": "college-demo",
  "mode": "college_tutor",
  "message": "Explain the first chapter",
  "history": [
    {"role": "user", "text": "What topic are we studying?"},
    {"role": "model", "text": "We are studying cell biology."}
  ],
  "language": "English"
}
```

The response contains the Gemini reply, selected mode, and retrieved source
filenames.

## Configuration

| Variable | Purpose |
| --- | --- |
| `GEMINI_API_KEY` | Required Google Gemini API key |
| `GEMINI_MODEL` | Chat model name |
| `EMBEDDING_MODEL` | Embedding model name |
| `CHROMA_PATH` | Persistent ChromaDB directory |
| `CORS_ORIGINS` | Comma-separated frontend origins |
| `MAX_UPLOAD_BYTES` | Maximum upload size |
| `CHUNK_SIZE` | Document chunk size |
| `CHUNK_OVERLAP` | Overlap between adjacent chunks |
| `RAG_TOP_K` | Number of retrieved chunks |
