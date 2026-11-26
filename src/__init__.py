"""A tiny, beginner-friendly AI agent that runs on a local Ollama model.

The package is intentionally small so you can read every line:

    config.py        -> settings (model name, host, limits)
    ollama_client.py -> talks to Ollama over HTTP
    tools.py         -> the "hands" the agent can use
    agent.py         -> the think -> act -> observe loop
    cli.py           -> the chat interface you run in a terminal
"""

__version__ = "0.1.0"
