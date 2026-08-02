"""
LiteLLM wrapper utility for multi-provider support (OpenAI, Anthropic, Groq, Ollama)
with structured parsing and intelligent fallback capabilities.
"""

import json
import os
from typing import Type, TypeVar, Dict, Any, Optional, Callable
from pydantic import BaseModel
import litellm

from config.settings import settings

T = TypeVar("T", bound=BaseModel)

class LLMService:
    def __init__(self):
        pass

    def call_structured(
        self,
        prompt: str,
        system_prompt: str,
        response_model: Type[T],
        model: Optional[str] = None,
        fallback_factory: Optional[Callable[[], T]] = None
    ) -> T:
        selected_model = model or settings.default_model

        # Attempt API call via LiteLLM
        try:
            # Add json format instruction
            schema_str = json.dumps(response_model.model_json_schema(), indent=2)
            full_system = f"{system_prompt}\n\nYou MUST return a JSON object matching this schema EXACTLY:\n{schema_str}"

            response = litellm.completion(
                model=selected_model,
                messages=[
                    {"role": "system", "content": full_system},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.3
            )
            content = response.choices[0].message.content
            parsed_json = json.loads(content)
            return response_model.model_validate(parsed_json)
        except Exception as e:
            # Fallback handling
            if fallback_factory:
                return fallback_factory()
            raise e

llm_service = LLMService()
