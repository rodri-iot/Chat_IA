from fastapi import APIRouter
from api.core.prompts import TEMPLATE, SYSTEM_PROMPT, ANSWER_INSTRUCTIONS, DEFLECT_PROMPT, EXTRACT_TEMPLATE
from api.core.schemas import ChatRequest, Answer, Citation, ExtractRequest, InvoiceFields
from api.services.llm import LLM
from api.services.rag import search
import json
from pydantic import ValidationError

router = APIRouter(prefix="/chat", tags=["chat"])
llm = LLM()

@router.post("")
def chat(req: ChatRequest) -> Answer:
    question = req.messages[-1]["content"]
    context, citations = search(question)

    if not context.strip():
        prompt = TEMPLATE.format(
            system=SYSTEM_PROMPT,
            question=question,
            context="<EMPTY>",
            instructions=DEFLECT_PROMPT
        )
        text = llm.generate_text(prompt)
        return Answer(answer=text, citations=[], no_answer=True, followups=["¿Podés indicar plan y fecha del servicio?"])

    prompt = TEMPLATE.format(
        system=SYSTEM_PROMPT,
        question=question,
        context=context,
        instructions=ANSWER_INSTRUCTIONS
    )
    text = llm.generate_text(prompt)
    return Answer(answer=text, citations=[Citation(**c) for c in citations])

@router.post("/extract")
def extract(req: ExtractRequest):
    prompt = EXTRACT_TEMPLATE.format(raw_text=req.text)
    raw = llm.generate_json(prompt)
    try:
        data = json.loads(raw)
        parsed = InvoiceFields(**data)
        return {"ok": True, "data": parsed.model_dump()}
    except (json.JSONDecodeError, ValidationError) as e:
        return {"ok": False, "error": str(e), "raw": raw}
