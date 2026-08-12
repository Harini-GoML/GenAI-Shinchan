"""
src/core/tools.py - Shinchan's agentic Tools layer.

Each tool is a plain Python function with a clear, narrow scope.

Actions here are SIMULATED - an action only prints/returns an alert or
reminder message. No real notifications or external actions are performed.
"""

from datetime import datetime

from src.core.vector_store import retrieve
from src.core.rag import format_context
import src.core.memory as memory_module


# In-memory episodic log of actions taken during this session.
ACTION_LOG = []


# ---------------------------------------------------------------------------
# Shinchan Knowledge Tools
# ---------------------------------------------------------------------------

def tool_lookup_shinchan_knowledge(query: str) -> str:
    """
    Read-only tool.

    Searches Shinchan's complete knowledge base for:
    - personality
    - characters
    - school activities
    - adventures
    - behavioral guidelines
    """

    chunks = retrieve(query, top_k=4)

    if not chunks:
        return "No relevant Shinchan knowledge was found."

    return format_context(chunks)


def tool_lookup_personality(query: str) -> str:
    """
    Read-only tool.

    Searches specifically for Shinchan's personality, humor,
    behavior, catchphrases, and conversational style.
    """

    chunks = retrieve(
        query,
        top_k=4,
        doc_type_filter="shinchan_personality",
    )

    if not chunks:
        return "No relevant personality information was found."

    return format_context(chunks)


def tool_lookup_characters(query: str) -> str:
    """
    Read-only tool.

    Searches the Shinchan character directory for information
    about characters and their relationships.
    """

    chunks = retrieve(
        query,
        top_k=4,
        doc_type_filter="shinchan_characters",
    )

    if not chunks:
        return "No relevant character information was found."

    return format_context(chunks)


def tool_lookup_school_activities(query: str) -> str:
    """
    Read-only tool.

    Searches school activities and related information.
    """

    chunks = retrieve(
        query,
        top_k=4,
        doc_type_filter="school_activities",
    )

    if not chunks:
        return "No relevant school activity information was found."

    return format_context(chunks)


def tool_lookup_adventures(query: str) -> str:
    """
    Read-only tool.

    Searches Shinchan adventure records and stories.
    """

    chunks = retrieve(
        query,
        top_k=4,
        doc_type_filter="shinchan_adventures",
    )

    if not chunks:
        return "No relevant adventure information was found."

    return format_context(chunks)


def tool_lookup_guidelines(query: str) -> str:
    """
    Read-only tool.

    Searches Shinchan behavioral and conversational guidelines.
    """

    chunks = retrieve(
        query,
        top_k=4,
        doc_type_filter="shinchan_guidelines",
    )

    if not chunks:
        return "No relevant guideline information was found."

    return format_context(chunks)


# ---------------------------------------------------------------------------
# Simulated Action Tools
# ---------------------------------------------------------------------------

def tool_send_alert(message: str) -> str:
    """
    Reversible, low-stakes simulated action.

    Logs and returns an alert message. No real notification is sent.
    """

    ts = datetime.now().strftime("%H:%M:%S")

    entry = f"[{ts}] ALERT SENT: {message}"

    ACTION_LOG.append(entry)

    print(f"\n  >> {entry}\n")

    return f"Alert sent successfully: '{message}'"


def tool_schedule_reminder(
    text: str,
    when: str = "unspecified time",
) -> str:
    """
    Reversible, low-stakes simulated reminder.

    Logs and confirms the reminder. No real notification is scheduled.
    """

    ts = datetime.now().strftime("%H:%M:%S")

    entry = f"[{ts}] REMINDER SET for {when}: {text}"

    ACTION_LOG.append(entry)

    print(f"\n  >> {entry}\n")

    return f"Reminder set for {when}: '{text}'"


# ---------------------------------------------------------------------------
# Episodic Memory
# ---------------------------------------------------------------------------

def tool_view_action_log() -> str:
    """
    Read-only tool.

    Shows everything the agent has done during this session.
    """

    if not ACTION_LOG:
        return "No actions taken yet this session."

    return "\n".join(ACTION_LOG)


# ---------------------------------------------------------------------------
# Long-Term Memory
# ---------------------------------------------------------------------------

def tool_remember_fact(key: str, value: str) -> str:
    """
    Store a durable fact in long-term memory.
    """

    return memory_module.remember(key, value)


def tool_recall_fact(key: str) -> str:
    """
    Recall a previously stored fact from long-term memory.
    """

    return memory_module.recall(key)


