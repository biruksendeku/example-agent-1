# Glossary — every term in plain English

Alphabetical. Each entry is short on purpose. The "here" note tells you where
it shows up in this project.

---

**Agent** — A language model plus tools plus a loop. It can take several
steps and use outside information before answering. *Here: the whole project.*

**API** — A way for two programs to talk. Ollama exposes an HTTP API at
`http://localhost:11434`. *Here: `ollama_client.py`.*

**Argument** — A value passed to a function, for example
`{"expression": "2+2"}`. *Here: tool arguments.*

**Assistant** — The message role used for text the model produces, including
tool requests. *Here: `agent.py`.*

**Chat template** — The exact text format a model was trained on, including
special tokens. Ollama applies it for you.

**Context window** — The maximum number of tokens a model can consider at
once. `qwen2:7b` supports 32,768. Conversation, system prompt, and tool
schemas all count.

**Embedding** — A list of numbers representing the meaning of text. Similar
meanings have nearby vectors. Used for search and RAG.

**Fine-tuning** — Continuing to train a model on your own examples so it
behaves differently. Expensive compared with prompting.

**Function calling / tool calling** — The model outputs a structured request
to run a named function. It does not run the function itself.

**GGUF** — A file format for quantized models, used by Ollama and llama.cpp.

**Hallucination** — A confident but false statement. Tools and retrieval are
the usual defenses.

**HTTP** — The protocol behind web requests. `POST /api/chat` sends JSON to
Ollama.

**Inference** — Running a trained model to get output. Every chat message is
inference.

**JSON** — A text format for structured data: objects `{}`, arrays `[]`,
strings, numbers, booleans, null.

**JSON Schema** — A way to describe the shape of JSON. Tool parameters use it
so the model knows which fields are required.

**Latency** — How long a request takes. Local 7B models can take seconds per
reply on CPU.

**LLM** — Large Language Model. A next-token predictor trained on huge amounts
of text.

**LoRA** — Low-Rank Adaptation. A cheap fine-tuning method that trains a small
adapter instead of all model weights.

**Message** — One item in the conversation, with a `role` and `content`.
*Here: the list passed to `client.chat()`.*

**Model** — The trained weights plus configuration. `qwen2:7b` is a model.
*Here: chosen in `.env`.*

**Ollama** — A local program that downloads, runs, and serves models over
HTTP. *Here: the backend.*

**PEFT** — Parameter-Efficient Fine-Tuning. A Hugging Face library that
includes LoRA.

**Prompt** — The instructions and context you give the model. A *system
prompt* sets behaviour; a *user prompt* asks the question.

**Prompt injection** — An attack where untrusted text (a web page, a file)
tricks the model into ignoring its instructions or misusing tools.

**Quantization** — Storing model weights with fewer bits to save memory.
`Q4_0` in this project means roughly 4 bits per weight.

**RAG** — Retrieval-Augmented Generation. Search your documents first, put
the best chunks in the prompt, then answer. Reduces hallucination.

**Role** — One of `system`, `user`, `assistant`, `tool`. Tells the model who
is speaking.

**Sampling** — How the next token is chosen from probabilities. Temperature
and top-p control it.

**Schema** — A description of data shape. *Here: `TOOL_SCHEMAS`.*

**Seed** — A number that makes random sampling reproducible. Ollama supports
it through options; this demo does not set one.

**System prompt** — The first message, containing rules and personality.
*Here: `SYSTEM_PROMPT` in `agent.py`.*

**Temperature** — Sampling randomness. 0 = predictable, 1 = creative.
*Here: `AGENT_TEMPERATURE`.*

**Token** — A chunk of text, roughly ¾ of an English word. Models read and
write tokens, not characters.

**Tokenizer** — The program that splits text into tokens and maps them to
numbers. Hugging Face's `transformers` library ships many.

**Tool** — A function the model is allowed to request, plus its schema.
*Here: `tools.py`.*

**Tool call** — The model's structured request to run a tool, usually with a
name and arguments.

**Weights** — The learned numbers inside a model. "7B" means about seven
billion of them.

---

## Symbols you will see

| Symbol | Meaning |
|---|---|
| `{}` | JSON object (named fields) |
| `[]` | JSON array (ordered list) |
| `->` | "returns" or "leads to" |
| `#` | Comment in Python |
| `$` or `>` | Terminal prompt (do not type it) |
