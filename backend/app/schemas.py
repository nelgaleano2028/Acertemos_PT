from pydantic import BaseModel
from typing import List, Optional

class DocumentMeta(BaseModel):
    document_id: str
    name: str
    page_count: int

class IngestResult(BaseModel):
    document_id: str
    name: str
    ingested_pages: int
    stored_chunks: int

class QueryRequest(BaseModel):
    question: str
    top_k: int = 4

class QueryResponseItem(BaseModel):
    text: str
    document_id: str
    document_name: str
    page_number: int
    image_id: Optional[str] = None
    image_url: Optional[str] = None

class QueryResponse(BaseModel):
    answer: str
    evidence: List[QueryResponseItem]
