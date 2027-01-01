"""Compare what the model said with what a human says is true."""

from enum import StrEnum


class Outcome(StrEnum):
    CORRECT = "correct"  # stated a value and it matches the label
    CORRECT_UNKNOWN = "correct_unknown"  # said null; the photos really do not show it
    WRONG = "wrong"  # stated a value, but not the labelled one
    INVENTED = "invented"  # stated a value where the photos show nothing
    FALSE_UNKNOWN = "false_unknown"  # said null, but the value was readable


# Both count towards the PRD's hallucinated-attribute rate (M5).
UNSUPPORTED = {Outcome.WRONG, Outcome.INVENTED}


def score_attribute(predicted: str | None, accepted: list[str] | None) -> Outcome:
    """accepted is the list of correct answers, or None if the photos do not show it."""
    if predicted is None:
        return Outcome.CORRECT_UNKNOWN if accepted is None else Outcome.FALSE_UNKNOWN
    if accepted is None:
        return Outcome.INVENTED
    if _norm(predicted) in {_norm(answer) for answer in accepted}:
        return Outcome.CORRECT
    return Outcome.WRONG


def _norm(text: str) -> str:
    return " ".join(text.casefold().split())
