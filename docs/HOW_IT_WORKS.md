# How it works — the slow-motion version

This document explains what happens between pressing Enter and seeing an
answer. It assumes you have read the main `README.md` and maybe run the agent
once.

---

## 1. The cast of characters

| Piece | File | Job |
|---|---|---|
| Settings | `src/config.py` | Reads `.env`, holds model name and limits |
| Client | `src/ollama_client.py` | Sends HTTP requests to Ollama |
| Tools | `src/tools.py` | Python functions the model may ask for |
| Agent | `src/agent.py` | Runs the think → act → observe loop |
| CLI | `src/cli.py` | Reads your text, prints the answer |
| Ollama | separate program | Loads the model and generates tokens |
| Model | `qwen2:7b` | Predicts the next token, over and over |

The most important sentence in this whole project:

> **The model does not run code. It writes a request for a tool, and your
> Python code decides whether and how to run it.**

That separation is what makes agents safe *and* dangerous. Safe, because you
control the tools. Dangerous, because a clever prompt can ask for a tool you
did not intend to expose.

---

## 2. What the model actually is

A large language model is a **next-token predictor**. You give it a sequence
of tokens; it produces a probability for every possible next token; one is
sampled; then the process repeats.

- A **token** is a chunk of text, often a word piece. In English, roughly
  1 token ≈ 0.75 words.
- The **context window** is the maximum number of tokens the model can look
  at in one request. `qwen2:7b` supports 32,768 tokens.
- The conversation, the system prompt, **and the tool schemas** all count
  toward that window.
- The model has **no memory between requests**. Every request must include
  the whole conversation again. This is why `agent.py` rebuilds `messages`
  each time.

Ollama applies the model's **chat template** behind the scenes, turning your
list of role/content messages into the special format the model was trained
on. You do not have to format it yourself.

---

## 3. One request in slow motion

Suppose you run:

```powershell
python -m src "What is 17 * 23? Use the calculator."
```

### Request 1 — the agent introduces itself and the tools

`OllamaClient.chat()` sends roughly this JSON to
`POST http://localhost:11434/api/chat`:

```json
{
  "model": "qwen2:7b",
  "stream": false,
  "options": { "temperature": 0.2 },
  "messages": [
    {
      "role": "system",
      "content": "You are Study Buddy, a friendly tutor ..."
    },
    {
      "role": "user",
      "content": "What is 17 * 23? Use the calculator."
    }
  ],
  "tools": [
    {
      "type": "function",
      "function": {
        "name": "calculator",
        "description": "Evaluate a basic arithmetic expression exactly ...",
        "parameters": {
          "type": "object",
          "properties": {
            "expression": { "type": "string" }
          },
          "required": ["expression"]
        }
      }
    }
  ]
}
```

The real `tools` array contains all five tools. Only one is shown here.

### Response 1 — the model asks for a tool

```json
{
  "model": "qwen2:7b",
  "message": {
    "role": "assistant",
    "content": "",
    "tool_calls": [
      {
        "function": {
          "name": "calculator",
          "arguments": { "expression": "17 * 23" }
        }
      }
    ]
  },
  "done": true
}
```

Notice: `content` is empty. The model is not answering yet; it is asking.

### Your code acts

`agent.py` sees `tool_calls`, takes the first one, and calls:

```python
call_tool("calculator", {"expression": "17 * 23"})
```

That looks up the function in `TOOL_FUNCTIONS`, runs it, and returns `"391"`.

### Request 2 — the conversation plus the tool result

```json
{
  "model": "qwen2:7b",
  "stream": false,
  "messages": [
    { "role": "system", "content": "You are Study Buddy ..." },
    { "role": "user", "content": "What is 17 * 23? Use the calculator." },
    {
      "role": "assistant",
      "content": "",
      "tool_calls": [
        {
          "function": {
            "name": "calculator",
            "arguments": { "expression": "17 * 23" }
          }
        }
      ]
    },
    {
      "role": "tool",
      "content": "391",
      "tool_name": "calculator"
    }
  ],
  "tools": [ ... same schemas ... ]
}
```

Two details matter:

1. The assistant's tool request is **kept in the history**. The model needs to
   see what it asked for.
2. The tool result is a **new message with role `tool`**. It is not faked or
   merged into the user message.

### Response 2 — the final answer

```json
{
  "message": {
    "role": "assistant",
    "content": "The result of 17 multiplied by 23 is 391."
  },
  "done": true
}
```

No `tool_calls` this time, so the loop stops and the CLI prints the content.

---

## 4. Message roles

Ollama accepts four roles. Using the wrong one is the most common beginner bug.

| Role | Who writes it | Purpose |
|---|---|---|
| `system` | Your program | Rules and personality. Sent first, every time. |
| `user` | The human | The question or instruction. |
| `assistant` | The model | Its reply, possibly including `tool_calls`. |
| `tool` | Your program | The result of a tool the model requested. |

A tool message also carries `tool_name`, so the model knows which request the
result belongs to. This matters when several tools are called at once.

---

## 5. The tool schema, field by field

Every tool has two halves: a schema for the model and a function for Python.

```json
{
  "type": "function",
  "function": {
    "name": "save_note",
    "description": "Save a short study note so it can be read later.",
    "parameters": {
      "type": "object",
      "properties": {
        "title": { "type": "string", "description": "Short note title." },
        "content": { "type": "string", "description": "The note itself." }
      },
      "required": ["title", "content"]
    }
  }
}
```

- `name` must match a key in `TOOL_FUNCTIONS`.
- `description` is **prompting**. A vague description means the model uses the
  tool at the wrong time. Write it like instructions to a new teammate.
- `parameters` is JSON Schema. `required` stops the model from omitting a
  field (it does not guarantee it, so the Python function still validates).
