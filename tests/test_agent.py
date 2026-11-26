"""Tests for the agent loop using a fake Ollama client.

The fake returns scripted messages, so these tests are instant and work in
CI without a model installed.
"""

from src.agent import StudyAgent


class FakeClient:
    """Stands in for OllamaClient. Returns queued replies in order."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.requests = []

    def chat(self, messages, tools=None):
        # Keep a deep-ish snapshot so later mutations do not surprise us.
        self.requests.append([dict(message) for message in messages])
        if not self.replies:
            raise AssertionError("FakeClient ran out of scripted replies.")
        return self.replies.pop(0)


def tool_request(name, arguments):
    return {
        "role": "assistant",
        "content": "",
        "tool_calls": [{"function": {"name": name, "arguments": arguments}}],
    }


def final_answer(text):
    return {"role": "assistant", "content": text}


def test_agent_calls_tool_then_answers():
    client = FakeClient(
        [
            tool_request("calculator", {"expression": "2 + 2"}),
            final_answer("The answer is 4."),
        ]
    )
    agent = StudyAgent(client, max_steps=3)

    result = agent.run("What is 2 + 2?")

    assert result.answer == "The answer is 4."
    assert len(result.tool_calls) == 1
    assert result.tool_calls[0].name == "calculator"
    assert result.tool_calls[0].result == "4"

    # The second request must contain the tool result for the model to read.
    second_request = client.requests[1]
    assert second_request[-1] == {
        "role": "tool",
        "content": "4",
        "tool_name": "calculator",
    }


def test_agent_accepts_arguments_as_json_string():
    client = FakeClient(
        [
            tool_request("calculator", '{"expression": "3 * 3"}'),
            final_answer("Nine."),
        ]
    )
    agent = StudyAgent(client, max_steps=3)

    result = agent.run("What is 3 * 3?")

    assert result.tool_calls[0].arguments == {"expression": "3 * 3"}
    assert result.tool_calls[0].result == "9"


def test_agent_stops_at_step_limit():
    client = FakeClient(
        [
            tool_request("get_current_time", {}),
            tool_request("get_current_time", {}),
            tool_request("get_current_time", {}),
        ]
    )
    agent = StudyAgent(client, max_steps=2)

    result = agent.run("What time is it?")

    assert result.stopped_early is True
    assert len(result.tool_calls) == 2
    assert "step limit" in result.answer


def test_on_tool_call_callback_fires():
    seen = []
    client = FakeClient(
        [
            tool_request("word_count", {"text": "one two three"}),
            final_answer("Three words."),
        ]
    )
    agent = StudyAgent(client, max_steps=2)

    result = agent.run(
        "Count the words in 'one two three'.",
        on_tool_call=seen.append,
    )

    assert len(seen) == 1
    assert seen[0].name == "word_count"
    assert result.tool_calls == seen


def test_history_is_sent_before_new_message():
    client = FakeClient([final_answer("Sure.")])
    agent = StudyAgent(client, max_steps=2)
    history = [
        {"role": "user", "content": "My name is Alex."},
        {"role": "assistant", "content": "Nice to meet you."},
    ]

    agent.run("What is my name?", history=history)

    sent = client.requests[0]
    assert sent[0]["role"] == "system"
    assert sent[1] == history[0]
    assert sent[2] == history[1]
    assert sent[-1] == {"role": "user", "content": "What is my name?"}
