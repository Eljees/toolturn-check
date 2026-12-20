"""Check a count-based history trimmer offline. Run python -m unittest test_history_window."""
import unittest
from copy import deepcopy

from toolturn import check


def trim(messages, limit):
    """Example contract: keep one system prompt plus the longest safe suffix.

    Return None to stop planning if the last batch cannot fit. Validate before
    trimming so an existing pairing error never disappears behind the cut.
    """
    if type(limit) is not int or limit < 2:
        raise ValueError("Reserve space for the system prompt and at least one message")
    if not messages or messages[0].get("role") != "system":
        raise ValueError("Expected a leading system prompt")
    history = messages[1:]
    start = check(history, "openai").at_most(limit - 1)
    if start == len(history):
        return None
    return [messages[0], *history[start:]]


def conversation(calls, tail):
    """A completed parallel batch, results in reverse order, then ordinary messages."""
    ids = [str(i) for i in range(calls)]
    return [
        {"role": "system", "content": "Test instructions"},
        {"role": "user", "content": "Look up the examples."},
        {"role": "assistant", "content": None, "tool_calls": [
            {"id": i, "type": "function", "function": {"name": "lookup", "arguments": "{}"}}
            for i in ids
        ]},
        *[{"role": "tool", "tool_call_id": i, "content": "ok"} for i in reversed(ids)],
        *[{"role": "assistant" if i % 2 == 0 else "user", "content": str(i)}
          for i in range(tail)],
    ]


def verify_window(case, candidate):
    """Pass a test case and a local (messages, limit) -> list or None function."""
    for calls in (1, 2, 3, 28, 29, 30):
        for tail in range(32):
            with case.subTest(calls=calls, tail=tail):
                messages = conversation(calls, tail)
                # Independent oracle for this one-batch fixture. A legal window
                # contains the entire batch or none of its results.
                start = max(1, len(messages) - 29)
                after_batch = 3 + calls
                if 2 < start < after_batch:
                    start = after_batch
                expected = [messages[0], *messages[start:]] if start < len(messages) else None
                result = candidate(deepcopy(messages), 30)
                if result is not None:
                    case.assertFalse(check(result, "openai").findings)
                case.assertEqual(result, expected)


class WindowTests(unittest.TestCase):
    def test_your_trimmer(self):
        # Replace trim with your own adapter. No provider setup is needed.
        verify_window(self, trim)

    def test_naive_cut_loses_both_call_ids(self):
        messages = conversation(2, 27)
        naive = [messages[0], *messages[-29:]]
        self.assertEqual([f.code for f in check(naive, "openai").findings],
                         ["orphan-result", "orphan-result"])
        self.assertEqual(len(trim(messages, 30)), 28)

    def test_existing_orphan_is_not_hidden(self):
        messages = conversation(2, 31)
        del messages[2]
        with self.assertRaises(ValueError):
            trim(messages, 30)

    def test_no_context_or_invalid_budget(self):
        self.assertIsNone(trim([{"role": "system", "content": "Test"}], 30))
        with self.assertRaises(ValueError):
            trim(conversation(1, 1), 1)
        with self.assertRaises(ValueError):
            trim(conversation(1, 1)[1:], 30)
