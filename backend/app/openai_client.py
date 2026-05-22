from typing import List

from openai import OpenAI
from .config import OPENAI_API_KEY, OPENAI_CHAT_MODEL, OPENAI_EMBEDDING_MODEL

if OPENAI_API_KEY:
    client = OpenAI(api_key=OPENAI_API_KEY)
else:
    client = None


def get_embeddings(texts: List[str]) -> List[List[float]]:
    if not OPENAI_API_KEY or client is None:
        raise RuntimeError(
            "OPENAI_API_KEY is required for OpenAI embeddings. "
            "Crea backend/.env desde backend/.env.example o exporta la variable de entorno."
        )
    response = client.embeddings.create(
        model=OPENAI_EMBEDDING_MODEL,
        input=texts,
    )
    return [item.embedding for item in response.data]


def generate_answer(question: str, context_items: List[str]) -> str:
    if not OPENAI_API_KEY or client is None:
        raise RuntimeError(
            "OPENAI_API_KEY is required for OpenAI chat completions. "
            "Crea backend/.env desde backend/.env.example o exporta la variable de entorno."
        )
    context_text = "\n\n".join(context_items)
    prompt = (
        "Eres un asistente técnico que responde preguntas sobre documentos PDF técnicos. "
        "Proporciona una respuesta concisa basada en el contexto extraído. No inventes información. "
        "Si la respuesta no está en el contexto, di que no hay información suficiente.\n\n"
        f"Contexto:\n{context_text}\n\n"
        f"Pregunta: {question}\n"
    )
    response = client.chat.completions.create(
        model=OPENAI_CHAT_MODEL,
        messages=[
            {"role": "system", "content": "Eres un asistente técnico experto en documentos PDF."},
            {"role": "user", "content": prompt},
        ],
        max_tokens=400,
        temperature=0.0,
    )
    return response.choices[0].message.content.strip()
