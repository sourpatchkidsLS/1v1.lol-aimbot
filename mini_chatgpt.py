"""A lightweight conversational agent inspired by ChatGPT.

This module provides a minimal conversational agent that demonstrates
context management, simple intent recognition, and templated responses
without relying on external machine learning models. It is intended for
educational purposes and to serve as a starting point for experimentation.
"""

from __future__ import annotations

import datetime as _dt
import random
import textwrap
from dataclasses import dataclass
from typing import Callable, Dict, List, Tuple


@dataclass
class ConversationTurn:
    """Represents a single exchange between the user and the assistant."""

    speaker: str
    content: str


Handler = Callable[[str], str]


class MiniChatGPT:
    """A rule-based conversational agent with light-weight context handling.

    The agent keeps a short conversation history, matches user intents against
    a small knowledge base, and generates templated responses. While the agent
    is intentionally simple, its structure mirrors key ideas behind large
    language models such as maintaining context and performing intent routing.
    """

    def __init__(self, *, max_history: int = 6) -> None:
        self.max_history = max_history
        self.history: List[ConversationTurn] = []
        self._knowledge_base: Dict[str, str] = {
            "python": (
                "Python is a popular high-level programming language that"
                " emphasizes readability and has an extensive standard library."
            ),
            "machine learning": (
                "Machine learning is a subset of artificial intelligence focused"
                " on algorithms that learn patterns from data rather than being"
                " explicitly programmed for every task."
            ),
            "chatgpt": (
                "ChatGPT is a conversational model created by OpenAI. It uses"
                " transformer-based neural networks to generate context-aware"
                " responses."
            ),
            "aimbot": (
                "An aimbot is a type of software used in games to automate"
                " aiming, often considered a cheat. Responsible use and"
                " respecting game rules is important."
            ),
        }
        self._handlers: List[Tuple[Callable[[str], bool], Handler]] = [
            (lambda msg: "time" in msg, self._handle_time),
            (lambda msg: "date" in msg, self._handle_date),
            (lambda msg: "joke" in msg, self._handle_joke),
        ]

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def respond(self, user_message: str) -> str:
        """Generate a response to ``user_message``.

        Parameters
        ----------
        user_message:
            The raw message provided by the user.

        Returns
        -------
        str
            The assistant's response.
        """

        cleaned = user_message.strip()
        if not cleaned:
            return "Could you share a bit more detail so I can help?"

        self._append_turn("user", cleaned)
        lowered = cleaned.lower()

        knowledge_reply = self._lookup_knowledge(lowered)
        if knowledge_reply:
            response = knowledge_reply
        else:
            response = self._route_by_handler(lowered)

        if not response:
            response = self._default_reply(cleaned)

        self._append_turn("assistant", response)
        return response

    def chat(self, *, input_fn=input, print_fn=print) -> None:
        """Run an interactive chat session from the command line."""

        print_fn("MiniChatGPT ready! Type 'quit' or 'exit' to leave the chat.")
        while True:
            try:
                user_input = input_fn("you > ")
            except (EOFError, KeyboardInterrupt):
                print_fn("\nSession ended.")
                break

            if user_input.strip().lower() in {"quit", "exit"}:
                print_fn("Session ended. Talk to you later!")
                break

            response = self.respond(user_input)
            wrapped = textwrap.fill(response, width=78)
            print_fn(f"bot > {wrapped}")

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _append_turn(self, speaker: str, content: str) -> None:
        self.history.append(ConversationTurn(speaker, content))
        if len(self.history) > self.max_history:
            self.history = self.history[-self.max_history :]

    def _lookup_knowledge(self, lowered: str) -> str:
        for topic, description in self._knowledge_base.items():
            if topic in lowered:
                return (
                    f"You asked about {topic}. {description}"
                    " Let me know if you'd like more detail."
                )
        return ""

    def _route_by_handler(self, lowered: str) -> str:
        for matcher, handler in self._handlers:
            if matcher(lowered):
                return handler(lowered)
        return ""

    def _handle_time(self, _: str) -> str:
        now = _dt.datetime.now().strftime("%H:%M")
        return f"The current time is {now}."

    def _handle_date(self, _: str) -> str:
        today = _dt.date.today().strftime("%B %d, %Y")
        return f"Today's date is {today}."

    def _handle_joke(self, _: str) -> str:
        jokes = [
            "Why do programmers prefer dark mode? Because light attracts bugs!",
            "I told my computer I needed a break, and it said 'No problem, I'll go to sleep.'",
            "Why was the function so happy? It finally found its purpose!",
        ]
        return random.choice(jokes)

    def _default_reply(self, cleaned: str) -> str:
        last_user_message = self._last_user_message_before_latest()
        prefix = "Thanks for the question!"
        if last_user_message:
            prefix = (
                "I remember you mentioning '"
                f"{last_user_message[:50]}" + "' earlier."
            )
        return (
            f"{prefix} I'm a compact assistant, so I might not know everything,"
            " but here's how I understand your message: "
            f"'{cleaned}'. Could you provide more specifics so I can dig deeper?"
        )

    def _last_user_message_before_latest(self) -> str:
        user_messages = [turn.content for turn in self.history if turn.speaker == "user"]
        if len(user_messages) >= 2:
            return user_messages[-2]
        return ""


def main() -> None:
    """Entry point for launching the interactive chat session."""

    MiniChatGPT().chat()


if __name__ == "__main__":
    main()
