"""
Streamlit Frontend — Main Application Entry Point
Local AI Assistant: Your Private AI Workspace Powered by Ollama
"""

import sys
import os

# Ensure project root is importable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st

from frontend.styles import CUSTOM_CSS
from frontend.components.sidebar import render_sidebar
from frontend.components.chat_ui import render_chat
from frontend.components.memory_panel import render_memory_panel
from frontend.components.career_panel import render_career_panel
from frontend.components.settings_panel import render_settings_panel
from shopsmart.streamlit_page import render_classifier_page

# ------------------------------------------------------------------ #
#  Page Config
# ------------------------------------------------------------------ #
st.set_page_config(
    page_title="Local AI Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inject custom CSS
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ------------------------------------------------------------------ #
#  Header
# ------------------------------------------------------------------ #
st.markdown(
    """
    <div class="main-header">
        <h1>🤖 LOCAL AI ASSISTANT</h1>
        <p>Your Private AI Workspace Powered by Ollama</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------ #
#  Sidebar — returns configuration + selected page
# ------------------------------------------------------------------ #
config = render_sidebar()
page = config.get("page", "💬 Chat")

# ------------------------------------------------------------------ #
#  Page Routing
# ------------------------------------------------------------------ #
if page == "💬 Chat":
    render_chat(config)

elif page == "🧠 Memory":
    render_memory_panel()

elif page == "🎯 Career Guidance":
    render_career_panel()

elif page == "⚙️ Settings":
    render_settings_panel()

elif page == "🛒 ShopSmart Classifier":
    render_classifier_page()
