"""
src/ui/streamlit_app.py - Streamlit chat interface for the Shinchan demo.

Run from the project root:

    streamlit run src/ui/streamlit_app.py

This is a THIN HTTP CLIENT of src/api - it has no RAG/Agentic/NL2SQL logic of its own,
same as src/ui/cli.py.

Lets you switch between:
- RAG mode: Shinchan replies using the knowledge base.
- Agentic mode: Shinchan can call tools, including the structured Shinchan database,
  and take simulated actions.

The interface also shows:
- Retrieved sources in RAG mode.
- Thought/Action/Observation trace in Agentic mode.
- Generated SQL when the structured database is queried.
"""

import os
import sys
import uuid

import requests
import streamlit as st


# Allow running via:
# streamlit run src/ui/streamlit_app.py
#
# Streamlit puts this script's directory (src/ui) on sys.path,
# so add the project root to make the top-level config package importable.
sys.path.insert(
    0,
    os.path.dirname(
        os.path.dirname(
            os.path.dirname(
                os.path.abspath(__file__)
            )
        )
    ),
)

from config.settings import settings


API_BASE_URL = settings.API_BASE_URL


# ---------------------------------------------------------
# Page configuration
# ---------------------------------------------------------

st.set_page_config(
    page_title="Shinchan",
    page_icon="😜",
    layout="centered",
)


# ---------------------------------------------------------
# Session state
# ---------------------------------------------------------

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "mode" not in st.session_state:
    st.session_state.mode = "RAG"

if "history" not in st.session_state:
    st.session_state.history = {
        "RAG": [],
        "Agentic": [],
    }


# ---------------------------------------------------------
# Conversation reset
# ---------------------------------------------------------

def reset_conversation():
    mode_key = (
        "rag"
        if st.session_state.mode == "RAG"
        else "agent"
    )

    try:
        requests.delete(
            f"{API_BASE_URL}/api/v1/chat/session/"
            f"{st.session_state.session_id}",
            params={"mode": mode_key},
            timeout=5,
        )

    except requests.exceptions.RequestException:
        pass

    st.session_state.history[st.session_state.mode] = []


# ---------------------------------------------------------
# API health check
# ---------------------------------------------------------

