# Study Buddy — a tiny local AI agent (beginner edition)

[![tests](https://github.com/biruksendeku/example-agent-1/actions/workflows/tests.yml/badge.svg)](https://github.com/biruksendeku/example-agent-1/actions/workflows/tests.yml)

> A deliberately small agent you can read in one sitting. It runs on **your
> own computer** with **Ollama**, uses **tools**, and keeps **study notes**.
> Built as a learning project for the Hugging Face course journey.

---

## 1. What is this, in one paragraph?

A normal chatbot takes your question and writes an answer. An **agent** can do
more: it can *decide to use a tool*, read the tool's result, and then keep
going until the job is done. This project is the smallest honest version of
that idea:

- **Model:** `qwen2:7b`, running locally through Ollama (no API key, no cloud).
- **Tools:** a calculator, a clock, a note saver, a note reader, a word counter.
- **Loop:** the model thinks → asks for a tool → reads the result → answers.

That is it. Everything else is plumbing you are about to learn.

---

## 2. The one-sentence definition

> An **agent** is a language model that can **use tools** in a **loop** until
> it finishes a task.

Three ingredients:

| Ingredient | In this repo | Why it matters |
|---|---|---|
| A model | `qwen2:7b` via Ollama | Does the "thinking" and writes text |
| Tools | `src/tools.py` | Let the model affect the real world |
| A loop | `src/agent.py` | Lets the model use several tools in a row |

Remove any one and it stops being an agent: no model = a script, no tools =
a chatbot, no loop = a single tool call.

---

## 3. How the pieces fit together

```text
                    your question
                         |
                         v
                 +---------------+
                 |    cli.py     |  terminal input/output
                 +-------+-------+
                         |
                         v
                 +---------------+
                 |   agent.py    |  the think -> act -> observe loop
                 +---+-------+---+
                     |       |
      messages + tools |     | call_tool(name, arguments)
                     v       v
          +----------------+  +----------------+
          | ollama_client  |  |    tools.py    |
          |  (HTTP calls)  |  | calculator     |
          +-------+--------+  | clock          |
                  |           | notes          |
                  v           | word_count     |
          +----------------+  +-------+--------+
          | Ollama server  |          |
          |  qwen2:7b      |          v
          +----------------+    data/notes.json
```

The model **never runs code**. It only *asks* for a tool by name. Your Python
code checks the name, runs the matching function, and sends the result back.

---

## 4. What is Ollama?

Ollama is a free program that downloads language models and serves them on
your machine at `http://localhost:11434`. Think of it as "a local model
server". You talk to it over HTTP, exactly like a cloud API — except nothing
leaves your computer.

Useful commands:

```powershell
ollama list                 # what models do I have?
ollama pull qwen2:7b        # download a model (~4.4 GB)
ollama run qwen2:7b         # chat with it in the terminal
ollama ps                   # what is loaded in memory right now?
```

Check that it is awake:

```powershell
curl.exe http://localhost:11434/api/tags
```

---

## 5. Requirements

- **Python 3.10+** (this project was tested on Python 3.15)
- **Ollama** installed and running
- A model that supports tools — this repo uses `qwen2:7b` (~4.4 GB)
- About **8 GB of RAM** recommended for a 7B model

Verify:

```powershell
ollama --version
ollama list
python --version
```

If `qwen2:7b` is not in the list:

```powershell
ollama pull qwen2:7b
```

---

## 6. Setup (Windows PowerShell)

```powershell
cd C:\Users\hp\example-agent-1

# 1. Create an isolated Python environment
python -m venv .venv

# 2. Activate it (your prompt should now start with "(.venv)")
.\.venv\Scripts\Activate.ps1

# 3. Install the few dependencies
pip install -r requirements-dev.txt

# 4. Create your local settings file
Copy-Item .env.example .env

# 5. Check the model is installed
ollama list
```

If PowerShell blocks activation with an execution-policy error:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
ollama list
```

---

## 7. Run it

### One question, then exit

```powershell
python -m src "What is 17 * 23? Use the calculator."
```

Real output:

```text
  [tool] calculator({'expression': '17 * 23'})
         -> 391
The result of 17 multiplied by 23 is 391.
```

### Interactive chat

```powershell
python -m src
```

```text
Study Buddy - a tiny local agent
model: qwen2:7b
Type /help for commands, /exit to quit.

you> Save a note titled "HF Chapter 1" with the content: Pipelines are the easiest way to use a model.
  [tool] save_note({'title': 'HF Chapter 1', 'content': 'Pipelines are the easiest way to use a model.'})
         -> Saved note 'HF Chapter 1' (45 characters).

buddy> Your note titled "HF Chapter 1" has been saved successfully.

you> /exit
bye!
```

Commands inside the chat:

| Command | What it does |
|---|---|
| `/help` | Show the command list |
| `/reset` | Forget the current conversation |
| `/exit` or `/quit` | Leave |

Useful flags:

```powershell
python -m src --quiet "What is 2+2?"        # hide the tool trace
python -m src --model qwen2:7b              # choose a model
python -m src --host http://localhost:11434 # point at another Ollama
```

---

## 8. What just happened? The six-step trace

When you ask "What is 17 * 23?", this is the full journey:

1. **The CLI** builds an `OllamaClient` and a `StudyAgent`.
2. **The agent** sends a message list to Ollama:
   - a `system` message (behaviour rules),
   - your `user` message,
   - the **tool schemas** (a menu of available tools).
3. **The model** replies with `tool_calls` instead of an answer:
   ```json
   {"function": {"name": "calculator", "arguments": {"expression": "17 * 23"}}}
   ```
4. **Your Python code** looks up `calculator` in `TOOL_FUNCTIONS`, runs it,
   and gets `"391"`. The model did *not* run anything.
5. **The agent** appends a `tool` message with that result and asks the model
   again.
6. **The model** now has the number and writes the final answer.

If the model wants another tool, steps 3–5 repeat. The `max_steps` setting
stops it from looping forever.

---

## 9. Project map — every file explained

```text
example-agent-1/
├── .env.example          # copy to .env to change model/host/temperature
├── .gitignore            # keeps .venv, .env, and data/ out of Git
├── .github/workflows/    # GitHub Actions: runs the tests on every push
├── LICENSE               # MIT
├── README.md             # you are here
├── requirements.txt      # runtime dependencies (requests, python-dotenv)
├── requirements-dev.txt  # runtime + pytest
├── pytest.ini            # tells pytest where the code lives
├── src/
│   ├── __init__.py       # package marker + short overview
│   ├── __main__.py       # lets `python -m src` work
│   ├── config.py         # reads .env; one frozen Settings object
│   ├── ollama_client.py  # HTTP calls to Ollama (/api/chat, /api/tags)
│   ├── tools.py          # tool functions + JSON schemas + safe runner
│   ├── agent.py          # the loop, message roles, step limit
│   └── cli.py            # argument parsing and the chat prompt
├── tests/
│   ├── test_tools.py     # calculator, notes, error handling
│   └── test_agent.py     # loop tests with a fake model (no Ollama needed)
└── docs/
    ├── HOW_IT_WORKS.md   # slow-motion deep dive with real JSON
    ├── ROADMAP.md        # 20 improvements, ranked by difficulty
    ├── HUGGINGFACE_COURSE.md  # how this maps to the HF courses
    └── GLOSSARY.md       # every term a beginner needs
```

### Read in this order

1. `src/config.py` — where settings come from.
2. `src/ollama_client.py` — how we talk to the model.
3. `src/tools.py` — what the agent can do.
4. `src/agent.py` — the loop that ties it together.
5. `src/cli.py` — how you interact with it.

---

## 10. The loop, in pseudocode

```text
messages = [system prompt, user question]

repeat up to max_steps:
    reply = model(messages, tools)
    add reply to messages

    if reply has no tool calls:
        return reply.content          # done

    for each tool call:
        result = run_python_function(name, arguments)
        add {"role": "tool", "content": result} to messages

return "I hit my step limit"          # safety net
```

The real version in `src/agent.py` is about 70 lines with comments.

---

## 11. Add your own tool in four steps

Let's add `count_vowels`. This is the best first exercise because it cannot
break anything.

### Step 1 — write the function in `src/tools.py`

```python
def count_vowels(text: str) -> str:
    """Count vowels in a piece of text."""
    vowels = sum(1 for character in text.lower() if character in "aeiou")
    return f"{vowels} vowels in {len(text)} characters."
```

### Step 2 — describe it to the model (same file)

Add this inside `TOOL_SCHEMAS`:

```python
{
    "type": "function",
    "function": {
        "name": "count_vowels",
        "description": "Count how many vowels are in a piece of text.",
        "parameters": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Text to inspect."}
            },
            "required": ["text"],
        },
    },
},
```

### Step 3 — register it (same file)

Add one line to `TOOL_FUNCTIONS`:

```python
"count_vowels": count_vowels,
```

### Step 4 — restart and ask

```powershell
python -m src "How many vowels are in 'Hugging Face'? Use the tool."
```

Why four steps? The **function** is what runs, the **schema** is what the
model sees, and the **registry** is how the agent finds the function by name.
Forgetting the schema means the model never knows the tool exists.

---

## 12. Change the model or its behaviour

Edit `.env` (created from `.env.example`):

| Variable | Default | What it does |
|---|---|---|
| `OLLAMA_HOST` | `http://localhost:11434` | Where Ollama listens |
| `OLLAMA_MODEL` | `qwen2:7b` | Which model to use |
| `AGENT_TEMPERATURE` | `0.2` | 0 = predictable, 1 = creative |
| `AGENT_MAX_STEPS` | `6` | Max think→act rounds per question |

