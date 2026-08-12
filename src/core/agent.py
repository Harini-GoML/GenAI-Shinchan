"""
src/core/agent.py - Agentic AI layer: LLM + Tools + Memory + Planning & Reasoning.

Uses a manual ReAct loop:
Think -> Act -> Observe

The implementation is intentionally text-parsed rather than native function-calling
so that it remains portable across Ollama models and clearly demonstrates the
agentic workflow.
"""

import json
import re

from config.settings import settings
from src.core.llm import chat
from src.core.tools import TOOL_REGISTRY, tool_descriptions_block, run_tool
from src.core.memory import ShortTermMemory

ASSISTANT_SYSTEM_PROMPT = settings.SHINCHAN_SYSTEM_PROMPT

MAX_ITERATIONS = 5


REACT_INSTRUCTIONS = f"""
You are the assistant operating in AGENTIC mode - you can call tools to take real
actions, not just reply.

Use the ReAct pattern:
Think -> Act -> Observe

Available tools:
{tool_descriptions_block()}

STRICT OUTPUT FORMAT - follow this exactly, one block per turn:

Thought: <your reasoning about what to do next>
Action: <a tool name from the list above, OR "none" if you're ready to answer>
Action Input: <a JSON object of arguments for the tool, e.g. {{"message": "..."}}, or {{}} if Action is "none">

When you have enough information and/or have taken the necessary action(s), respond with:

Thought: <final reasoning>
Action: none
Action Input: {{}}
Final Answer: <your in-character reply to the user>

Rules:
- Only call ONE tool per turn.
- Never skip the Thought line.
- Action Input must be valid JSON.
- Use {{}} for tools with no arguments.
- Tool names should preferably be written exactly as listed.
- Tool names are treated case-insensitively.
- Do not invent tools.
"""


BLOCK_RE = re.compile(
    r"Thought:\s*(?P<thought>.*?)\s*"
    r"Action:\s*(?P<action>.*?)\s*"
    r"Action Input:\s*(?P<action_input>\{.*?\}|\{\})"
    r"(?:.*?Final Answer:\s*(?P<final>.*))?",
    re.DOTALL | re.IGNORECASE,
)


def _normalize_key(value):
    """Normalize values used for case-insensitive matching."""
    return str(value).strip().lower()


def _parse_step(text):
    match = BLOCK_RE.search(text.strip())

    if not match:
        return {
            "thought": "(format not followed)",
            "action": "none",
            "action_input": {},
            "final": text.strip(),
        }

    action = match.group("action").strip()

    try:
        action_input = json.loads(match.group("action_input").strip())
    except json.JSONDecodeError:
        action_input = {}

    return {
        "thought": match.group("thought").strip(),
        "action": action,
        "action_input": action_input,
        "final": (match.group("final") or "").strip() or None,
    }


def _resolve_tool_name(action):
    """
    Resolve a tool name case-insensitively.

    Example:
        SEARCH_DATABASE
        Search_Database
        search_database

    All resolve to the registered tool name.
    """
    normalized_action = _normalize_key(action)

    for tool_name in TOOL_REGISTRY:
        if _normalize_key(tool_name) == normalized_action:
            return tool_name

    return None


def run_agent(query, short_term: ShortTermMemory, verbose=True):
    """Runs the ReAct loop for one user query.

    Returns:
        (final_answer, trace)

    trace contains:
        thought
        action
        action_input
        observation
        final
    """

    messages = [
        {
            "role": "system",
            "content": ASSISTANT_SYSTEM_PROMPT + "\n" + REACT_INSTRUCTIONS,
        }
    ]

    messages.extend(short_term.as_messages())
    messages.append({"role": "user", "content": query})

    trace = []

    for i in range(MAX_ITERATIONS):

        raw = chat(messages, temperature=0.2)
        step = _parse_step(raw)

        if verbose:
            print(
                f"\n  [Planning step {i + 1}] "
                f"Thought: {step['thought']}"
            )

        # ---------------------------------------------------------
        # Final answer
        # ---------------------------------------------------------
        if step["final"]:
            trace.append(
                {
                    "thought": step["thought"],
                    "action": "none",
                    "action_input": {},
                    "observation": None,
                    "final": True,
                }
            )

            return step["final"], trace

        # ---------------------------------------------------------
        # Resolve action case-insensitively
        # ---------------------------------------------------------
        action = step["action"]
        normalized_action = _normalize_key(action)

        resolved_tool = None

        if normalized_action != "none":
            resolved_tool = _resolve_tool_name(action)

        entry = {
            "thought": step["thought"],
            "action": resolved_tool or action,
            "action_input": step["action_input"],
            "observation": None,
            "final": False,
        }

        # ---------------------------------------------------------
        # Execute tool
        # ---------------------------------------------------------
        if resolved_tool:

            if verbose:
                print(
                    f"  [Planning step {i + 1}] "
                    f"Action: {resolved_tool}({step['action_input']})"
                )

            try:
                observation = run_tool(
                    resolved_tool,
                    **step["action_input"],
                )

            except Exception as e:
                observation = (
                    f"ERROR running tool '{resolved_tool}': {e}"
                )

            if verbose:
                print(
                    f"  [Planning step {i + 1}] "
                    f"Observation: {observation}"
                )

            entry["observation"] = observation
            trace.append(entry)

            messages.append(
                {
                    "role": "assistant",
                    "content": raw,
                }
            )

            messages.append(
                {
                    "role": "user",
                    "content": (
                        f"Observation: {observation}\n\n"
                        "Continue with the next Thought/Action, "
                        "or give your Final Answer."
                    ),
                }
            )

        else:

            trace.append(entry)

            messages.append(
                {
                    "role": "assistant",
                    "content": raw,
                }
            )

            messages.append(
                {
                    "role": "user",
                    "content": "Please provide your Final Answer now.",
                }
            )

    return (
        "Boss, I've hit my planning limit for this request - "
        "let's try rephrasing it, or breaking it into smaller steps.",
        trace,
    )