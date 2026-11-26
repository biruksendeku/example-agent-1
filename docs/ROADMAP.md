# Improvement roadmap — 20 ways to level up

Every item is small enough to finish, big enough to teach something, and
written so you can ask for it directly:

> "Implement roadmap #9."

Work top to bottom if you are new. Commit each item separately so your GitHub
graph and your learning both grow one step at a time.

Legend: **Difficulty** (1 = easiest), **Time** is a rough first attempt.

---

## Beginner

### #1 — Add one more tool
**Difficulty 1 · 15 min · Learn: the tool contract**

Pick `count_vowels`, `flip_coin`, or `define_term` (a tiny hard-coded
dictionary). Add the function, the JSON schema, and the registry entry, exactly
as in README section 11.

**Done when:** you can ask for it in plain language and see `[tool]` fire.
**Ask:** "Implement roadmap #1 with a `flip_coin` tool and a test."

---

### #2 — Stream the final answer
**Difficulty 2 · 45 min · Learn: streaming vs. tool calls**

Add `stream=True` support to `OllamaClient`, but only for the **final** reply.
The tricky part: you cannot know whether a streamed reply contains a tool call
until it finishes. One approach is to keep the current non-streaming call for
tool rounds and stream only when you expect prose.

**Done when:** words appear progressively instead of all at once.
**Ask:** "Implement roadmap #2 with a `chat_stream` method."

---

### #3 — Make the terminal pleasant
**Difficulty 1 · 20 min · Learn: UX for CLIs**

Add colors (tool calls in yellow, errors in red, answers in green) and a
compact `buddy>` prefix. Keep it readable when output is piped to a file.

**Done when:** `--quiet` still prints clean text with no color codes.
**Ask:** "Implement roadmap #3 using only the standard library."

---

### #4 — Save conversation transcripts
**Difficulty 2 · 30 min · Learn: file I/O and privacy**

When a session ends, write the full exchange to
`data/transcripts/YYYY-MM-DD-HHMMSS.json`. Include tool calls and timestamps.
Add a `/save` command that does it on demand.

**Done when:** the file is valid JSON and `data/` stays git-ignored.
**Ask:** "Implement roadmap #4 with a `/save` command."

---

### #5 — Expose temperature and max steps as flags
**Difficulty 1 · 20 min · Learn: configuration precedence**

Add `--temperature` and `--max-steps` to the CLI. Precedence should be:
command-line flag > `.env` > built-in default. Print the effective values when
the session starts.

**Done when:** `python -m src --temperature 0.8 --max-steps 2` works.
**Ask:** "Implement roadmap #5 and add tests for the parser."

---

### #6 — Friendlier startup checks
**Difficulty 2 · 30 min · Learn: failure design**

If Ollama is down, print one clear paragraph, not a traceback. If the model is
missing, offer the exact `ollama pull` command. Add `--check` that runs all
health checks and exits.

**Done when:** a first-time user can fix the problem from the message alone.
**Ask:** "Implement roadmap #6 with a `--check` mode."

---

### #7 — Add `--list-tools`
**Difficulty 1 · 15 min · Learn: introspection**

Print each tool's name, description, and required parameters, then exit. This
is also a handy way to see how the model sees your tools.

**Done when:** the output is generated from `TOOL_SCHEMAS`, not hard-coded.
**Ask:** "Implement roadmap #7."

---

### #8 — Test the CLI itself
**Difficulty 2 · 30 min · Learn: testing boundaries**

Test `build_parser()` and `_model_is_installed()` without starting a server.
Add a test that a missing model returns exit code 1.

**Done when:** `pytest` still passes with no Ollama running.
**Ask:** "Implement roadmap #8 with pytest's `capsys`."

---

## Intermediate

### #9 — Count tokens with a Hugging Face tokenizer
**Difficulty 3 · 45 min · Learn: tokenization (HF Chapter 6)**

Replace `word_count` with `token_count`, using
`transformers.AutoTokenizer.from_pretrained("Qwen/Qwen2-7B")`. Compare words
vs. tokens for the same text. This is your first direct Hugging Face library
use in the project.

**Done when:** the tool reports real token counts and the test mocks the
tokenizer (so CI stays offline).
**Ask:** "Implement roadmap #9 with an offline-safe test."

---

### #10 — Add a web search tool with citations
**Difficulty 3 · 1–2 h · Learn: tools that touch the network**

Add `web_search(query)` using DuckDuckGo's HTML endpoint or a free API. Return
titles, URLs, and snippets. Teach the system prompt to cite sources.

**Done when:** answers include URLs, and failures return a clear error string.
**Ask:** "Implement roadmap #10 with rate-limit handling."

---

### #11 — RAG over your own course notes
**Difficulty 4 · 2–4 h · Learn: embeddings and retrieval**

