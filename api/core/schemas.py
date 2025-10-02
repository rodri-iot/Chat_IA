from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import date

class Citation(BaseModel):
    source: str
    chunk_id: str
    score: float
    text: str

class Answer(BaseModel):
    answer: str
    citations: List[Citation] = []
    no_answer: List[str] = []
    followups: List[str] = []
    safety_flags: List[str] = []


class ChatRequest(BaseModel):
    messages: List[Dict[str, str]]
    plan: Optional[str] = None
    region: Optional[str] = None

class RetrievedChunk(BaseModel):
    id: str
    text: str
    source: str
    score: float
    metadata: Dict[str, Any] = {}

class InvoiceFields(BaseModel):
    provider: str
    service_date: date
    currency: str
    amount: float
    policy_number: str

class ExtractRequest(BaseModel):
    text: str