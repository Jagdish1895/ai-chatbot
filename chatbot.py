"""Terminal AI chatbot with streaming replies and conversation memory."""
import os
import sys

from anthropic import Anthropic

MODEL = os.getenv("CHATBOT_MODEL", "claude-sonnet-5-5")
SYSTEM_PROMPT = os.getenv(
    "CHATBOT_SYSTEM",
    "You are a friendly, concise assistant. Answer clearly and ask for "
    "clarification when a question is ambiguous.",
)
MAX_TURNS = 20  # keep the last N user/assistant pairs to limit token use


def trim_history(history: list[dict], max_turns: int = MAX_TURNS) -> list[dict]:
    """Return only the most recent `max_turns` exchanges."""
    return history[-(max_turns * 2):]


def chat_loop(client: Anthropic) -> None:
    history: list[dict] = []
    print("AI Chatbot ready. Commands: /reset  /quit\n")
    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            return
        if not user_input:
            continue
        if user_input == "/quit":
            print("Bye!")
            return
        if user_input == "/reset":
            history.clear()
            print("Conversation cleared.\n")
            continue

        history.append({"role": "user", "content": user_input})
        history = trim_history(history)
        print("Bot: ", end="", flush=True)
        reply = ""
        try:
            with client.messages.stream(
                model=MODEL,
                max_tokens=1000,
                system=SYSTEM_PROMPT,
                messages=history,
            ) as stream:
                for text in stream.text_stream:
                    print(text, end="", flush=True)
                    reply += text
        except Exception as exc:  # network, auth, rate limit
            print(f"\n[error] {exc}\n")
            history.pop()  # drop the failed user turn
            continue
        print("\n")
        history.append({"role": "assistant", "content": reply})


def main() -> None:
    if not os.getenv("ANTHROPIC_API_KEY"):
        sys.exit("Set ANTHROPIC_API_KEY first (see README).")
    chat_loop(Anthropic())


if __name__ == "__main__":
    main()
