"""Unit tests for the :mod:`mini_chatgpt` module."""

from types import SimpleNamespace

from mini_chatgpt import MiniChatGPT


def test_empty_message_returns_prompt_for_detail():
    bot = MiniChatGPT()
    assert "share a bit more" in bot.respond("   ")


def test_python_query_uses_knowledge_base():
    bot = MiniChatGPT()
    reply = bot.respond("Can you tell me about Python?")
    assert "you asked about python" in reply.lower()
    assert "popular high-level" in reply.lower()


def test_time_query_reports_current_time(monkeypatch):
    bot = MiniChatGPT()

    class FakeDateTime:
        @staticmethod
        def now():
            class _Fake:
                def strftime(self, fmt: str) -> str:
                    assert fmt == "%H:%M"
                    return "12:34"

            return _Fake()

    class FakeDate:
        @staticmethod
        def today():
            class _Fake:
                def strftime(self, fmt: str) -> str:
                    if fmt == "%B %d, %Y":
                        return "January 01, 2000"
                    raise AssertionError(fmt)

            return _Fake()

    monkeypatch.setattr("mini_chatgpt._dt", SimpleNamespace(datetime=FakeDateTime, date=FakeDate))
    reply = bot.respond("What time is it?")
    assert "12:34" in reply


def test_default_reply_mentions_previous_message():
    bot = MiniChatGPT()
    bot.respond("First question")
    reply = bot.respond("Another topic")
    assert "first question" in reply.lower()


def test_chat_exit(monkeypatch):
    bot = MiniChatGPT()

    inputs = iter(["hello", "exit"])

    def fake_input(_: str) -> str:
        return next(inputs)

    captured_outputs = []

    def fake_print(message: str) -> None:
        captured_outputs.append(message)

    bot.chat(input_fn=fake_input, print_fn=fake_print)

    assert any("MiniChatGPT ready" in line for line in captured_outputs)
    assert any("bot >" in line for line in captured_outputs)
    assert any("Session ended" in line for line in captured_outputs)
