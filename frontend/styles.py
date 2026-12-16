"""Custom CSS injected into Streamlit."""

CUSTOM_CSS = """
<style>
/* ---- Global ---- */
.stApp {
    background-color: #0f1117;
    color: #e0e0e0;
}

/* ---- Header ---- */
.main-header {
    background: linear-gradient(135deg, #1a1f3a 0%, #0d1b2a 100%);
    padding: 1.5rem 2rem;
    border-radius: 12px;
    margin-bottom: 1.5rem;
    border: 1px solid #2d3561;
    box-shadow: 0 4px 20px rgba(0,0,0,0.4);
}
.main-header h1 {
    color: #00d4ff;
    font-size: 2rem;
    font-weight: 700;
    margin: 0;
    letter-spacing: 1px;
}
.main-header p {
    color: #8899aa;
    margin: 0.3rem 0 0 0;
    font-size: 0.95rem;
}

/* ---- Status badges ---- */
.status-online {
    background: #1a3a2a;
    color: #00e676;
    padding: 4px 10px;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: 600;
    border: 1px solid #00e676;
    display: inline-block;
}
.status-offline {
    background: #3a1a1a;
    color: #ff5252;
    padding: 4px 10px;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: 600;
    border: 1px solid #ff5252;
    display: inline-block;
}
.status-mock {
    background: #2a2a1a;
    color: #ffb300;
    padding: 4px 10px;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: 600;
    border: 1px solid #ffb300;
    display: inline-block;
}

/* ---- Chat messages ---- */
.chat-message-user {
    background: #1e2d4a;
    border-left: 4px solid #00d4ff;
    padding: 12px 16px;
    border-radius: 8px;
    margin: 8px 0;
}
.chat-message-assistant {
    background: #1a2a1e;
    border-left: 4px solid #00e676;
    padding: 12px 16px;
    border-radius: 8px;
    margin: 8px 0;
}
.chat-message-role {
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 6px;
    color: #8899aa;
}
.chat-message-content {
    color: #e0e0e0;
    line-height: 1.6;
}

/* ---- Tool badge ---- */
.tool-badge {
    background: #2a1a3a;
    color: #ce93d8;
    padding: 3px 8px;
    border-radius: 12px;
    font-size: 0.75rem;
    border: 1px solid #ce93d8;
    display: inline-block;
    margin-top: 6px;
}

/* ---- Cards ---- */
.info-card {
    background: #1a1f3a;
    border: 1px solid #2d3561;
    border-radius: 10px;
    padding: 1rem 1.2rem;
    margin: 0.5rem 0;
}
.info-card h4 {
    color: #00d4ff;
    margin: 0 0 8px 0;
    font-size: 0.95rem;
}

/* ---- Sidebar ---- */
section[data-testid="stSidebar"] {
    background-color: #0d1117;
    border-right: 1px solid #1e2a3a;
}

/* ---- Buttons ---- */
.stButton > button {
    background: linear-gradient(135deg, #1a4a6a, #0d2a4a);
    color: #00d4ff;
    border: 1px solid #00d4ff;
    border-radius: 8px;
    font-weight: 600;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #0d2a4a, #1a4a6a);
    border-color: #00e676;
    color: #00e676;
}
</style>
"""
