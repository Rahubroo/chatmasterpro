"""
Configuration for ChatMaster Pro
All settings, model configs, paths in one place
"""

import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")  
HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY")

# Available Models - add more as needed
MODELS = {
    "gpt-4o-mini": {
        "name": "GPT-4o Mini",
        "provider": "openai",
        "model_id": "gpt-4o-mini",
        "description": "Fast and cheap, good for most tasks",
        "input_price": 0.15,
        "output_price": 0.60
    },
    "gpt-4o": {
        "name": "GPT-4o",
        "provider": "openai", 
        "model_id": "gpt-4o",
        "description": "Most capable OpenAI model",
        "input_price": 2.50,
        "output_price": 10.00
    },
    "gpt-3.5-turbo": {
        "name": "GPT-3.5 Turbo",
        "provider": "openai",
        "model_id": "gpt-3.5-turbo", 
        "description": "Legacy model, still works fine",
        "input_price": 0.50,
        "output_price": 1.50
    },
    "claude-3.5-sonnet": {
        "name": "Claude 3.5 Sonnet",
        "provider": "openrouter",
        "model_id": "anthropic/claude-3.5-sonnet",
        "description": "Anthropic's best model",
        "input_price": 3.00,
        "output_price": 15.00
    },
    "llama-3.1-70b": {
        "name": "Llama 3.1 70B",
        "provider": "openrouter",
        "model_id": "meta-llama/llama-3.1-70b-instruct",
        "description": "Meta's open model via OpenRouter",
        "input_price": 0.52,
        "output_price": 0.75
    },
    "gemini-pro": {
        "name": "Gemini Pro",
        "provider": "openrouter",
        "model_id": "google/gemini-pro-1.5",
        "description": "Google's model via OpenRouter",
        "input_price": 1.25,
        "output_price": 5.00
    },
    "mistral-7b-local": {
        "name": "Mistral 7B (Local)",
        "provider": "ollama",
        "model_id": "mistral",
        "description": "Runs locally via Ollama - FREE",
        "input_price": 0,
        "output_price": 0
    },
    "llama3.2-local": {
        "name": "Llama 3.2 (Local)",
        "provider": "ollama",
        "model_id": "llama3.2",
        "description": "Meta's latest, runs locally - FREE",
        "input_price": 0,
        "output_price": 0
    }
}

# Defaults
DEFAULT_MODEL = "gpt-4o-mini"
DEFAULT_TEMPERATURE = 0.7

# Paths
DATA_DIR = "data"
SESSIONS_DIR = "data/sessions"
EXPORTS_DIR = "data/exports"
PROMPTS_FILE = "config/prompts.json"
