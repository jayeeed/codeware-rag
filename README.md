# RAG Chatbot

## Setup Instructions

```bash
Important_Note: .env.prod file is share as attachment on the submission email.
```

### Docker Setup (Recommended)

1. Clone the repository:
```bash
git clone https://github.com/jayeeed/codeware-rag.git
```

2. Configure `.env.prod` with these settings:
```env
# Qdrant Configuration
QDRANT_HOST="qdrant_url_here"
QDRANT_API_KEY="qdrant_api_here"
QDRANT_COLLECTION_NAME="documents"
QDRANT_VECTOR_SIZE=768

# Ollama Configuration
OLLAMA_HOST="http://localhost:11434"
OLLAMA_EMBEDDING_MODEL="embeddinggemma:latest"
OLLAMA_LLM_MODEL="granite3.1-moe:1b"

# Flow Configuration
FLOW_CONFIG_PATH="./data/codeware_bot_flow.json"

# Language Detection Configuration
DEFAULT_LANGUAGE=en
SUPPORTED_LANGUAGES=en,bn,benglish

# RAG Configuration
SIMILARITY_THRESHOLD=0.3
```

3. Start all services:
```bash
docker-compose up -d
```

4. Access the application:
- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- UI: http://localhost:8080
- Ollama: http://localhost:11434

### Local Setup

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Install and start Ollama:
```bash
ollama serve
ollama pull embeddinggemma:latest
ollama pull granite3.1-moe:1b
```

3. Start Qdrant (Docker):
```bash
docker run -p 6333:6333 qdrant/qdrant
```

4. Configure `.env.prod` with these settings:
```env
# Qdrant Configuration
QDRANT_HOST="qdrant_url_here"
QDRANT_API_KEY="qdrant_api_here"
QDRANT_COLLECTION_NAME="documents"
QDRANT_VECTOR_SIZE=768

# Ollama Configuration
OLLAMA_HOST="http://localhost:11434"
OLLAMA_EMBEDDING_MODEL="embeddinggemma:latest"
OLLAMA_LLM_MODEL="granite3.1-moe:1b"

# Flow Configuration
FLOW_CONFIG_PATH="./data/codeware_bot_flow.json"

# Language Detection Configuration
DEFAULT_LANGUAGE=en
SUPPORTED_LANGUAGES=en,bn,benglish

# RAG Configuration
SIMILARITY_THRESHOLD=0.3
```

5. Run the application:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## API Endpoints

### POST /chat
Main chat endpoint for user queries.

### Flow Matching - True

**Request:**
```json
{
    "user_id": "12345",
    "question": "আসসালামুআলাইকুম"
}
```

**Response:**
```json
{
    "answer": "Welcome to iDesk360\nPlease select your preferred service from menu.\n\nঅনুগ্রহ করে আপনার কাঙ্ক্ষিত সেবাটি মেন্যু থেকে বেছে নিন।",
    "sources": [],
    "flow_triggered": true
}
```

### Flow Matching - False

**Request**
```json
{
    "user_id": "12345",
    "question": "Tell me about jayed's skills"
}
```

**Response**
```json
{
    "answer": "Jayed Bin Jahangir has a strong skill set in backend development, particularly in Python and FastAPI. He specializes in FastAPI and Django for building scalable APIs and is proficient in Python, which he used to integrate machine learning models into production systems....",
    "sources": [
        "resume.pdf"
    ],
    "flow_triggered": false
}
```

### POST /chatbot
External chatbot flow trigger endpoint.

**Request:**
```json
{
  "user_id": "12345",
  "trigger_id": "679e564098ea05fc9dd74962_1b00adc61dff4c8a"
}
```

**Response**
```json
{
    "message": "Please select your desire service",
    "options": [
        {
            "trigger": "679e564098ea05fc9dd74964_5b703bf48a2b99f0",
            "label": "New Connection",
            "value": "679e564098ea05fc9dd74962_18d6ba2b6cc464f8",
            "type": "quickreply"
        },
        ...................
    ],
    "carousel": [],
    "end": false,
    "trigger_id": "679e564098ea05fc9dd74962_1b00adc61dff4c8a"
}
```

## Architecture Diagram

```mermaid
graph TD
    A[User Input] --> B{Flow Matching<br/>Keyword Check}
    
    B -->|Match Found| C[Trigger Flow Handler]
    C --> D[Load Flow Config]
    D --> E[Return Flow Response]
    E --> F[Send Response to User]
    
    B -->|No Match| G[LLM Decision<br/>Analyze Query]
    G --> H{Decision:<br/>DIRECT or RAG?}
    
    H -->|DIRECT| I[Direct LLM Response]
    I --> J[Generate Conversational Answer<br/>No Vector Search]
    J --> F
    
    H -->|RAG| K[RAG Pipeline Start]
    K --> L[Generate Query Embedding]
    L --> M[Vector Store Search<br/>Top 5 Results]
    M --> N[Apply Similarity Threshold<br/>Filter Results]
    N --> O{Relevant Docs<br/>Found?}
    
    O -->|Yes - Above Threshold| P[Extract Context Documents]
    P --> Q[LLM Processing with Context<br/>Generate Answer]
    Q --> R[Return Answer + Sources]
    R --> F
    
    O -->|No - Below Threshold| S[Generate Contextual Sorry Message]
    S --> T[LLM Creates Apology<br/>Acknowledges Question]
    T --> U[Return Sorry Message<br/>No Sources]
    U --> F
```
