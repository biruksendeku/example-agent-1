"""The agent loop: think -> call a tool -> observe -> repeat.

A plain chatbot answers once. An agent keeps going until it has what it
needs. The loop is short on purpose so you can trace every message.

Message roles used by Ollama:
    system    -> instructions that shape the model's behaviour
    user      -> what the human said
    assistant -> what the model said (may contain tool_calls)
    tool      -> the result of a tool the model asked for
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Callable

from .ollama_client import OllamaClient
from .tools import TOOL_SCHEMAS, call_tool

SYSTEM_PROMPT = """You are Study Buddy, a friendly tutor for a beginner working through the Hugging Face course.

Rules:
- Be concise, clear, and encouraging.
- Use a tool whenever it makes the answer more accurate: calculator for math,
  get_current_time for dates, save_note and list_notes for study notes,
  word_count for measuring text.
- Never invent a tool result.
- If a tool returns an error, explain it simply and try a different approach.
- Finish with a short, plain-language answer.
"""


@dataclass
class ToolCallRecord:
    """One tool request from the model and what happened when we ran it."""

    name: str
    arguments: dict[str, Any]
    result: str


@dataclass
class AgentResult:
    """Everything the caller might want after one `run`."""

    answer: str
    messages: list[dict[str, Any]]
    tool_calls: list[ToolCallRecord] = field(default_factory=list)
    stopped_early: bool = False


class StudyAgent:
    def __init__(
        self,
        client: OllamaClient,
        max_steps: int = 6,
        system_prompt: str = SYSTEM_PROMPT,
    ) -> None:
        self.client = client
        self.max_steps = max_steps
        self.system_prompt = system_prompt

    def run(
        self,
        user_message: str,
        history: list[dict[str, Any]] | None = None,
        on_tool_call: Callable[[ToolCallRecord], None] | None = None,
    ) -> AgentResult:
        """Answer one user message, using tools when the model asks for them.

        `history` lets you keep a conversation going. Pass the previous
        user/assistant messages (not the tool plumbing) and they are added
        before the new message.

        `on_tool_call` is an optional callback so the CLI can print each
        tool call while it happens, instead of only at the end.
        """
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": self.system_prompt}
        ]
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": user_message})

        records: list[ToolCallRecord] = []

        for _step in range(1, self.max_steps + 1):
            # 1. Ask the model what to do next.
            reply = self.client.chat(messages, tools=TOOL_SCHEMAS)
            messages.append(reply)

            tool_calls = reply.get("tool_calls") or []

            # 2. No tool calls means the model is ready to answer.
            if not tool_calls:
                answer = (reply.get("content") or "").strip()
                if not answer:
                    answer = "I do not have an answer yet. Could you rephrase?"
                return AgentResult(
                    answer=answer,
                    messages=messages,
                    tool_calls=records,
                )

            # 3. Otherwise run every requested tool and feed results back.
            for call in tool_calls:
                function = call.get("function", {})
                name = function.get("name", "")
                arguments = function.get("arguments", {})

                # Some models send arguments as a JSON string.
                if isinstance(arguments, str):
                    try:
                        arguments = json.loads(arguments)
                    except json.JSONDecodeError:
                        arguments = {"raw": arguments}
                if not isinstance(arguments, dict):
                    arguments = {"value": arguments}

                result = call_tool(name, arguments)
                record = ToolCallRecord(
                    name=name, arguments=arguments, result=result
                )
                records.append(record)

                if on_tool_call is not None:
                    on_tool_call(record)

                # The model reads this on the next loop iteration.
                messages.append(
                    {
                        "role": "tool",
                        "content": result,
                        "tool_name": name,
                    }
                )

        # 4. Safety net: never loop forever.
        return AgentResult(
            answer=(
                "I reached my step limit before finishing. Try a smaller "
                "question, or raise AGENT_MAX_STEPS in your .env file."
            ),
            messages=messages,
            tool_calls=records,
            stopped_early=True,
        )
