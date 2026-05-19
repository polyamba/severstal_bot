from ollama import AsyncClient

from .config import OLLAMA_API_KEY

OLLAMA_CLIENT = AsyncClient(
    host="https://ollama.com",
    headers={"Authorization": f"Bearer {OLLAMA_API_KEY}"},
)

