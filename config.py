"""Central application configuration.

Toggle features and define model names here so they are not hard-coded
throughout the codebase.
"""
from __future__ import annotations
import os
from dataclasses import dataclass

# Order of LLM providers you want to try (strings referencing keys in LLM_MODELS)
LLM_PROVIDER_ORDER = ["openai","gemini","groq"]

# Model names / settings per provider
LLM_MODELS = {
    "gemini": {
        "model_name": os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
    },
    "groq": {
        "model_name": os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
    },
    "openai": {
        "model_name": os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        "max_tokens": 1000,
        "temperature": 0.7,
    },
}

@dataclass
class PlotConfig:
    width: int = 800
    height: int = 500
    enable_log_auto: bool = True  # auto switch to log scale on large max_y

PLOT_CONFIG = PlotConfig()