Put your notes in `data/corpus/`. Chunk them, embed with
`sentence-transformers`, store vectors in a small local index, and add a
`search_notes(query)` tool. The agent then answers from **your** material.

**Done when:** a question about a note you wrote retrieves the right chunk.
**Ask:** "Implement roadmap #11 with a local FAISS or NumPy index."

---

### #12 — Persistent memory
**Difficulty 3 · 1–2 h · Learn: state beyond one process**

Move conversation history into SQLite. Add `/sessions`, `/load <id>`, and
`/new`. Keep a short summary of old turns so the context window does not grow
forever.

**Done when:** closing the terminal and reopening it can resume a session.
**Ask:** "Implement roadmap #12 with SQLite and a summary step."

---

### #13 — Structured traces
**Difficulty 3 · 1 h · Learn: observability**

Write one JSON line per event: request, tool call, tool result, final answer,
timings, token counts. Add a small `--trace` flag. This is how real agent
frameworks debug themselves.

**Done when:** a failed run can be reconstructed from the trace alone.
**Ask:** "Implement roadmap #13 with JSONL traces."

---

### #14 — Run independent tools in parallel
**Difficulty 4 · 1–2 h · Learn: concurrency and correctness**

When the model asks for several tools in one reply, run the independent ones
with a thread pool, preserve result order, and still return one `tool` message
per call.

**Done when:** tests prove order is preserved even when tools sleep.
**Ask:** "Implement roadmap #14 with `concurrent.futures`."

---

### #15 — Build a Gradio UI
**Difficulty 4 · 2–3 h · Learn: HF Spaces**

Wrap the agent in a Gradio chat interface. Show tool calls in a side panel.
Make it deployable to Hugging Face Spaces (remember: Spaces has no Ollama, so
you will need a hosted model or a Space with a GPU).

**Done when:** it runs locally with `python app.py` and has a README for Spaces.
**Ask:** "Implement roadmap #15 for local use first."

---

## Advanced

### #16 — Evaluation harness
**Difficulty 4 · 2–3 h · Learn: measuring quality**

Create `evals/questions.json` with expected tool names and answer facts. Run
the agent over all of them, score tool choice and final answer, and print a
table. Track scores across model changes.

**Done when:** `python -m evals.run` gives a pass/fail report.
**Ask:** "Implement roadmap #16 with 15 golden questions."

---

### #17 — Swap the backend
**Difficulty 4 · 2–4 h · Learn: provider abstraction**

Define a small `LLMBackend` interface with `chat(messages, tools)`. Implement
it for Ollama and for the Hugging Face Inference API (or a local
`transformers` pipeline). Choose with `--backend`.

**Done when:** the same agent and tools work on two backends.
**Ask:** "Implement roadmap #17 without changing `agent.py`."

---

### #18 — Fine-tune a small model with LoRA
**Difficulty 5 · a weekend · Learn: HF fine-tuning + serving**

Collect good Study Buddy conversations, format them as a dataset, fine-tune a
small model with PEFT/LoRA, merge the adapter, convert to GGUF, and import it
into Ollama. Compare it with `qwen2:7b` using the evaluation harness from #16.

**Done when:** `ollama run study-buddy` answers in your preferred style.
**Ask:** "Plan roadmap #18 step by step for a beginner."

---

### #19 — Prompt-injection and tool-safety tests
**Difficulty 4 · 2 h · Learn: adversarial thinking**

Add test prompts that try to make the agent misuse tools, leak the system
prompt, or call a tool with malicious arguments. Add guardrails: argument
validation, allowlists, confirmation for side effects, output limits.

**Done when:** the adversarial suite fails safely and documents each defense.
**Ask:** "Implement roadmap #19 with a threat model table."

---

### #20 — Package and ship
**Difficulty 4 · half a day · Learn: reproducible delivery**

Add a Dockerfile, a GitHub Actions workflow that runs tests and linting, a
`pyproject.toml` with a console script, and a tagged release. Optional: publish
to PyPI or build a standalone executable.

**Done when:** a fresh clone can run tests and the CLI with two commands.
**Ask:** "Implement roadmap #20 with GitHub Actions."

---

## How to choose

- **Just finished the README?** Start at #1, then #5, then #8.
- **Doing the Hugging Face LLM course?** Do #9 early; it makes tokenization
  concrete.
- **Doing the Hugging Face Agents course?** Do #10, #13, #14, #19.
- **Want a portfolio project?** Do #11, #15, #16, #18 in that order.

## A good commit habit

For each roadmap item:

```powershell
git checkout -b roadmap-09-tokenizer
# ... make the change, run tests ...
git add -A
git commit -m "feat: count tokens with HF tokenizer (#9)"
git checkout main
git merge --no-ff roadmap-09-tokenizer
```

Small branches and clear messages make your GitHub graph meaningful, not just
green.
