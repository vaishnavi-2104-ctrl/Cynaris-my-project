"""Sidebar component: model selection, Ollama status, navigation."""

import streamlit as st
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from frontend.api_client import get_health, get_models


def render_sidebar() -> dict:
    """Render the sidebar and return selected settings."""
    with st.sidebar:
        st.markdown("## ⚙️ Configuration")
        st.divider()

        # --- Ollama Status ---
        st.markdown("### 🔌 Ollama Status")
        health = get_health()
        if health.get("success") and health.get("ollama_status") == "online":
            st.markdown('<span class="status-online">● ONLINE</span>', unsafe_allow_html=True)
            st.caption(f"URL: {health.get('ollama_url', 'N/A')}")
        else:
            st.markdown('<span class="status-offline">● OFFLINE</span>', unsafe_allow_html=True)
            st.caption("Start Ollama: `ollama serve`")
            if not health.get("success"):
                st.error("⚠️ Backend not reachable. Run `start_backend.bat`")

        st.divider()

        # --- Model Selection ---
        st.markdown("### 🤖 Model")
        models_data = get_models()
        available_models = []
        if models_data.get("success") and models_data.get("models"):
            available_models = [m["name"] for m in models_data["models"]]

        if not available_models:
            available_models = ["llama3", "mistral"]
            st.warning("No models detected. Install one:\n`ollama pull llama3`")

        default_model = st.session_state.get("selected_model", available_models[0])
        if default_model not in available_models:
            default_model = available_models[0]

        selected_model = st.selectbox(
            "Select Model",
            options=available_models,
            index=available_models.index(default_model),
            key="model_selector",
        )
        st.session_state["selected_model"] = selected_model

        # Quick model info
        model_descriptions = {
            "llama3": "Meta Llama 3 — fast, capable",
            "mistral": "Mistral 7B — efficient, accurate",
        }
        for key, desc in model_descriptions.items():
            if key in selected_model:
                st.caption(f"ℹ️ {desc}")
                break

        st.divider()

        # --- Temperature ---
        st.markdown("### 🌡️ Temperature")
        temperature = st.slider(
            "Creativity (0=precise, 1=creative)",
            min_value=0.0, max_value=1.5,
            value=st.session_state.get("temperature", 0.7),
            step=0.1,
            key="temp_slider",
        )
        st.session_state["temperature"] = temperature

        st.divider()

        # --- Tools Toggle ---
        st.markdown("### 🔧 Features")
        use_tools = st.toggle("Enable Tools", value=True, key="use_tools")
        use_memory = st.toggle("Use Memory Context", value=True, key="use_memory")

        st.divider()

        # --- Navigation ---
        st.markdown("### 📍 Navigation")
        page = st.radio(
            "Go to",
            options=["💬 Chat", "🧠 Memory", "🎯 Career Guidance", "🛒 ShopSmart Classifier", "⚙️ Settings"],
            key="nav_page",
            label_visibility="collapsed",
        )

        st.divider()

        # --- Version ---
        st.caption("Local AI Assistant v1.0.0")
        st.caption("Powered by Ollama 🦙")

    return {
        "model": selected_model,
        "temperature": temperature,
        "use_tools": use_tools,
        "use_memory": use_memory,
        "page": page,
    }
