# Study Buddy — a tiny local AI agent

A deliberately small example agent that runs on **Ollama** (a local model on
your own computer) and uses **tools** to do real things: calculate, check the
time, and save study notes.

This repository is built as a learning project for the Hugging Face course
journey. Every file is short, commented, and explained in the docs.

> Full beginner guide is being written step by step in the commits.
> Start with `docs/HOW_IT_WORKS.md` once it appears.

## Quick start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
ollama list                 # make sure a model is installed
python -m src.cli "What is 17 * 23?"
```

More detail coming in the next commits.
