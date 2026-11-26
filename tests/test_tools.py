"""Tests for the tools. These need no model and no network."""

import pytest

from src import tools


# ----------------------------------------------------------------------
# calculator
# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("2 + 3 * 4", "14"),
        ("(2 + 3) * 4", "20"),
        ("17 * 23", "391"),
        ("2 ** 10", "1024"),
        ("7 / 2", "3.5"),
        ("8 / 2", "4"),
        ("-5 + 2", "-3"),
    ],
)
def test_calculator(expression, expected):
    assert tools.calculator(expression) == expected


def test_calculator_rejects_python_code():
    with pytest.raises(tools.CalculatorError):
        tools.calculator("__import__('os').system('echo hacked')")


def test_calculator_rejects_huge_exponent():
    with pytest.raises(tools.CalculatorError):
        tools.calculator("2 ** 1000")


# ----------------------------------------------------------------------
# call_tool safety net
# ----------------------------------------------------------------------
def test_call_tool_unknown_name_returns_text():
    result = tools.call_tool("does_not_exist", {})
    assert "unknown tool" in result


def test_call_tool_bad_arguments_returns_text():
    result = tools.call_tool("calculator", {"wrong": "2+2"})
    assert result.startswith("Error: wrong arguments")


def test_call_tool_division_by_zero_returns_text():
    result = tools.call_tool("calculator", {"expression": "1 / 0"})
    assert result.startswith("Error while running")


# ----------------------------------------------------------------------
# notes (use a temporary file, never the real data/notes.json)
# ----------------------------------------------------------------------
def test_notes_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "NOTES_FILE", tmp_path / "notes.json")

    assert tools.list_notes() == "There are no saved notes yet."

    message = tools.save_note("HF Chapter 1", "Pipelines are the easy path.")
    assert "HF Chapter 1" in message

    listed = tools.list_notes()
    assert "HF Chapter 1" in listed
    assert "Pipelines are the easy path." in listed


def test_save_note_rejects_empty_title(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "NOTES_FILE", tmp_path / "notes.json")
    with pytest.raises(ValueError):
        tools.save_note("   ", "content")


# ----------------------------------------------------------------------
# word_count
# ----------------------------------------------------------------------
def test_word_count():
    assert tools.word_count("hello hugging face course") == "4 words, 25 characters."
