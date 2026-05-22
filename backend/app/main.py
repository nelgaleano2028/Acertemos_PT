import os
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from typing import List
from .schemas import IngestResult, QueryRequest, QueryResponse, QueryResponseItem
from .config import IMAGE_OUTPUT_DIR
from .pdf_ingest import ingest_pdf
from .openai_client import get_embeddings, generate_answer
from .vector_store import add_chunks, query_chunks

app = FastAPI(title="RAG PDF Technical QA")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

documents = {}
image_registry = {}


@app.post("/api/upload", response_model=List[IngestResult])
async def upload_pdfs(files: List[UploadFile] = File(...)):
    results = []
    upload_dir = Path("./uploaded_pdfs")
    upload_dir.mkdir(parents=True, exist_ok=True)
    for file in files:
        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Solo se aceptan archivos PDF.")
        target_path = upload_dir / file.filename
        with target_path.open("wb") as f:
            f.write(await file.read())
        ingest_info = ingest_pdf(target_path)
        if ingest_info.get("chunks"):
            add_chunks(
                ids=ingest_info["ids"],
                texts=ingest_info["texts"],
                metadatas=ingest_info["metadatas"],
                embeddings=ingest_info["embeddings"],
            )
            for chunk in ingest_info["chunks"]:
                doc_id = chunk["metadata"]["document_id"]
                documents.setdefault(doc_id, {"name": chunk["metadata"]["document_name"], "pages": set()})
                documents[doc_id]["pages"].add(chunk["metadata"]["page_number"])
        for image in ingest_info.get("images", []):
            image_registry[image["image_id"]] = image["path"]
        results.append(
            IngestResult(
                document_id=ingest_info["document_id"],
                name=ingest_info["name"],
                ingested_pages=ingest_info["ingested_pages"],
                stored_chunks=ingest_info["stored_chunks"],
            )
        )
    return results


@app.post("/api/query", response_model=QueryResponse)
async def query_question(request: QueryRequest):
    query_embedding = get_embeddings([request.question])[0]
    hits = query_chunks(query_embedding, top_k=request.top_k)
    if not hits:
        raise HTTPException(status_code=404, detail="No se encontraron fragmentos relevantes.")
    evidence = []
    for hit in hits:
        metadata = hit["metadata"]
        image_url = None
        image_id = None
        if metadata.get("image_ids"):
            first_image_id = metadata["image_ids"][0]
            if first_image_id in image_registry:
                image_id = first_image_id
                image_url = f"/api/image/{image_id}"
        evidence.append(
            QueryResponseItem(
                text=hit["text"],
                document_id=metadata["document_id"],
                document_name=metadata["document_name"],
                page_number=metadata["page_number"],
                image_id=image_id,
                image_url=image_url,
            )
        )
    context_items = [item.text for item in evidence]
    answer = generate_answer(request.question, context_items)
    return QueryResponse(answer=answer, evidence=evidence)


@app.get("/api/image/{image_id}")
async def serve_image(image_id: str):
    matching = [path for key, path in image_registry.items() if key == image_id]
    if not matching:
        raise HTTPException(status_code=404, detail="Imagen no encontrada.")
    return FileResponse(matching[0])


@app.get("/api/documents")
async def list_documents():
    return [
        {"document_id": doc_id, "name": data["name"], "pages": sorted(data["pages"])}
        for doc_id, data in documents.items()
    ]
