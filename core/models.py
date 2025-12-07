"""
Model Manager - handles multiple LLM providers
OpenAI, OpenRouter, Ollama
"""

from langchain_openai import ChatOpenAI
from langchain_community.chat_models import ChatOllama
from config.settings import MODELS, OPENAI_API_KEY, OPENROUTER_API_KEY


def get_model(model_key, temperature=0.7):
    """
    Create and return an LLM based on model_key
    
    Args:
        model_key: key from MODELS dict (e.g., 'gpt-4o-mini')
        temperature: creativity level 0-2
    
    Returns:
        LLM instance ready to use
    """
    if model_key not in MODELS:
        raise ValueError(f"Unknown model: {model_key}")
    
    config = MODELS[model_key]
    provider = config["provider"]
    model_id = config["model_id"]
    
    if provider == "openai":
        return ChatOpenAI(
            model=model_id,
            temperature=temperature,
            api_key=OPENAI_API_KEY
        )
    
    elif provider == "openrouter":
        return ChatOpenAI(
            model=model_id,
            temperature=temperature,
            api_key=OPENROUTER_API_KEY,
            base_url="https://openrouter.ai/api/v1"
        )
    
    elif provider == "ollama":
        return ChatOllama(
            model=model_id,
            temperature=temperature
        )
    
    else:
        raise ValueError(f"Unknown provider: {provider}")


def get_available_models():
    """Return list of model keys and names for dropdown"""
    return [(key, config["name"]) for key, config in MODELS.items()]


def get_model_info(model_key):
    """Get info about a specific model"""
    return MODELS.get(model_key, {})


def calculate_cost(model_key, input_tokens, output_tokens):
    """
    Calculate cost for API call
    Prices are per 1M tokens
    """
    config = MODELS.get(model_key, {})
    input_price = config.get("input_price", 0)
    output_price = config.get("output_price", 0)
    
    input_cost = (input_tokens / 1_000_000) * input_price
    output_cost = (output_tokens / 1_000_000) * output_price
    
    return input_cost + output_cost
