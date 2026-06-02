from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import streamlit as st

from chat import clean_assistant_text, json_text, now_iso, run_model_tool_loop, safe_slug, trim_history, write_transcript
from env_loader import load_lab_env
from providers import make_provider
from tools import load_tool_declarations, to_openai_tools
from versioning import artifact_version_dict, build_artifact_version


ROOT = Path(__file__).parent
ARTIFACTS_DIR = ROOT / "artifacts"
TRANSCRIPTS_DIR = ROOT / "transcripts"


st.set_page_config(
    page_title="Research Agent Lab",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      :root {
        --agent-border: #d9dee7;
        --agent-muted: #667085;
        --agent-bg: #f7f8fb;
        --agent-panel: #ffffff;
        --agent-blue: #1f6feb;
      }
      .stApp {
        background: var(--agent-bg);
      }
      [data-testid="stSidebar"] {
        background: #fbfcfd;
        border-right: 1px solid var(--agent-border);
      }
      .block-container {
        max-width: 1180px;
        padding-top: 1.5rem;
        padding-bottom: 2rem;
      }
      .agent-hero {
        background: var(--agent-panel);
        border: 1px solid var(--agent-border);
        border-radius: 8px;
        padding: 18px 20px;
        margin-bottom: 16px;
      }
      .agent-title {
        font-size: 26px;
        line-height: 1.2;
        font-weight: 760;
        margin: 0 0 6px 0;
        letter-spacing: 0;
      }
      .agent-subtitle {
        color: var(--agent-muted);
        font-size: 14px;
        margin: 0;
      }
      .metric-card {
        background: var(--agent-panel);
        border: 1px solid var(--agent-border);
        border-radius: 8px;
        padding: 12px 14px;
        min-height: 76px;
      }
      .metric-label {
        color: var(--agent-muted);
        font-size: 12px;
        text-transform: uppercase;
        font-weight: 700;
        margin-bottom: 4px;
      }
      .metric-value {
        font-size: 15px;
        font-weight: 700;
        overflow-wrap: anywhere;
      }
      .tool-chip {
        display: inline-block;
        border: 1px solid #c8dcff;
        background: #eef5ff;
        color: #1557bd;
        border-radius: 999px;
        padding: 2px 8px;
        margin: 2px 4px 2px 0;
        font-size: 12px;
        font-weight: 700;
      }
      div[data-testid="stChatMessage"] {
        border: 1px solid var(--agent-border);
        border-radius: 8px;
        background: var(--agent-panel);
      }
      .stButton > button {
        border-radius: 6px;
      }
      textarea {
        border-radius: 8px !important;
      }
    </style>
    """,
    unsafe_allow_html=True,
)


def runtime_key(provider_name: str, version: str, model: str | None) -> str:
    return "|".join([provider_name, version, model or ""])


@st.cache_resource(show_spinner=False)
def load_runtime(provider_name: str, version: str, model: str | None) -> dict[str, Any]:
    load_lab_env(ROOT)
    system_prompt_path = ARTIFACTS_DIR / "system_prompt.md"
    tools_path = ARTIFACTS_DIR / "tools.yaml"
    system_prompt = system_prompt_path.read_text(encoding="utf-8")
    declarations = load_tool_declarations(tools_path)
    provider = make_provider(provider_name)
    selected_model = model or getattr(provider, "default_model", None)
    artifact_version = build_artifact_version(version, system_prompt_path, tools_path)

    return {
        "provider": provider,
        "provider_name": provider_name,
        "model": model,
        "selected_model": selected_model,
        "version": version,
        "system_prompt": system_prompt,
        "tools": to_openai_tools(declarations),
        "tool_names": [item["name"] for item in declarations],
        "artifact_version": artifact_version,
        "system_prompt_path": system_prompt_path,
        "tools_path": tools_path,
    }


def create_transcript(runtime: dict[str, Any], history_window: int, max_tool_rounds: int) -> tuple[Path, dict[str, Any]]:
    timestamp = datetime.now().strftime("%Y%m%dT%H%M%S%f")
    transcript_id = "_".join([
        safe_slug(runtime["version"]),
        safe_slug(runtime["provider_name"]),
        timestamp,
    ])
    transcript_path = TRANSCRIPTS_DIR / f"{transcript_id}.transcript.json"
    transcript = {
        "transcript_id": transcript_id,
        **artifact_version_dict(runtime["artifact_version"]),
        "provider": runtime["provider_name"],
        "model": runtime["selected_model"],
        "system_prompt": str(runtime["system_prompt_path"]),
        "tools": str(runtime["tools_path"]),
        "history_window": history_window,
        "max_tool_rounds": max_tool_rounds,
        "created_at": now_iso(),
        "updated_at": now_iso(),
        "turns": [],
    }
    write_transcript(transcript_path, transcript)
    return transcript_path, transcript


def reset_chat(runtime: dict[str, Any], history_window: int, max_tool_rounds: int) -> None:
    transcript_path, transcript = create_transcript(runtime, history_window, max_tool_rounds)
    st.session_state.messages = []
    st.session_state.history = []
    st.session_state.turns = []
    st.session_state.transcript_path = transcript_path
    st.session_state.transcript = transcript
    st.session_state.runtime_key = runtime_key(runtime["provider_name"], runtime["version"], runtime["model"])


def render_metric(label: str, value: str) -> None:
    st.markdown(
        f"""
        <div class="metric-card">
          <div class="metric-label">{label}</div>
          <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_tool_events(events: list[dict[str, Any]]) -> None:
    if not events:
        return
    names = [event.get("tool", "tool") for event in events]
    chips = "".join(f'<span class="tool-chip">{name}</span>' for name in names)
    st.markdown(chips, unsafe_allow_html=True)
    with st.expander(f"Inspect {len(events)} tool event(s)", expanded=False):
        for index, event in enumerate(events, start=1):
            result = event.get("result", {})
            has_error = isinstance(result, dict) and result.get("error")
            label = "error" if has_error else "ok"
            st.markdown(f"**{index}. {event.get('tool', 'tool')}** · `{label}`")
            st.code(json_text({"args": event.get("args", {}), "result": result}, max_chars=10000), language="json")


def display_text(text: str | None) -> str:
    cleaned = clean_assistant_text(text)
    return cleaned or "Done. Inspect the tool events below for details."


with st.sidebar:
    st.title("Research Agent")
    provider_name = st.selectbox("Provider", ["gemini", "openrouter", "openai", "anthropic"], index=0)
    version = st.text_input("Artifact version", value="v3")
    model_override = st.text_input("Model override", value="")
    history_window = st.slider("History window", 1, 10, 5)
    max_tool_rounds = st.slider("Max tool rounds", 1, 6, 4)
    st.divider()
    new_chat = st.button("New Chat", use_container_width=True)

model = model_override.strip() or None
runtime = load_runtime(provider_name, version, model)
current_key = runtime_key(provider_name, version, model)

if (
    "messages" not in st.session_state
    or st.session_state.get("runtime_key") != current_key
    or new_chat
):
    reset_chat(runtime, history_window, max_tool_rounds)

st.markdown(
    """
    <section class="agent-hero">
      <h1 class="agent-title">Research Agent Tool Eval</h1>
      <p class="agent-subtitle">Live browser UI for routing, tool execution, transcripts, and confirmation boundaries.</p>
    </section>
    """,
    unsafe_allow_html=True,
)

metric_cols = st.columns([1.1, 1.2, 2.2])
with metric_cols[0]:
    render_metric("Provider", provider_name)
with metric_cols[1]:
    render_metric("Model", runtime["selected_model"] or "default")
with metric_cols[2]:
    render_metric("Artifact", runtime["artifact_version"].artifact_version)

st.sidebar.caption(f"Transcript: `{st.session_state.transcript_path}`")
st.sidebar.caption(f"Tools: {len(runtime['tool_names'])}")
with st.sidebar.expander("Available tools", expanded=False):
    st.write(", ".join(runtime["tool_names"]))

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        content = message["content"]
        if message["role"] == "assistant":
            content = display_text(content)
        st.markdown(content)
        if message["role"] == "assistant":
            render_tool_events(message.get("tool_events", []))

prompt = st.chat_input("Ask for news, URL reading, source checks, policy, papers, or Telegram publishing...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    turn_index = len(st.session_state.turns) + 1
    messages = [
        {"role": "system", "content": runtime["system_prompt"]},
        *trim_history(st.session_state.history, history_window),
        {"role": "user", "content": prompt},
    ]
    turn_record: dict[str, Any] = {
        "turn_index": turn_index,
        "started_at": now_iso(),
        "user": prompt,
        "status": "started",
        "assistant_text": None,
        "rounds": [],
        "tool_events": [],
    }

    with st.chat_message("assistant"):
        with st.spinner("Running model and tools..."):
            try:
                result = run_model_tool_loop(
                    provider=runtime["provider"],
                    messages=messages,
                    tools=runtime["tools"],
                    model=model,
                    max_tool_rounds=max_tool_rounds,
                )
                assistant_text = display_text(result["assistant_text"])
                turn_record.update(result)
                turn_record["assistant_text"] = assistant_text
                st.markdown(assistant_text)
                render_tool_events(result.get("tool_events", []))
                st.session_state.history.append({"role": "user", "content": prompt})
                st.session_state.history.append({"role": "assistant", "content": assistant_text})
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": assistant_text,
                    "tool_events": result.get("tool_events", []),
                })
            except Exception as exc:
                assistant_text = f"ERROR: {type(exc).__name__}: {exc}"
                turn_record.update({"status": "provider_error", "error": assistant_text})
                st.error(assistant_text)
                st.session_state.messages.append({"role": "assistant", "content": assistant_text, "tool_events": []})

    turn_record["ended_at"] = now_iso()
    st.session_state.turns.append(turn_record)
    st.session_state.transcript["turns"].append(turn_record)
    write_transcript(st.session_state.transcript_path, st.session_state.transcript)
