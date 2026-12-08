import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from chatbot import trim_history


def test_trim_keeps_recent_turns():
    history = [{"role": "user", "content": str(i)} for i in range(100)]
    assert len(trim_history(history, max_turns=5)) == 10
    assert trim_history(history, max_turns=5)[-1]["content"] == "99"


def test_trim_short_history_unchanged():
    history = [{"role": "user", "content": "hi"}]
    assert trim_history(history) == history
