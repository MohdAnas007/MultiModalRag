# Multimodal RAG Backend

A FastAPI-based Multimodal Retrieval-Augmented Generation (RAG) backend for ingesting PDF documents—extracting text, tables, and images—summarizing content, indexing embeddings in ChromaDB, and answering user queries grounded in the retrieved context.

## Features

- **Presigned S3 Uploads**: Generates AWS S3 presigned `PUT` URLs for client-side PDF uploads.
- **High-Resolution PDF Partitioning**: Uses the Unstructured API (`hi_res` strategy) to parse PDFs and extract text, tables (`infer_table_structure=True`), and image blocks (`Image`, `Table`).
- **Async LLM Summarization**: Summarizes partitioned chunks into concise paragraphs while preserving key technical details.
- **Vector Indexing**: Generates embeddings via OpenRouter (`OpenAIEmbeddings`) and persists documents, embeddings, and metadata (including `image_base64` for extracted images) in ChromaDB.
- **Grounded Q&A**: Retrieves the top 3 most relevant chunks from ChromaDB and generates answers strictly from the retrieved context.

## Tech Stack

- **API Framework**: FastAPI, Uvicorn, Pydantic
- **Cloud Storage**: AWS S3 (`boto3`)
- **Document Parsing**: Unstructured (`langchain-unstructured`)
- **LLM & Embeddings**: LangChain (`langchain-openai`), OpenRouter API
- **Vector Store**: ChromaDB (persistent local storage at `./chroma_db_storage`)

## Project Structure

```text
.
├── main.py                  # FastAPI app and API endpoints (/, /upload, /process, /query)
├── query.py                 # Query embedding and ChromaDB similarity search (handleQuery)
├── generateAiResponse.py    # Grounded LLM response generation (getAiResponse)
├── utils/
│   ├── partition.py         # PDF partitioning via Unstructured API (process_partition)
│   ├── summarize.py         # Async LLM summarization of chunks (summarize_data)
│   └── store_in_vector.py   # Embedding generation & ChromaDB persistence (store_in_vector)
├── aws.py                   # Standalone AWS S3 put/get test script
├── test.py                  # Standalone vector search & base64 image extraction test
├── test2.py                 # Standalone ChromaDB collection listing script
├── chroma_db_storage/       # Persistent ChromaDB directory
├── requirements.txt         # Python dependencies
└── .env                     # Environment variables (not committed)
```

## Setup

### 1. Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project root with the following variables:

```env
# AWS S3
AWS_REGION=your-aws-region
AWS_ACCESS_KEY_ID=your-aws-access-key-id
AWS_SECRET_ACCESS_KEY=your-aws-secret-access-key
S3_BUCKET_NAME=your-s3-bucket-name

# Unstructured API
UNSTRUCTURED_API_KEY=your-unstructured-api-key

# OpenRouter / LLM & Embeddings
OPENROUTER_API_KEY=your-openrouter-api-key
BASE_URL=https://openrouter.ai/api/v1
MODEL=your-chat-model-id
EMBEDDING_MODEL=your-embedding-model-id
```

## Running the Server

Start the FastAPI server with:

```bash
python main.py
```

The API will be available at `http://localhost:3000` (with interactive Swagger docs at `http://localhost:3000/docs`).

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
Fetches the PDF from S3 using its `key`, partitions it via Unstructured (saving `partition.json`), summarizes the extracted chunks (saving `summarized.json`), and stores the embeddings in the `zorvex-technology` ChromaDB collection.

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
Embeds the query, retrieves the top 3 matching chunks from ChromaDB, and returns a grounded answer from the LLM.

**Request Body:**
```json
{
  "query": "What are rooftop photovoltaic arrays?"
}
```

**Response:**
```json
{
  "response": "..."
}
```
