# MobileVoice 🎙️

Vietnamese AI Voice Assistant Mobile App

## Overview

MobileVoice is a mobile voice assistant that lets users interact with AI using Vietnamese speech. The app records speech, transcribes it using PhoWhisper, generates AI responses via Azure OpenAI, and converts responses to speech using Piper TTS.

**Flow:** 🎤 Speak → 📝 Transcribe (STT) → 🧠 AI Response (LLM) → 🔊 Voice Reply (TTS)

## Tech Stack

| Component | Technology |
|:---|:---|
| **Mobile App** | React Native + Expo (TypeScript) |
| **Backend** | FastAPI (Python 3.11+) |
| **Speech-to-Text** | PhoWhisper (via faster-whisper) |
| **Language Model** | Azure OpenAI or Gemini (`gemini-2.5-flash`) |
| **Text-to-Speech** | Piper TTS |

## Project Structure

```
MobileVoice/
├── mobile/          # React Native (Expo) app
│   ├── app/         # Screens (Expo Router)
│   ├── components/  # UI components
│   ├── hooks/       # Custom hooks
│   ├── services/    # API client
│   ├── store/       # Zustand state
│   └── types/       # TypeScript types
├── backend/         # FastAPI server
│   ├── app/
│   │   ├── api/     # REST endpoints
│   │   ├── core/    # Config & logging
│   │   └── services/ # STT, LLM, TTS services
│   ├── Dockerfile
│   └── docker-compose.yml
└── docs/            # Documentation
```

## Quick Start

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your Azure OpenAI credentials

# Run server
python -m app.main
# or
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 2. Mobile App Setup

```bash
cd mobile

# Install dependencies
npm install

# Update server URL in constants/config.ts
# Set DEV_API_URL to your laptop's IP address

# Start Expo dev server
npm start

# Run on device/emulator
npm run ios     # iOS
npm run android # Android
```

### 3. Configure LLM Provider

Edit `backend/.env`:
```env
LLM_PROVIDER=azure
AZURE_OPENAI_API_KEY=your-key-here
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o-mini
```

To use Gemini instead:
```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=your-gemini-api-key-here
GEMINI_MODEL=gemini-2.5-flash
```

## API Endpoints

| Method | Endpoint | Description |
|:---|:---|:---|
| POST | `/api/v1/voice/process` | Full pipeline: audio → text → AI → voice |
| POST | `/api/v1/voice/transcribe` | Speech-to-Text only |
| POST | `/api/v1/voice/synthesize` | Text-to-Speech only |
| GET | `/api/v1/voice/audio/{filename}` | Get generated audio file |
| POST | `/api/v1/chat/message` | Text-only chat |
| GET | `/api/v1/health` | Health check |

## Vector Database (Milvus v2.6)

The backend uses **Milvus v2.6** for semantic vector search with the following architecture:

- **Vector DB**: Milvus v2.6.19 (Docker standalone)
- **Python SDK**: pymilvus 2.6.16
- **Embedding Model**: sentence-transformers/all-MiniLM-L6-v2 (384-dim, GPU)
- **Index Type**: AUTOINDEX with COSINE metric
- **Search Strategy**: Hybrid (vector semantic search + keyword/graph fallback)

### Configuration

Edit `backend/.env`:
```env
MILVUS_HOST=milvus
MILVUS_PORT=19530
MILVUS_COLLECTION_NAME=heritage_qa_collection
MILVUS_DIMENSION=384
EMBEDDING_MODEL_NAME=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_DEVICE=cuda
VECTOR_SEARCH_TOP_K=5
VECTOR_SEARCH_ENABLED=true
```

### Running with Docker

```bash
cd backend
docker-compose up -d
```

This starts Milvus, etcd, minio, and the backend. The knowledge base is automatically indexed into the vector store on startup.

### Graceful Fallback

If Milvus is unavailable, the system automatically falls back to keyword-based search. No crash occurs.

## License

MIT
