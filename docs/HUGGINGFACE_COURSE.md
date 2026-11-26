# This project and the Hugging Face course journey

You do not need to finish a course before using this repo. The point is to
make course ideas **concrete**. Below is a map from Hugging Face topics to
something you can touch here.

---

## 1. The big picture

The Hugging Face ecosystem has three layers that beginners often mix up:

| Layer | What it is | Where you meet it here |
|---|---|---|
| **Models** | Trained weights (Qwen, Llama, BERT, ...) | `qwen2:7b` inside Ollama |
| **Libraries** | Code to load, tokenize, train, evaluate | `transformers`, `datasets`, `peft` (roadmap) |
| **Hub / Spaces** | Sharing models, datasets, and demos | roadmap #15 (Gradio + Spaces) |

This repo starts at the **agent** layer and works downward. That is a good
order: you see why tokenization and model choice matter before studying them
in detail.

---

## 2. Map to the Hugging Face LLM course

### Chapter 1 — Transformer models
**Idea:** a model turns input tokens into output tokens.
**Here:** every `client.chat()` call is exactly that. The model is a black box
behind Ollama.
**Try:** ask a question and time it. Then run `ollama ps` while it answers.

### Chapter 2 — Using Transformers
**Idea:** pipelines and `AutoModel` load pretrained models in a few lines.
**Here:** Ollama is doing the loading for you. Roadmap #17 replaces it with a
`transformers` pipeline so you can compare.
**Try:** read `ollama show qwen2:7b` and note the architecture, parameters,
and quantization.

### Chapter 3 — Fine-tuning a pretrained model
**Idea:** adapt a model to your data.
**Here:** roadmap #18 fine-tunes a small model on Study Buddy conversations
and serves it through Ollama.
**Try:** collect 20 good question/answer pairs from your own use first.

### Chapter 5 — The Datasets library
**Idea:** standard containers for training and evaluation data.
**Here:** roadmap #16 stores evaluation questions in JSON; converting that to
a `datasets.Dataset` is a small step.
**Try:** write 10 questions with the tool you expect the agent to use.

### Chapter 6 — The Tokenizers library
**Idea:** text becomes token IDs; token counts differ from word counts.
**Here:** roadmap #9 replaces `word_count` with
`AutoTokenizer.from_pretrained("Qwen/Qwen2-7B")`.
**Try:** compare `len(text.split())` with `len(tokenizer(text)["input_ids"])`
on the same paragraph.

### Chapter 9 — Building demos with Gradio
**Idea:** turn a script into a web app and share it on Spaces.
**Here:** roadmap #15 wraps the agent in Gradio.
**Try:** sketch the UI on paper first: chat window, tool trace, reset button.

---

## 3. Map to the Hugging Face Agents course

The Agents course teaches the same loop this repo implements:

```text
thought -> action (tool) -> observation (result) -> thought -> ... -> answer
```

| Course idea | Where it lives here |
|---|---|
| System prompt / role | `SYSTEM_PROMPT` in `src/agent.py` |
| Tool definition | `TOOL_SCHEMAS` in `src/tools.py` |
| Tool execution | `call_tool()` in `src/tools.py` |
| Agent loop | `StudyAgent.run()` in `src/agent.py` |
| Step limit | `AGENT_MAX_STEPS` |
| Observations | `role: "tool"` messages |
| Evaluation | roadmap #16 |
| Frameworks (smolagents, LangGraph) | not used here on purpose — see the loop first |

After this repo, a framework will feel like convenience, not magic.

---

## 4. Eight exercises, in course order

Do them one at a time. Each ends with a commit.

### Exercise A — Tokenizer detective (Chapter 6)
Install `transformers` and `tokenizers` in the venv. Write a throwaway script
that prints the token count of your last question with the Qwen tokenizer.
Compare with `word_count`.
**Commit:** `chore: explore qwen tokenizer`

### Exercise B — System prompt experiment
Change `SYSTEM_PROMPT` so the agent is terse. Ask the same three questions.
Write down what changed and what did not.
**Commit:** `docs: record system prompt experiment`

### Exercise C — Tool description experiment
Shorten the `calculator` description to "does math". Ask a question that
needs math. Does the model still choose the tool? Restore a clear description.
**Commit:** `docs: note effect of vague tool descriptions`

### Exercise D — Temperature sweep
Run the same creative question at temperatures 0.0, 0.5, and 1.0. Save the
three answers in `docs/experiments/temperature.md`.
**Commit:** `docs: add temperature comparison`

### Exercise E — Tiny evaluation
Write 10 questions and expected tool names in JSON. Write a script that runs
them and prints a score. This is roadmap #16, but a simple version is enough.
**Commit:** `feat: add first evaluation script`

### Exercise F — RAG over your notes
Save five course notes with the agent. Then build a keyword search tool over
`data/notes.json` (no embeddings yet). Ask a question that requires the notes.
**Commit:** `feat: search saved notes`

### Exercise G — Gradio demo
Wrap the agent in a chat UI. Do not deploy yet. Add a screenshot to the README.
**Commit:** `feat: add local Gradio UI`

### Exercise H — Fine-tune and compare
Use the evaluation from Exercise E to compare `qwen2:7b` with a fine-tuned
small model. Even a modest result is a great portfolio story.
**Commit:** `docs: compare base and fine-tuned models`

---

## 5. What to write in your learning journal

For each exercise, note:

1. **What I expected.**
2. **What actually happened.**
3. **One thing I would change next time.**
4. **One term I can now explain to someone else.**

That last point is the real test. If you can explain "tool call" or "context
window" without notes, you have learned it.

---

## 6. How to show this on GitHub

- Keep the small commit history. Recruiters read it.
- Add screenshots or a short GIF to the README.
- Pin the repo on your profile.
- In the description, say: "Local AI agent on Ollama with tool calling,
  tests, and a learning roadmap."
- Link the roadmap and the Hugging Face course exercises you completed.

You do not need a huge project. A small project you understand deeply beats a
large one you copied.
