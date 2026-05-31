"""Checkpointing helpers."""

from langgraph.checkpoint.memory import MemorySaver


def build_memory_checkpointer() -> MemorySaver:
    """In-memory checkpoints (swap for SqliteSaver in production if needed)."""

    return MemorySaver()
