"""
Embedding functions for vector storage.
"""
from typing import List, Optional
import requests


class EmbeddingService:
    def __init__(self, api_base: str, api_key: str, model_name: str):
        self.api_base = api_base.rstrip('/')
        self.api_key = api_key
        self.model_name = model_name
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def embed(self, texts: List[str]) -> List[List[float]]:
        payload = {
            "model": self.model_name,
            "input": texts
        }
        
        response = requests.post(
            f"{self.api_base}/embeddings",
            headers=self.headers,
            json=payload
        )
        response.raise_for_status()
        
        data = response.json()['data']
        return [item['embedding'] for item in sorted(data, key=lambda x: x['index'])]
    
    def embed_single(self, text: str) -> List[float]:
        return self.embed([text])[0]


_embedding_service: Optional[EmbeddingService] = None


def get_embedding_service() -> Optional[EmbeddingService]:
    global _embedding_service
    if _embedding_service is None:
        from ..config import get_settings
        settings = get_settings()
        if settings.llm.api_base and settings.llm.api_key:
            model = settings.llm.embedding_model or settings.llm.model_name
            _embedding_service = EmbeddingService(
                api_base=settings.llm.api_base,
                api_key=settings.llm.api_key,
                model_name=model
            )
    return _embedding_service


def init_embedding_service(
    api_base: str,
    api_key: str,
    model_name: str
) -> EmbeddingService:
    global _embedding_service
    _embedding_service = EmbeddingService(
        api_base=api_base,
        api_key=api_key,
        model_name=model_name
    )
    return _embedding_service
