import os
from langchain_openai import ChatOpenAI
from app.config.settings import DEEPSEEK_API_KEY, LLM_BASE_URL, LLM_MODEL

def get_chat_model():
    """
    Menginisialisasi Model DeepSeek V3 menggunakan wrapper ChatOpenAI.
    """
    if not DEEPSEEK_API_KEY:
        raise ValueError("DEEPSEEK_API_KEY belum di-set di .env!")

    # DeepSeek menggunakan format API yang sama dengan OpenAI
    # Jadi kita bisa pakai library 'ChatOpenAI' tapi diarahkan ke server DeepSeek
    llm = ChatOpenAI(
        model=LLM_MODEL,           # "deepseek-chat"
        openai_api_base=LLM_BASE_URL, # "https://api.deepseek.com"
        openai_api_key=DEEPSEEK_API_KEY,
        temperature=0,             # 0 biar jawabannya konsisten & faktual (tidak halu)
        max_tokens=None,           # Biarkan default
        timeout=None,
        max_retries=2,
    )
    
    return llm