"""Memory management panel."""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from frontend.api_client import get_memories, save_memory, delete_memory, clear_all_memories


def render_memory_panel():
    st.markdown("## 🧠 Memory Management")
    st.caption("Save information that persists across conversations and sessions.")

    tab1, tab2 = st.tabs(["📋 Saved Memories", "➕ Save New Memory"])

    # ---- Tab 1: View Memories ----
    with tab1:
        col1, col2 = st.columns([2, 1])
        with col1:
            category_filter = st.selectbox(
                "Filter by Category",
                options=["All", "general", "preference", "project", "skill", "career"],
                key="mem_cat_filter",
            )
        with col2:
            if st.button("🔄 Refresh", use_container_width=True):
                st.rerun()

        cat = None if category_filter == "All" else category_filter
        data = get_memories(category=cat)

        if not data.get("success"):
            st.error(f"Error: {data.get('error')}")
            return

        memories = data.get("memories", [])
        if not memories:
            st.info("No memories saved yet. Use the 'Save New Memory' tab to add some.")
        else:
            st.caption(f"**{len(memories)} entries stored**")
            for mem in memories:
                with st.expander(f"[{mem['category'].upper()}] {mem['key']}"):
                    st.write(mem["value"])
                    if mem.get("tags"):
                        st.caption(f"🏷️ Tags: {mem['tags']}")
                    st.caption(f"Last updated: {mem['updated_at'][:10]}")
                    if st.button(f"🗑️ Delete", key=f"del_{mem['id']}"):
                        result = delete_memory(mem["id"])
                        if result.get("success"):
                            st.success("Deleted.")
                            st.rerun()
                        else:
                            st.error(result.get("error"))

        st.divider()
        if st.button("⚠️ Clear All Memories", type="secondary"):
            result = clear_all_memories()
            if result.get("success"):
                st.success(f"Cleared {result.get('deleted', 0)} entries.")
                st.rerun()

    # ---- Tab 2: Save Memory ----
    with tab2:
        with st.form("save_memory_form"):
            st.markdown("**Save a new memory entry**")
            key = st.text_input("Key / Label", placeholder="e.g. 'preferred_language'")
            value = st.text_area("Value", placeholder="e.g. 'Python'", height=100)
            category = st.selectbox(
                "Category",
                options=["general", "preference", "project", "skill", "career"],
            )
            tags = st.text_input("Tags (optional, comma-separated)", placeholder="python, ai, learning")
            submitted = st.form_submit_button("💾 Save Memory", type="primary")

        if submitted:
            if not key.strip() or not value.strip():
                st.warning("Key and Value are required.")
            else:
                result = save_memory(key.strip(), value.strip(), category, tags.strip() or None)
                if result.get("success"):
                    st.success(f"✅ Memory '{key}' saved!")
                    st.balloons()
                else:
                    st.error(f"Error: {result.get('error')}")