def get_health():
    try:
        response = requests.get(
            f"{API_BASE_URL}/health",
            timeout=5,
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException:
        return None


# ---------------------------------------------------------
# Sidebar
# ---------------------------------------------------------

with st.sidebar:

    st.title("Shinchan 😜")

    st.caption(
        "RAG & Agentic AI demo - powered by Shinchan's "
        "knowledge base."
    )

    # -----------------------------------------------------
    # Mode selection
    # -----------------------------------------------------

    mode = st.radio(
        "Mode",
        ["RAG", "Agentic"],
        index=(
            0
            if st.session_state.mode == "RAG"
            else 1
        ),
        help=(
            "RAG mode answers using the Shinchan knowledge base. "
            "Agentic mode can also call tools and query the "
            "structured Shinchan database."
        ),
    )

    if mode != st.session_state.mode:
        st.session_state.mode = mode

    st.divider()

    # -----------------------------------------------------
    # System status
    # -----------------------------------------------------

    st.subheader("System status")

    health = get_health()

    api_ok = health is not None

    st.write(
        ("✅" if api_ok else "⚠️")
        + " API "
        + ("reachable" if api_ok else "not reachable")
    )

    if not api_ok:
        st.caption(
            f"Could not reach {API_BASE_URL} - "
            "is `uvicorn src.api.main:app` running?"
        )

    # -----------------------------------------------------
    # Knowledge base status
    # -----------------------------------------------------

    kb_ok = bool(
        health
        and health.get("knowledge_base")
    )

    st.write(
        ("✅" if kb_ok else "⚠️")
        + " Shinchan knowledge base "
        + ("ready" if kb_ok else "not built yet")
    )

    if api_ok and not kb_ok:
        st.caption(
            "Run `python -m scripts.ingest` from the "
            "project root, then reload this page."
        )

    # -----------------------------------------------------
    # PostgreSQL status
    # -----------------------------------------------------

    postgres_ok = bool(
        health
        and health.get("postgres")
    )

    st.write(
        ("✅" if postgres_ok else "⚠️")
        + " Shinchan database "
        + (
            "reachable"
            if postgres_ok
            else "not reachable"
        )
    )

    if api_ok and not postgres_ok:
        st.caption(
            "Run `docker compose up -d postgres`, "
            "then `python -m scripts.setup_db` and "
            "`python -m scripts.seed_db`."
        )

    st.divider()

    # -----------------------------------------------------
    # Clear conversation
    # -----------------------------------------------------

    if st.button(
        "Clear conversation",
        use_container_width=True,
    ):
        reset_conversation()
        st.rerun()

    st.divider()

    st.caption(
        "RAG, Agentic AI and NL2SQL components are "
        "implemented inside `src/` behind the FastAPI "
        "service in `src/api/`."
    )


# ---------------------------------------------------------
# Main chat area
# ---------------------------------------------------------

st.header(
    f"Chat with Shinchan 😜 — "
    f"{st.session_state.mode} mode"
)

if st.session_state.mode == "RAG":

    st.caption(
        "Shinchan answers using his knowledge base. "
        "No actions are taken."
    )

else:

    st.caption(
        "Shinchan can call tools, query the structured "
        "Shinchan database, and perform simulated actions. "
        "You can inspect the reasoning trace below each reply."
    )


# ---------------------------------------------------------
# Render Agentic trace
# ---------------------------------------------------------

def render_trace(trace):

    with st.expander(
        "See Shinchan's reasoning "
        "(Thought → Action → Observation)"
    ):

        for i, step in enumerate(trace, 1):

            st.markdown(
                f"**Step {i} - Thought:** "
                f"{step['thought']}"
            )

            if (
                step["action"]
                and step["action"].lower() != "none"
            ):

                st.markdown(
                    f"**Action:** "
                    f"`{step['action']}"
                    f"({step['action_input']})`"
                )

            if step.get("observation"):

                st.markdown(
                    f"**Observation:** "
                    f"{step['observation']}"
                )

            if i < len(trace):
                st.markdown("---")


# ---------------------------------------------------------
# Display previous conversation
# ---------------------------------------------------------

for msg in st.session_state.history[
    st.session_state.mode
]:

    with st.chat_message(msg["role"]):

        st.markdown(msg["content"])

        if msg.get("meta"):
            st.caption(msg["meta"])

        if msg.get("trace"):
            render_trace(msg["trace"])


# ---------------------------------------------------------
# Chat input
# ---------------------------------------------------------

query = st.chat_input(
    "Ask Shinchan something... 😜"
)


# ---------------------------------------------------------
# Process user query
# ---------------------------------------------------------

if query:

    st.session_state.history[
        st.session_state.mode
    ].append(
        {
            "role": "user",
            "content": query,
        }
    )

    with st.chat_message("user"):
        st.markdown(query)

    with st.chat_message("assistant"):

        # -------------------------------------------------
        # API unavailable
        # -------------------------------------------------

        if not api_ok:

            st.error(
                f"Can't reach the API at "
                f"{API_BASE_URL} - make sure "
                "`uvicorn src.api.main:app` is running."
            )

        # -------------------------------------------------
        # Knowledge base unavailable
        # -------------------------------------------------

        elif not kb_ok:

            st.warning(
                "The Shinchan knowledge base hasn't "
                "been built yet - run "
                "`python -m scripts.ingest` first."
            )

        # -------------------------------------------------
        # Everything ready
        # -------------------------------------------------

        else:

            with st.spinner(
                "Shinchan is thinking... 🤔"
            ):

                endpoint = (
                    "rag"
                    if st.session_state.mode == "RAG"
                    else "agent"
                )

                try:

                    response = requests.post(
                        f"{API_BASE_URL}/api/v1/chat/{endpoint}",
                        json={
                            "session_id": (
                                st.session_state.session_id
                            ),
                            "query": query,
                        },
                        timeout=120,
                    )

                    response.raise_for_status()

                    data = response.json()

                except requests.exceptions.RequestException as e:

                    st.error(
                        f"Request to Shinchan's API failed: {e}"
                    )

                    data = None

                # -------------------------------------------------
                # Display response
                # -------------------------------------------------

                if data:

                    reply = data["reply"]

                    st.markdown(reply)

                    # ---------------------------------------------
                    # RAG response
                    # ---------------------------------------------

                    if st.session_state.mode == "RAG":

                        meta = (
                            "Retrieved from: "
                            + ", ".join(
                                data["citations"]
                            )
                            if data.get("citations")
                            else None
                        )

                        if meta:
                            st.caption(meta)

                        st.session_state.history[
                            "RAG"
                        ].append(
                            {
                                "role": "assistant",
                                "content": reply,
                                "meta": meta,
                            }
                        )

                    # ---------------------------------------------
                    # Agentic response
                    # ---------------------------------------------

                    else:

                        trace = (
                            data.get("trace")
                            or []
                        )

                        render_trace(trace)

                        st.session_state.history[
                            "Agentic"
                        ].append(
                            {
                                "role": "assistant",
                                "content": reply,
                                "trace": trace,
                            }
                        )