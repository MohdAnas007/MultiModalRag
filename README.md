# Multimodal RAG & AI Agent Backend

A FastAPI-based backend combining **Multimodal Retrieval-Augmented Generation (RAG)**, a **tool-calling AI agent**, **Gmail email automation**, and a **PostgreSQL-backed task scheduler**.

## Features

- **Presigned S3 Uploads**: Generates AWS S3 presigned `PUT` URLs for client-side PDF uploads.
- **High-Resolution PDF Partitioning**: Parses PDFs via the Unstructured API (`hi_res` strategy) to extract text, tables (`infer_table_structure=True`), and image blocks (`Image`, `Table`).
- **Async Summarization & Vector Indexing**: Summarizes extracted elements using an LLM via OpenRouter, embeds them with `OpenAIEmbeddings`, and stores them in ChromaDB (including `image_base64` metadata).
- **Tool-Calling AI Agent**: Routes `/query` requests through an LLM agent ([agent.py](file:///Users/anaszhcet2024/Desktop/MultimodalRag/agent.py)) equipped with tools ([tools.py](file:///Users/anaszhcet2024/Desktop/MultimodalRag/tools.py)):
  - `get_rag_response` — Retrieves relevant text chunks and images from ChromaDB and generates a multimodal answer.
  - `get_current_time` — Returns the current date and time.
  - `get_current_weather` — Fetches current weather for a city via `wttr.in`.
  - `get_send_email` — Sends formatted HTML and plain-text emails through the Gmail API.
- **User & Task Scheduling**: Stores users and scheduled email tasks in PostgreSQL via SQLAlchemy.
- **Background Scheduler**: [schedular.py](file:///Users/anaszhcet2024/Desktop/MultimodalRag/schedular.py) polls PostgreSQL every second, claims pending due tasks (`pending` → `running`), sends emails via Gmail, and updates status to `completed` or `failed`.
- **Docker Compose Support**: Runs PostgreSQL, the FastAPI API server, and the scheduler worker together.

## Tech Stack

- **API Framework**: FastAPI, Uvicorn, Pydantic
- **Cloud Storage**: AWS S3 (`boto3`)
- **Document Parsing**: Unstructured (`langchain-unstructured`)
- **LLM, Agent & Embeddings**: LangChain (`langchain-openai`, `langchain-core`), OpenRouter API
- **Vector Store**: ChromaDB (persistent local storage at `./chroma_db_storage`)
- **Database**: PostgreSQL 16, SQLAlchemy
- **Email & Auth**: Gmail API (`google-api-python-client`, `google-auth-oauthlib`)
- **Scheduling**: `schedule`
- **Containerization**: Docker, Docker Compose

## Project Structure

```text
.
├── main.py                  # FastAPI app and endpoints (/, /upload, /process, /query, /create_user, /schedule)
├── agent.py                 # Tool-calling AI agent (getToolAiresponse)
├── tools.py                 # Agent tools (RAG, time, weather, send email)
├── query.py                 # Query embedding and ChromaDB similarity search (handleQuery)
├── generateAiResponse.py    # Multimodal LLM response generation (getAiResponse)
├── emailservice.py          # Gmail API OAuth2 authentication and email sending
├── schedular.py             # Background worker polling & executing scheduled email tasks
├── db/
│   ├── database.py          # SQLAlchemy engine, SessionLocal, Base, get_db
│   ├── models.py            # ORM models (User, ScheduledTask)
│   └── classes.py           # Pydantic request schemas
├── utils/
│   ├── partition.py         # PDF partitioning via Unstructured API (process_partition)
│   ├── summarize.py         # Async LLM summarization of chunks (summarize_data)
│   ├── store_in_vector.py   # Embedding generation & ChromaDB storage (store_in_vector)
│   ├── prompts.py           # System prompt for the AI agent
│   ├── config.py            # PostgreSQL URL configuration helper
│   └── aws.py               # Standalone AWS S3 helper/test script
├── docker-compose.yml       # Services: db (Postgres 16), api (FastAPI), scheduler
├── Dockerfile               # Python 3.11-slim image definition
├── .env.example             # Environment variable template
├── requirements.txt         # Python dependencies
├── chroma_db_storage/       # Persistent ChromaDB directory
├── images/                  # Decoded images saved from RAG queries
└── test.py                  # Standalone test script
```

## Setup

### 1. Clone and configure environment variables

Copy [.env.example](file:///Users/anaszhcet2024/Desktop/MultimodalRag/.env.example) to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Required variables:
- **Unstructured API**: `UNSTRUCTURED_API_KEY`
- **OpenRouter / LLM & Embeddings**: `OPENROUTER_API_KEY`, `BASE_URL`, `MODEL`, `EMBEDDING_MODEL` (optional: `LOCAL_URL`, `HF_TOKEN`)
- **AWS S3**: `AWS_REGION`, `S3_BUCKET_NAME`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`
- **PostgreSQL**: `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `POSTGRES_HOST`, `POSTGRES_PORT`, `DATABASE_URL`

### 2. Configure Gmail API (for email sending & scheduled tasks)

Place your Google OAuth client secrets file as `credentials.json` in the project root (scope: `https://www.googleapis.com/auth/gmail.send`). On first run, `emailservice.py` generates `token.json`.

> **Note:** Do not commit `.env`, `credentials.json`, or `token.json` to version control.

## Running the Project

### Option 1: Docker Compose (Recommended)

Starts PostgreSQL (`db`), the FastAPI API (`api` on port `8000`), and the scheduler (`scheduler`):

```bash
docker compose up --build
```

Interactive Swagger docs: `http://localhost:8000/docs`

### Option 2: Run Locally

1. Create and activate a virtual environment, then install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Ensure PostgreSQL is running and `DATABASE_URL` in `.env` points to it.
3. Start the FastAPI server (runs on port `3000`):
   ```bash
   python main.py
   ```
   Interactive Swagger docs: `http://localhost:3000/docs`
4. In a separate terminal, start the background task scheduler:
   ```bash
   python schedular.py
   ```

## API Endpoints

### `GET /`
Health check endpoint.

**Response:**
```json
{
  "message": "Backend is running "
}
```

### `POST /upload`
Generates a presigned S3 `PUT` URL for uploading a PDF (`ContentType: application/pdf`).

**Request Body:**
```json
{
  "filename": "document.pdf",
  "filetype": "application/pdf"
}
```

**Response:**
```json
{
  "message": "Presigned URL generated successfully",
  "url": "https://...",
  "key": "pdf/$document.pdf"
}
```

### `POST /process`
Downloads the PDF from S3 by `key`, partitions it via Unstructured (saving `partition.json`), summarizes chunks (saving `summarized.json`), and indexes embeddings in ChromaDB (`zorvex-technology` collection).

**Request Body:**
```json
{
  "key": "pdf/$document.pdf"
}
```

**Response:**
```json
{
  "message": "processing pdf"
}
```

### `POST /query`
Sends the user query to the tool-calling AI agent (`getToolAiresponse`), which can invoke RAG retrieval, current time, weather, or email sending tools.

**Request Body:**
```json
{
  "query": "What are rooftop photovoltaic arrays?"
}
```

**Response:**
```json
{
  "response": "...",
  "image": null
}
```

> When `get_rag_response` is selected, `response` contains the returned dict (`{"response": "...", "image": [...]}` or `{"response": "...", "image": null}`).

### `POST /create_user`
Creates a user record in PostgreSQL.

**Request Body:**
```json
{
  "name": "Alice",
  "email": "alice@example.com"
}
```

**Response:**
```json
{
  "id": 1,
  "name": "Alice",
  "email": "alice@example.com"
}
```

### `POST /schedule`
Schedules a task in PostgreSQL for the background worker (`schedular.py`) to send an email when `run_at` is reached.

**Request Body:**
```json
{
  "task_name": "Project Update",
  "run_at": "2026-12-14T10:00:00Z",
  "email": "alice@example.com",
  "task_description": "Reminder to review the RAG pipeline."
}
```

**Response:**
```json
{
  "message": "Task scheduled successfully",
  "task_id": 1
}
```
