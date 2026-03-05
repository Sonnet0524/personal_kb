"""
LLM client for internal API.
"""
from typing import Optional, List, Dict, Any, Generator
import requests


class LLMClient:
    def __init__(
        self,
        api_base: str,
        api_key: str,
        model_name: str,
        temperature: float = 0.7,
        max_tokens: int = 4096
    ):
        self.api_base = api_base.rstrip('/')
        self.api_key = api_key
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        stream: bool = False
    ) -> str:
        payload = {
            "model": self.model_name,
            "messages": messages,
            "temperature": temperature or self.temperature,
            "max_tokens": max_tokens or self.max_tokens,
            "stream": stream
        }
        
        response = requests.post(
            f"{self.api_base}/chat/completions",
            headers=self.headers,
            json=payload
        )
        response.raise_for_status()
        
        if stream:
            return self._handle_stream(response)
        else:
            return response.json()['choices'][0]['message']['content']
    
    def _handle_stream(self, response) -> Generator[str, None, None]:
        for line in response.iter_lines():
            if line:
                line = line.decode('utf-8')
                if line.startswith('data: '):
                    data = line[6:]
                    if data != '[DONE]':
                        import json
                        chunk = json.loads(data)
                        if chunk['choices'][0].get('delta', {}).get('content'):
                            yield chunk['choices'][0]['delta']['content']
    
    def complete(
        self,
        prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        messages = [{"role": "user", "content": prompt}]
        return self.chat(messages, temperature, max_tokens)
    
    def test_connection(self) -> bool:
        try:
            response = requests.get(
                f"{self.api_base}/models",
                headers=self.headers,
                timeout=5
            )
            return response.status_code == 200
        except:
            return False


_llm_client: Optional[LLMClient] = None


def get_llm_client() -> Optional[LLMClient]:
    global _llm_client
    if _llm_client is None:
        from ..config import get_settings
        settings = get_settings()
        if settings.llm.api_base and settings.llm.api_key:
            _llm_client = LLMClient(
                api_base=settings.llm.api_base,
                api_key=settings.llm.api_key,
                model_name=settings.llm.model_name,
                temperature=settings.llm.temperature,
                max_tokens=settings.llm.max_tokens
            )
    return _llm_client


def init_llm_client(
    api_base: str,
    api_key: str,
    model_name: str,
    temperature: float = 0.7,
    max_tokens: int = 4096
) -> LLMClient:
    global _llm_client
    _llm_client = LLMClient(
        api_base=api_base,
        api_key=api_key,
        model_name=model_name,
        temperature=temperature,
        max_tokens=max_tokens
    )
    return _llm_client
