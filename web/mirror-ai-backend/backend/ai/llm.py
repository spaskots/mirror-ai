# -*- coding: utf-8 -*-
from langchain_openai import ChatOpenAI
from ai.config.settings import settings

def get_llm() -> ChatOpenAI:
    return ChatOpenAI(
        temperature=settings.OPENAI_TEMPERATURE,
        model=settings.OPENAI_MODEL,
        api_key=settings.OPENAI_API_KEY,
    )