After editing `.env`, just rerun the command. No code changes needed.

---

## 13. Run the tests

```powershell
python -m pytest -q
```

```text
....................                                                     [100%]
20 passed in 0.80s
```

The tests use a **fake model**, so they run without Ollama and finish in under
a second. That is also why they work in GitHub Actions.

---

## 14. Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `Could not reach Ollama` | Server not running | Open the Ollama app or run `ollama serve` |
| `Model '...' is not installed` | Model missing | `ollama pull qwen2:7b` |
| `python` not found | Python not on PATH | Reinstall Python and tick "Add to PATH", or use `py` |
| Activation blocked in PowerShell | Execution policy | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` |
| Answers are slow | 7B model on CPU | Close other apps; try `llama3.2:3b` (tool-capable and lighter) |
| Model ignores tools | Small model / vague prompt | Say "Use the calculator tool"; lower temperature |
| Agent loops | Step limit too high or bad tool result | Lower `AGENT_MAX_STEPS`; inspect the tool output |
| Notes do not save | `data/` not writable | Check folder permissions; the app creates it automatically |
| Garbled characters | Terminal encoding | Use Windows Terminal or PowerShell 7 |

Still stuck? Run the health check directly:

```powershell
curl.exe http://localhost:11434/api/tags
ollama list
python -m pytest -q
```

---

## 15. Where this fits in the Hugging Face course

This repo is the **agent mental model** you need before the fancy parts.
Concrete links:

- **HF LLM Course, Chapter 1 (Transformers):** a model takes tokens in and
  produces tokens out. Here, Ollama does that part for you.
- **Chapter 6 (Tokenizers):** replace `word_count` with a real tokenizer count
  — see roadmap item #9.
- **Chapter 5 (Datasets) & Chapter 3 (Fine-tuning):** later, you can fine-tune
  a small model on your own notes and serve it through Ollama.
- **HF Agents Course:** tools, messages, and the loop are exactly what Units
  1–4 build. You are seeing the same ideas with fewer abstractions.

`docs/HUGGINGFACE_COURSE.md` has exercises that connect each chapter to a
small change in this repo.

---

## 16. Improvement roadmap

There are **20 numbered improvements** in `docs/ROADMAP.md`, grouped as
beginner, intermediate, and advanced. Each one says what you will learn and
what to ask for. Examples:

- **#1** Add another tool (easiest, ~15 minutes)
- **#9** Replace the word counter with a Hugging Face tokenizer (course tie-in)
- **#15** Build a Gradio interface you can put on Hugging Face Spaces
- **#18** Fine-tune a small model with LoRA and serve it locally

Pick one and say: *"implement roadmap #9"*.

---

## 17. Commit tour

The history is intentionally split into small lessons. Run:

```powershell
git log --oneline
```

```text
ci: run tests on push and pull request
chore: add MIT license
docs: add deep dive, roadmap, glossary, and HF guide
docs: write beginner-friendly README
test: cover tools and agent loop with fake model
feat: add interactive command-line chat
feat: add tool-calling agent loop
feat: add safe beginner-friendly tools
feat: add minimal Ollama chat client
chore: scaffold project and central settings
```

The newest commits appear at the top. Each one is a small, self-contained
lesson, so you can read the project as a story instead of a single dump.

Read a single commit with:

```powershell
git show <commit-hash>
```

---

## 18. Safety notes (read this once)

- **Everything is local.** Your questions and notes do not leave the machine.
- **The calculator does not use `eval()`.** It walks the Python syntax tree
  and allows only numbers and basic operators.
- **Tools can have real effects.** `save_note` writes to disk. Never connect a
  tool to email, payments, or file deletion without thinking hard.
- **Models can be tricked.** If you later add web browsing or file access,
  treat model output as untrusted input. See roadmap #19.
- **Do not expose this directly to the internet.** There is no authentication.

---

## 19. License

MIT — use it, break it, improve it.
