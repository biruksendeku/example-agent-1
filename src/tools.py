"""Tools are the agent's "hands".

A tool is just a normal Python function plus a JSON-schema description.
The description is what the model reads when deciding whether to use it.

We keep two things side by side:
    TOOL_SCHEMAS   -> sent to the model (names, descriptions, parameters)
    TOOL_FUNCTIONS -> run on your computer when the model asks for a tool

This file is deliberately boring. Boring tools are easy to test and safe.
"""

from __future__ import annotations

import ast
import json
import operator
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

from .config import PROJECT_ROOT

# Notes are stored as a small JSON file. The folder is git-ignored.
DATA_DIR = PROJECT_ROOT / "data"
NOTES_FILE = DATA_DIR / "notes.json"


# ======================================================================
# Tool 1: calculator
# ======================================================================
# Never use eval() on text from a language model. We walk the Python
# syntax tree instead and allow only numbers and simple operators.

_BINARY_OPS: dict[type[ast.operator], Callable[[Any, Any], Any]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY_OPS: dict[type[ast.unaryop], Callable[[Any], Any]] = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


class CalculatorError(ValueError):
    """Raised for expressions the calculator refuses to evaluate."""


def _evaluate_node(node: ast.AST) -> int | float:
    if isinstance(node, ast.Expression):
        return _evaluate_node(node.body)

    # A plain number such as 42 or 3.5 (but not True/False).
    if (
        isinstance(node, ast.Constant)
        and isinstance(node.value, (int, float))
        and not isinstance(node.value, bool)
    ):
        return node.value

    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPS:
        left = _evaluate_node(node.left)
        right = _evaluate_node(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 100:
            raise CalculatorError("Exponent is too large (maximum is 100).")
        return _BINARY_OPS[type(node.op)](left, right)

    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_evaluate_node(node.operand))

    raise CalculatorError("Only numbers and + - * / // % ** are allowed.")


def calculator(expression: str) -> str:
    """Evaluate a basic arithmetic expression, e.g. '(17 * 23) / 2'."""
    expression = expression.strip()
    if not expression:
        raise CalculatorError("Expression is empty.")

    tree = ast.parse(expression, mode="eval")
    result = _evaluate_node(tree)

    # Show 8.0 as 8, but keep real decimals as they are.
    if isinstance(result, float) and result.is_integer():
        result = int(result)
    return str(result)


# ======================================================================
# Tool 2: clock
# ======================================================================
def get_current_time() -> str:
    """Return the current local date and time."""
    now = datetime.now().astimezone()
    return now.strftime("%Y-%m-%d %H:%M:%S %Z (%A)")


# ======================================================================
# Tools 3 and 4: notes
# ======================================================================
def _load_notes() -> dict[str, Any]:
    if not NOTES_FILE.exists():
        return {}
    try:
        raw = json.loads(NOTES_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        # A broken file should not crash the agent.
        return {}
    return raw if isinstance(raw, dict) else {}


def save_note(title: str, content: str) -> str:
    """Save or update a study note in data/notes.json."""
    title = title.strip()
    if not title:
        raise ValueError("Note title cannot be empty.")

    notes = _load_notes()
    notes[title] = {
        "content": content,
        "updated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    NOTES_FILE.parent.mkdir(parents=True, exist_ok=True)
    NOTES_FILE.write_text(
        json.dumps(notes, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return f"Saved note '{title}' ({len(content)} characters)."


def list_notes() -> str:
    """List all saved notes (titles plus a short preview)."""
    notes = _load_notes()
    if not notes:
        return "There are no saved notes yet."

    lines = []
    for title in sorted(notes):
        preview = str(notes[title].get("content", ""))[:80]
        lines.append(f"- {title}: {preview}")
    return "Saved notes:\n" + "\n".join(lines)


# ======================================================================
# Tool 5: word count (a deliberately simple tool to improve later)
# ======================================================================
def word_count(text: str) -> str:
    """Count words and characters in a piece of text."""
    words = text.split()
    return f"{len(words)} words, {len(text)} characters."


# ======================================================================
# What the model is allowed to see
# ======================================================================
TOOL_SCHEMAS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": (
                "Evaluate a basic arithmetic expression exactly. "
                "Use this for any math instead of guessing."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "An expression such as '(17 * 23) / 2'.",
                    }
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current local date and time.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "save_note",
            "description": "Save a short study note so it can be read later.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Short note title."},
                    "content": {"type": "string", "description": "The note itself."},
                },
                "required": ["title", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_notes",
            "description": "List all saved study notes.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "word_count",
            "description": "Count the words and characters in a piece of text.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "Text to measure."}
                },
                "required": ["text"],
            },
        },
    },
]


# ======================================================================
# What actually runs
# ======================================================================
TOOL_FUNCTIONS: dict[str, Callable[..., str]] = {
    "calculator": calculator,
    "get_current_time": get_current_time,
    "save_note": save_note,
    "list_notes": list_notes,
    "word_count": word_count,
}


def call_tool(name: str, arguments: dict[str, Any]) -> str:
    """Run a tool by name and always return a string.

    The model should never crash your program. If a tool fails, we send the
    error text back as the tool result and let the model explain or retry.
    """
    function = TOOL_FUNCTIONS.get(name)
    if function is None:
        available = ", ".join(sorted(TOOL_FUNCTIONS))
        return f"Error: unknown tool '{name}'. Available tools: {available}."

    try:
        return function(**arguments)
    except TypeError as exc:
        return f"Error: wrong arguments for '{name}': {exc}"
    except Exception as exc:  # noqa: BLE001 - a demo agent should keep going
        return f"Error while running '{name}': {exc}"
