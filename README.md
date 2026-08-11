# Cloth Matching

A RAG-powered Python application that analyzes clothing articles and matches them into stylish outfits based on gender and style preference. Clothing images are stored in Firebase, embedded into a vector store, and queried semantically to find the best combinations.

---

## Overview

1. **Upload** clothing article images to Firebase Storage.
2. **Embed** each article (image + metadata) into a vector database.
3. **Query** the vector store with a style prompt and gender filter to retrieve the most compatible clothing combinations.
4. **Rank** results using an LLM (RAG pipeline) that evaluates whether a combination fits the chosen style.

---

## Tech Stack

| Layer | Tool |
|---|---|
| Language | Python 3.11+ |
| Image Storage | Firebase Storage |
| Database | Firebase Firestore |
| Vector Store | ChromaDB (or Pinecone) |
| Embeddings | OpenAI CLIP / text-embedding model |
| LLM / RAG | OpenAI GPT-4o or Claude |
| Framework | LangChain |

---

## Project Structure

```
cloth_matching/
├── data/                   # Local sample images for testing
├── src/
│   ├── firebase/
│   │   ├── client.py       # Firebase init and helpers
│   │   └── storage.py      # Upload/download clothing images
│   ├── embeddings/
│   │   ├── image_embedder.py   # Generate image embeddings (CLIP)
│   │   └── text_embedder.py    # Generate text embeddings for metadata
│   ├── vector_store/
│   │   └── store.py        # Vector DB operations (upsert, query)
│   ├── rag/
│   │   └── pipeline.py     # RAG pipeline — retrieval + LLM reasoning
│   └── matching/
│       └── matcher.py      # Style matching logic and scoring
├── main.py                 # Entry point
├── requirements.txt
├── .env.example
└── README.md
```

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/shafquat1/cloth_matching.git
cd cloth_matching
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

```env
# Firebase
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_STORAGE_BUCKET=your-bucket.appspot.com
FIREBASE_CREDENTIALS_PATH=path/to/serviceAccountKey.json

# OpenAI (for embeddings + LLM)
OPENAI_API_KEY=sk-...

# Vector Store (if using Pinecone)
PINECONE_API_KEY=...
PINECONE_INDEX_NAME=cloth-matching
```

### 5. Firebase Setup

1. Create a Firebase project at [console.firebase.google.com](https://console.firebase.google.com)
2. Enable **Firebase Storage** and **Firestore**
3. Download a service account key (`serviceAccountKey.json`) from Project Settings > Service Accounts
4. Set the path in your `.env`

---

## Usage

### Ingest clothing articles

Upload images and generate embeddings:

```bash
python main.py ingest --images-dir ./data/
```

### Match an outfit

```bash
python main.py match --style "casual streetwear" --gender male
```

Example output:

```
Style: casual streetwear | Gender: male

Top matches:
 1. White oversized tee + slim joggers + white sneakers  (score: 0.92)
 2. Graphic hoodie + cargo pants + chunky sneakers       (score: 0.88)
 3. Linen shirt + chinos + loafers                       (score: 0.74)
```

---

## How It Works

```
User Query (style + gender)
        │
        ▼
  Vector Store Query
  (retrieve similar clothing articles by embedding similarity)
        │
        ▼
  RAG Pipeline
  (LLM receives retrieved articles + user query as context)
        │
        ▼
  Style Evaluation
  (LLM ranks combinations and explains why they match the style)
        │
        ▼
  Ranked Outfit Suggestions
```

---

## Requirements

```
firebase-admin
langchain
langchain-openai
chromadb
openai
Pillow
python-dotenv
```

---

## Contributing

1. Fork the repo
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Commit your changes
4. Open a pull request

---

## License

MIT
