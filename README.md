# RAG System for Technical PDFs

Sistema RAG multimodal para PDF técnicos, diseñado para:
- Ingestar texto, imágenes y tablas desde PDFs.
- Indexar contenido con embeddings.
- Responder preguntas en lenguaje natural.
- Mostrar texto relevante, imagen asociada y referencia de página/documento.

## Arquitectura
- `backend/`: FastAPI + PyMuPDF + Chroma + OpenAI embeddings + PDF extraction.
- `frontend/`: React + Vite interactivo con chat en Markdown.

## Requisitos
- Python 3.11+ o 3.10
- Node.js 18+

## Instalación
1. Backend
   ```bash
   cd backend
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. Frontend
   ```bash
   cd frontend
   npm install
   ```

## Variables de entorno
Copiar `backend/.env.example` a `backend/.env` y configurar:
- `OPENAI_API_KEY`
- `OPENAI_CHAT_MODEL`
- `OPENAI_EMBEDDING_MODEL`

Si el backend lanza un error sobre `OPENAI_API_KEY`, asegúrate de que el archivo `backend/.env` existe y contiene tu clave válida.

## Uso
1. Iniciar backend:
   ```bash
   cd backend
   .\.venv\Scripts\Activate.ps1
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```
2. Iniciar frontend:
   ```bash
   cd frontend
   npm run dev
   ```

## Funcionalidad
- Subir uno o varios PDFs.
- Extraer texto, tablas e imágenes.
- Realizar consultas en lenguaje natural.
- Responder con contexto, imagen y referencia.
