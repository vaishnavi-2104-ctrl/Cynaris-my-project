"""Settings panel."""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from frontend.api_client import get_settings, update_setting, get_tools


def render_settings_panel():
    st.markdown("## ⚙️ Settings & Configuration")

    tab1, tab2 = st.tabs(["🔧 Application Settings", "🛠️ Available Tools"])

    # ---- Settings ----
    with tab1:
        data = get_settings()
        if not data.get("success"):
            st.error(f"Cannot load settings: {data.get('error')}")
            return

        settings = data.get("settings", {})

        st.markdown("### System Prompt")
        sys_prompt = st.text_area(
            "Default System Prompt",
            value=settings.get("system_prompt", ""),
            height=180,
            key="settings_sys_prompt",
        )
        if st.button("💾 Save System Prompt", type="primary"):
            result = update_setting("system_prompt", sys_prompt)
            if result.get("success"):
                st.success("System prompt updated.")
            else:
                st.error(result.get("error"))

        st.divider()
        st.markdown("### Model Settings")

        col1, col2 = st.columns(2)
        with col1:
            default_model = st.text_input(
                "Default Model",
                value=settings.get("default_model", "llama3"),
                key="settings_model",
            )
        with col2:
            max_history = st.number_input(
                "Max History Messages",
                min_value=5, max_value=100,
                value=int(settings.get("max_history_messages", 20)),
                key="settings_history",
            )

        temperature_val = float(settings.get("temperature", 0.7))
        temperature = st.slider(
            "Default Temperature",
            min_value=0.0, max_value=1.5,
            value=temperature_val, step=0.1,
            key="settings_temp",
        )

        if st.button("💾 Save Model Settings"):
            for key, val in [
                ("default_model", default_model),
                ("max_history_messages", str(max_history)),
                ("temperature", str(temperature)),
            ]:
                update_setting(key, val)
            st.success("Settings saved.")

        st.divider()
        st.markdown("### Environment Info")
        st.code("""
Ollama URL:   http://localhost:11434
Backend URL:  http://localhost:8000
Database:     SQLite (./data/db/assistant.db)
CIA Mode:     Set CIA_MODE in .env
        """)

    # ---- Tools ----
    with tab2:
        st.markdown("### Registered Tools")
        tools_data = get_tools()
        if not tools_data.get("success"):
            st.error(f"Cannot load tools: {tools_data.get('error')}")
            return

        tools = tools_data.get("tools", [])
        for tool in tools:
            with st.expander(f"🔧 {tool['name']}"):
                st.write(tool["description"])
