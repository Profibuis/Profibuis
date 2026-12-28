"""Backwards-compatible alias shim for Profibuis Teri™ assistant."""

from .teri_assistant import (
    DEFAULT_ACTION_CHIPS,
    ask_teri as ask_pip,
    execute_teri_action as execute_pip_action,
    record_teri_feedback,
)

__all__ = ["DEFAULT_ACTION_CHIPS", "ask_pip", "execute_pip_action", "record_teri_feedback"]
