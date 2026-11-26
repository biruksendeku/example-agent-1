"""All tunable settings live here.

Why a separate file? So you never have to hunt through the code when you
want to change the model, the temperature, or the step limit.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# The folder that contains this project (one level above src/).
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Read the optional .env file in the project root, if it exists.
# Existing environment variables always win over values in .env.
load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    """A frozen (read-only) bundle of settings."""

    host: str = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    model: str = os.getenv("OLLAMA_MODEL", "qwen2:7b")
    temperature: float = float(os.getenv("AGENT_TEMPERATURE", "0.2"))
    max_steps: int = int(os.getenv("AGENT_MAX_STEPS", "6"))


# Import this single object wherever you need a setting.
settings = Settings()
