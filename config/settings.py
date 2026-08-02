import os
from pathlib import Path
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "data" / "uploads"
OUTPUT_DIR = BASE_DIR / "data" / "outputs"
CHROMA_DIR = BASE_DIR / "data" / "vectorstore"

# Ensure directories exist
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
CHROMA_DIR.mkdir(parents=True, exist_ok=True)

class Settings(BaseModel):
    app_name: str = "AI Presentation Generation Agent"
    version: str = "1.0.0"
    
    # LLM Settings via LiteLLM
    default_model: str = os.getenv("DEFAULT_LLM_MODEL", "gpt-4o-mini")
    fallback_model: str = os.getenv("FALLBACK_LLM_MODEL", "groq/llama-3.3-70b-versatile")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    
    # RAG Settings
    chunk_size: int = 800
    chunk_overlap: int = 150
    embedding_model: str = "all-MiniLM-L6-v2"
    top_k_retrieval: int = 4
    
    # Generation Settings
    default_slide_count: int = 7
    min_slide_count: int = 3
    max_slide_count: int = 15
    
    # Enable mock LLM fallback if no API keys are present
    allow_mock_fallback: bool = True

settings = Settings()
