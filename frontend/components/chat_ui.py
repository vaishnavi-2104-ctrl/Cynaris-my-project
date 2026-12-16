"""Chat interface component."""

import streamlit as st
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from frontend.api_client import send_chat, clear_history


def _render_message(role: str, content: str, tool_used: str = None):
    """Render a single chat message bubble."""
    if role == "user":
        css_class = "chat-message-user"
        label = "👤 You"
    else:
        css_class = "chat-message-assistant"
        label = "🤖 Assistant"

    tool_badge = ""
    if tool_used:
        tool_badge = f'<div class="tool-badge">🔧 Tool: {tool_used}</div>'

    st.markdown(
        f"""
        <div class="{css_class}">
            <div class="chat-message-role">{label}</div>
            <div class="chat-message-content">{content}</div>
            {tool_badge}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_chat(config: dict):
    """Full chat interface."""
    st.markdown("## 💬 Chat with Your AI Assistant")

    model = config.get("model", "llama3")
    temperature = config.get("temperature", 0.7)
    use_tools = config.get("use_tools", True)
    use_memory = config.get("use_memory", True)

    # Init session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "conversation_id" not in st.session_state:
        st.session_state.conversation_id = None

    # --- Controls row ---
    col1, col2, col3 = st.columns([3, 1, 1])
    with col2:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.conversation_id = None
            clear_history()
            st.rerun()
    with col3:
        st.caption(f"Model: **{model}**")

    st.divider()

    # --- Message History ---
    chat_container = st.container()
    with chat_container:
        if not st.session_state.messages:
            st.markdown(
                """
                <div class="info-card">
                    <h4>👋 Welcome to Local AI Assistant!</h4>
                    <p>Ask me anything. I can help with:</p>
                    <ul>
                        <li>Technical questions and Python development</li>
                        <li>Career guidance and learning roadmaps</li>
                        <li>Mathematical calculations</li>
                        <li>Date/time queries</li>
                        <li>Remembering information across sessions</li>
                    </ul>
                </div>
                """,
                unsafe_allow_html=True,
            )
        for msg in st.session_state.messages:
            _render_message(
                msg["role"],
                msg["content"],
                msg.get("tool_used"),
            )

    # --- System Prompt Expander ---
    with st.expander("⚙️ Custom System Prompt"):
        custom_prompt = st.text_area(
            "System Prompt",
            value=st.session_state.get("system_prompt", ""),
            height=120,
            placeholder="Leave empty to use the default assistant persona...",
            key="system_prompt_input",
        )
        if st.button("Save System Prompt"):
            st.session_state["system_prompt"] = custom_prompt
            st.success("System prompt saved for this session.")

    st.divider()

    # --- Input ---
    with st.form("chat_form", clear_on_submit=True):
        user_input = st.text_area(
            "Your message",
            placeholder="Type your message here... (Shift+Enter for new line)",
            height=100,
            key="user_input",
            label_visibility="collapsed",
        )
        col_send, col_examples = st.columns([1, 3])
        with col_send:
            submitted = st.form_submit_button("Send ➤", use_container_width=True, type="primary")

        with col_examples:
            st.caption("Try: 'What is 15% of 2500?' | 'What date is it?' | 'Career advice for AI?'")

    # --- Process submission ---
    if submitted and user_input.strip():
        st.session_state.messages.append({"role": "user", "content": user_input})

        with st.spinner("🤖 Thinking..."):
            response = send_chat(
                message=user_input,
                model=model,
                conversation_id=st.session_state.conversation_id,
                system_prompt=st.session_state.get("system_prompt") or None,
                temperature=temperature,
                use_tools=use_tools,
                use_memory=use_memory,
            )

        if response.get("success"):
            st.session_state.conversation_id = response.get("conversation_id")
            st.session_state.messages.append({
                "role": "assistant",
                "content": response.get("message", ""),
                "tool_used": response.get("tool_used"),
            })
        else:
            error_msg = response.get("error", "Unknown error occurred.")
            st.session_state.messages.append({
                "role": "assistant",
                "content": f"⚠️ Error: {error_msg}",
            })

        st.rerun()
