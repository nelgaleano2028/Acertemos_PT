import fitz
import pdfplumber
import os
import uuid
from typing import List, Dict, Any
from pathlib import Path
from .config import IMAGE_OUTPUT_DIR
from .openai_client import get_embeddings

IMAGE_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def extract_images(page: fitz.Page, page_number: int, document_name: str) -> List[Dict[str, Any]]:
    images = []
    for img_index, img in enumerate(page.get_images(full=True)):
        xref = img[0]
        base_image = page.get_image_rects(xref)
        pix = fitz.Pixmap(page.parent, xref)
        if pix.n >= 5:
            pix = fitz.Pixmap(fitz.csRGB, pix)
        image_name = f"{document_name}_page{page_number + 1}_img{img_index + 1}.png"
        image_path = IMAGE_OUTPUT_DIR / image_name
        pix.save(str(image_path))
        pix = None
        images.append({
            "image_id": str(uuid.uuid4()),
            "path": str(image_path),
            "page_number": page_number + 1,
            "document_name": document_name,
        })
    return images


def extract_text_blocks(page: fitz.Page) -> List[Dict[str, Any]]:
    blocks = []
    for block in page.get_text("dict")["blocks"]:
        if block["type"] == 0:
            text = block.get("text", "").strip()
            if not text:
                continue
            blocks.append({
                "text": text.replace("\n", " "),
                "bbox": block.get("bbox", []),
            })
    return blocks


def extract_tables(page_number: int, pdf_path: Path) -> List[str]:
    tables = []
    with pdfplumber.open(pdf_path) as pdf:
        page = pdf.pages[page_number]
        for table in page.extract_tables():
            rows = [" | ".join([cell or "" for cell in row]) for row in table]
            tables.append("\n".join(rows))
    return tables


def build_chunks(document_name: str, pdf_path: Path) -> Dict[str, Any]:
    doc = fitz.open(pdf_path)
    chunks = []
    images = []
    for page_number in range(len(doc)):
        page = doc[page_number]
        text_blocks = extract_text_blocks(page)
        page_tables = extract_tables(page_number, pdf_path)
        page_images = extract_images(page, page_number, document_name)
        images.extend(page_images)
        if text_blocks:
            for idx, block in enumerate(text_blocks):
                text = block["text"]
                if len(text) < 50:
                    continue
                chunk_id = f"{document_name}_{page_number + 1}_{idx}_{uuid.uuid4().hex[:6]}"
                metadata = {
                    "document_id": document_name,
                    "document_name": document_name,
                    "page_number": page_number + 1,
                    "chunk_id": chunk_id,
                    "image_ids": [image["image_id"] for image in page_images],
                    "has_image": len(page_images) > 0,
                }
                chunk_text = text
                if page_tables:
                    chunk_text += "\n\nTablas:\n" + "\n\n".join(page_tables)
                chunks.append({"id": chunk_id, "text": chunk_text, "metadata": metadata})
        elif page_tables:
            chunk_id = f"{document_name}_{page_number + 1}_table_{uuid.uuid4().hex[:6]}"
            metadata = {
                "document_id": document_name,
                "document_name": document_name,
                "page_number": page_number + 1,
                "chunk_id": chunk_id,
                "image_ids": [image["image_id"] for image in page_images],
                "has_image": len(page_images) > 0,
            }
            chunks.append({"id": chunk_id, "text": "\n\n".join(page_tables), "metadata": metadata})
        else:
            raw_text = page.get_text().strip()
            if raw_text:
                chunk_id = f"{document_name}_{page_number + 1}_raw_{uuid.uuid4().hex[:6]}"
                metadata = {
                    "document_id": document_name,
                    "document_name": document_name,
                    "page_number": page_number + 1,
                    "chunk_id": chunk_id,
                    "image_ids": [image["image_id"] for image in page_images],
                    "has_image": len(page_images) > 0,
                }
                chunks.append({"id": chunk_id, "text": raw_text, "metadata": metadata})
    return {"chunks": chunks, "images": images}


def ingest_pdf(pdf_path: Path) -> Dict[str, Any]:
    document_name = pdf_path.stem
    result = build_chunks(document_name, pdf_path)
    chunks = result["chunks"]
    images = result["images"]
    if not chunks:
        return {"document_id": document_name, "name": document_name, "ingested_pages": 0, "stored_chunks": 0, "images": images}
    texts = [chunk["text"] for chunk in chunks]
    embeddings = get_embeddings(texts)
    ids = [chunk["id"] for chunk in chunks]
    metadatas = [chunk["metadata"] for chunk in chunks]
    return {
        "document_id": document_name,
        "name": document_name,
        "ingested_pages": len(set(item["page_number"] for item in metadatas)),
        "stored_chunks": len(chunks),
        "chunks": chunks,
        "texts": texts,
        "embeddings": embeddings,
        "metadatas": metadatas,
        "ids": ids,
        "images": images,
    }