- The model sees all of this. Long descriptions eat context.

If the model calls a tool with bad arguments, `call_tool` catches the
`TypeError` and returns an error string. The model then gets a chance to fix
itself. That is why the loop can survive mistakes.

---

## 6. The loop, line by line

The real code is in `src/agent.py`. Here is the logic with the comments
stripped:

```python
messages = [{"role": "system", "content": system_prompt}]
if history:
    messages.extend(history)
messages.append({"role": "user", "content": user_message})

for step in range(1, max_steps + 1):
    reply = client.chat(messages, tools=TOOL_SCHEMAS)
    messages.append(reply)

    tool_calls = reply.get("tool_calls") or []
    if not tool_calls:
        return AgentResult(answer=reply["content"], ...)

    for call in tool_calls:
        name = call["function"]["name"]
        arguments = call["function"]["arguments"]
        result = call_tool(name, arguments)
        messages.append({
            "role": "tool",
            "content": result,
            "tool_name": name,
        })

return AgentResult(answer="I reached my step limit ...", stopped_early=True)
```

Things to notice:

- `messages` grows on every round. That is the agent's **working memory**.
- `tools=TOOL_SCHEMAS` is sent every time. Ollama is stateless.
- The loop exits in exactly two places: no tool calls, or the step limit.
- A tool error does **not** raise. It becomes a string the model can read.
- The final `AgentResult` contains the whole message list, which is useful for
  debugging or for building a UI.

---

## 7. Why a step limit?

Without one, a confused model can ask for tools forever:

```text
calculator -> error -> calculator -> error -> ...
```

`AGENT_MAX_STEPS` (default 6) is a circuit breaker. It is not a token limit;
it counts **rounds**. Each round may contain several tool calls.

If you hit the limit often, the cause is usually one of:

- the tool description is unclear,
- the tool keeps returning an error,
- the model is too small for the task,
- the question is genuinely too big and should be split.

---

## 8. Temperature, streaming, and other knobs

**Temperature** controls randomness in sampling:

- `0.0` — almost always picks the most likely token. Good for math and tools.
- `0.2` — this project's default. Predictable but not robotic.
- `0.8+` — creative, varied, more likely to wander off.

**Streaming** (`"stream": true`) sends tokens as they are generated. We use
`false` because the agent must read the *whole* message before it knows
whether there is a tool call. Streaming tool calls is possible but more
complicated; roadmap item #2 is a good exercise.

**Context length** is set by the model. Long conversations eventually get
truncated or rejected. Real apps summarize old messages; this demo does not.

---

## 9. Why the calculator does not use `eval()`

It is tempting to write:

```python
def calculator(expression):
    return str(eval(expression))   # DO NOT DO THIS
```

But `eval` runs arbitrary Python. A model (or a malicious prompt) could ask
for `__import__("os").system("del /s /q C:\\")`.

Instead, `tools.py` parses the expression into a syntax tree and walks it,
allowing only:

- numbers,
- `+ - * / // % **`,
- unary `+` and `-`,
- parentheses (handled by the parser).

Anything else raises `CalculatorError`. Exponents are capped at 100 so
`2 ** 999999` cannot freeze your machine.

This pattern — **allowlist, do not blocklist** — is the right default for any
tool that accepts model-generated input.

---

## 10. What happens when a tool fails

Example: the model calls `calculator` with `{"wrong": "2+2"}`.

1. `call_tool` looks up `calculator`.
2. `calculator(**{"wrong": "2+2"})` raises `TypeError`.
3. `call_tool` catches it and returns:
   `"Error: wrong arguments for 'calculator': ..."`
4. The agent sends that text back as a `tool` message.
5. The model reads the error and usually retries with the right field.

The program never crashes. This is a design choice: **tool errors are data**,
not exceptions, at the agent boundary. Internal bugs should still be fixed,
but a bad model request should not take down the chat.

---

## 11. Conversation history

`StudyAgent.run(history=...)` prepends previous `user` and `assistant`
messages. The CLI keeps that list and appends each exchange.

What is **not** stored in history:

- the system prompt (rebuilt every run),
- tool messages (only needed inside one run),
- tool schemas (sent fresh every request).

That keeps history small. A production agent might keep tool results too, or
summarize them. Roadmap item #12 covers persistent memory.

---

## 12. See the raw traffic yourself

Two easy ways to inspect what is really happening:

### Option A — print the payload

Add this temporary line inside `OllamaClient.chat`, just before `requests.post`:

```python
import json
print(json.dumps(payload, indent=2)[:2000])
```

Run one question and read the JSON. Remove the line afterwards.

### Option B — watch Ollama's log

Run Ollama in a terminal:

```powershell
ollama serve
```

It prints each request it receives. Keep the window open and run the agent in
another terminal.

---

## 13. Exercises (do these in order)

1. **Trace one call.** Ask a math question. Copy the tool name and arguments
   from the `[tool]` line. Find the matching schema in `tools.py`.
2. **Break a tool on purpose.** Call `calculator` with a bad argument from a
   Python shell and confirm you get an error string, not a crash.
3. **Add `count_vowels`.** Follow README section 11. Then ask for it without
   naming the tool and see whether the model finds it.
4. **Lower the step limit** to `1` and ask a question that needs two tools.
   Read the fallback answer.
5. **Change the system prompt** so the agent answers like a pirate. Notice
   that tool calling still works.
6. **Print the message list** at the end of `run()` and identify every role.

---

## 14. Where to go next

- `docs/ROADMAP.md` — 20 concrete improvements with difficulty labels.
- `docs/HUGGINGFACE_COURSE.md` — exercises mapped to the HF curriculum.
- `docs/GLOSSARY.md` — definitions of every term used here.
