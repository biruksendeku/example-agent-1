"""The terminal chat interface.

Run a single question:
    python -m src "What is 17 * 23?"

Or start an interactive chat:
    python -m src
"""

from __future__ import annotations

import argparse
import sys
from typing import Any, Sequence

from .agent import StudyAgent, ToolCallRecord
from .config import settings
from .ollama_client import OllamaClient, OllamaError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="study-buddy",
        description="A tiny local agent that runs on Ollama.",
    )
    parser.add_argument(
        "prompt",
        nargs="*",
        help="A one-off question. Leave empty to start interactive chat.",
    )
    parser.add_argument(
        "--model",
        default=settings.model,
        help=f"Ollama model name (default: {settings.model}).",
    )
    parser.add_argument(
        "--host",
        default=settings.host,
        help=f"Ollama address (default: {settings.host}).",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Hide the tool calls and only print final answers.",
    )
    return parser


def _print_tool_call(record: ToolCallRecord) -> None:
    print(f"  [tool] {record.name}({record.arguments})")
    print(f"         -> {record.result}")


def _model_is_installed(model: str, installed: list[str]) -> bool:
    """Accept 'qwen2:7b' exactly, or 'qwen2' if any qwen2 tag exists."""
    if model in installed:
        return True
    base = model.split(":")[0]
    return any(name.split(":")[0] == base for name in installed)


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    client = OllamaClient(args.host, args.model, settings.temperature)

    if not client.is_available():
        print(
            f"Could not reach Ollama at {args.host}.\n"
            "Open the Ollama app, or run `ollama serve` in another terminal.",
            file=sys.stderr,
        )
        return 1

    try:
        installed = client.list_models()
    except OllamaError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    if not _model_is_installed(args.model, installed):
        print(
            f"Model '{args.model}' is not installed.\n"
            f"Installed models: {', '.join(installed) or '(none)'}\n"
            f"Install it with: ollama pull {args.model}",
            file=sys.stderr,
        )
        return 1

    agent = StudyAgent(client, max_steps=settings.max_steps)
    on_tool_call = None if args.quiet else _print_tool_call

    # ---------- one-off mode ----------
    if args.prompt:
        question = " ".join(args.prompt)
        try:
            result = agent.run(question, on_tool_call=on_tool_call)
        except OllamaError as exc:
            print(f"Ollama error: {exc}", file=sys.stderr)
            return 1
        print(result.answer)
        return 0

    # ---------- interactive mode ----------
    print("Study Buddy - a tiny local agent")
    print(f"model: {args.model}")
    print("Type /help for commands, /exit to quit.")

    history: list[dict[str, Any]] = []

    while True:
        try:
            question = input("\nyou> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nbye!")
            return 0

        if not question:
            continue
        if question in {"/exit", "/quit"}:
            print("bye!")
            return 0
        if question == "/help":
            print(
                "Commands:\n"
                "  /help   show this help\n"
                "  /reset  forget the conversation\n"
                "  /exit   quit"
            )
            continue
        if question == "/reset":
            history.clear()
            print("Conversation cleared.")
            continue

        try:
            result = agent.run(
                question,
                history=history,
                on_tool_call=on_tool_call,
            )
        except OllamaError as exc:
            print(f"Ollama error: {exc}", file=sys.stderr)
            continue

        print(f"\nbuddy> {result.answer}")
        history.append({"role": "user", "content": question})
        history.append({"role": "assistant", "content": result.answer})


if __name__ == "__main__":
    raise SystemExit(main())