# ---------------------------------------------------------------------------
# Tool Registry
# ---------------------------------------------------------------------------

TOOL_REGISTRY = {

    "lookup_shinchan_knowledge": {
        "fn": tool_lookup_shinchan_knowledge,
        "description": (
            "Search Shinchan's complete knowledge base for personality, "
            "characters, school activities, adventures, and behavioral "
            "guidelines. Read-only."
        ),
        "risk": "none",
        "confirm": False,
    },

    "lookup_personality": {
        "fn": tool_lookup_personality,
        "description": (
            "Search Shinchan's personality and humor knowledge for "
            "behavior, catchphrases, attitude, and conversational style. "
            "Read-only."
        ),
        "risk": "none",
        "confirm": False,
    },

    "lookup_characters": {
        "fn": tool_lookup_characters,
        "description": (
            "Search the Shinchan character directory for information "
            "about characters and their relationships. Read-only."
        ),
        "risk": "none",
        "confirm": False,
    },

    "lookup_school_activities": {
        "fn": tool_lookup_school_activities,
        "description": (
            "Search school activities and related information from "
            "Shinchan's structured school activity records. Read-only."
        ),
        "risk": "none",
        "confirm": False,
    },

    "lookup_adventures": {
        "fn": tool_lookup_adventures,
        "description": (
            "Search Shinchan adventure records and stories for "
            "relevant events and experiences. Read-only."
        ),
        "risk": "none",
        "confirm": False,
    },

    "lookup_guidelines": {
        "fn": tool_lookup_guidelines,
        "description": (
            "Search Shinchan's behavioral and conversational guidelines "
            "to determine how the assistant should behave. Read-only."
        ),
        "risk": "none",
        "confirm": False,
    },

    "send_alert": {
        "fn": tool_send_alert,
        "description": (
            "Send an alert or notification message. Simulated - prints "
            "and logs the alert, with no real notification. "
            "Reversible and low-stakes."
        ),
        "risk": "low",
        "confirm": False,
    },

    "schedule_reminder": {
        "fn": tool_schedule_reminder,
        "description": (
            "Schedule a reminder with text and an optional time. "
            "Simulated - prints and logs the reminder. "
            "Reversible and low-stakes."
        ),
        "risk": "low",
        "confirm": False,
    },

    "view_action_log": {
        "fn": tool_view_action_log,
        "description": (
            "View a log of every simulated action taken during "
            "the current session. Read-only."
        ),
        "risk": "none",
        "confirm": False,
    },

    "remember_fact": {
        "fn": tool_remember_fact,
        "description": (
            "Persist a durable fact to long-term memory. "
            "Example: key='favorite_food', value='chocolate'. "
            "Reversible and low-stakes."
        ),
        "risk": "low",
        "confirm": False,
    },

    "recall_fact": {
        "fn": tool_recall_fact,
        "description": (
            "Recall a previously remembered fact by its key "
            "from long-term memory. Read-only."
        ),
        "risk": "none",
        "confirm": False,
    },
}


# ---------------------------------------------------------------------------
# Tool Description Builder
# ---------------------------------------------------------------------------

def tool_descriptions_block():
    """
    Create a formatted block of tool names and descriptions
    for the ReAct system prompt.
    """

    lines = []

    for name, spec in TOOL_REGISTRY.items():
        lines.append(
            f"- {name}({_signature_hint(name)}): {spec['description']}"
        )

    return "\n".join(lines)


def _signature_hint(name):
    """
    Human-readable function signature hints used by the ReAct prompt.
    """

    hints = {
        "lookup_shinchan_knowledge": "query",
        "lookup_personality": "query",
        "lookup_characters": "query",
        "lookup_school_activities": "query",
        "lookup_adventures": "query",
        "lookup_guidelines": "query",
        "send_alert": "message",
        "schedule_reminder": "text, when='unspecified time'",
        "view_action_log": "",
        "remember_fact": "key, value",
        "recall_fact": "key",
    }

    return hints.get(name, "")


# ---------------------------------------------------------------------------
# Tool Runner
# ---------------------------------------------------------------------------

def run_tool(name, **kwargs):
    """
    Execute a registered tool.
    """

    if name not in TOOL_REGISTRY:
        return (
            f"ERROR: no such tool '{name}'. "
            f"Available tools: {', '.join(TOOL_REGISTRY.keys())}"
        )

    return TOOL_REGISTRY[name]["fn"](**kwargs)