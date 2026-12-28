"""
ShopSmart Retail — Streamlit UI Page
Product Category Classifier with confusion matrix visualization.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import requests
import json
import pandas as pd

BACKEND = "http://127.0.0.1:8000"


def _get(endpoint):
    try:
        r = requests.get(f"{BACKEND}{endpoint}", timeout=10)
        return r.json()
    except Exception as e:
        return {"success": False, "error": str(e)}


def _post(endpoint, payload):
    try:
        r = requests.post(f"{BACKEND}{endpoint}", json=payload, timeout=15)
        return r.json()
    except Exception as e:
        return {"success": False, "error": str(e)}


def render_classifier_page():
    st.markdown("## 🛒 ShopSmart Retail — Product Category Classifier")
    st.caption("TF-IDF + Naive Bayes classifier trained on 150 e-commerce products across 10 categories")

    # Health check
    health = _get("/classifier/health")
    if health.get("trained"):
        acc = health.get("accuracy")
        st.markdown(
            f'<span style="background:#1a3a2a;color:#00e676;padding:5px 12px;'
            f'border-radius:20px;font-weight:600;border:1px solid #00e676">'
            f'✅ Model Ready — Accuracy: {acc}%</span>',
            unsafe_allow_html=True
        )
    else:
        st.error("⚠️ Model not trained yet. Run: `python shopsmart/classifier.py` first.")
        st.code("python shopsmart/classifier.py")
        return

    st.divider()

    tab1, tab2, tab3 = st.tabs(["🔍 Predict Category", "📊 Model Performance", "📦 Dataset Info"])

    # ---- TAB 1: Predict ----
    with tab1:
        st.markdown("### Predict Product Category")
        st.caption("Enter a product name and description to classify it into one of 10 categories.")

        col1, col2 = st.columns([1, 1])
        with col1:
            st.markdown("**Try a sample product:**")
            samples_data = _get("/classifier/sample-products")
            samples = samples_data.get("samples", [])
            sample_names = ["— Select a sample —"] + [s["name"] for s in samples]
            selected = st.selectbox("Sample Products", sample_names, key="sample_sel")

            if selected != "— Select a sample —":
                match = next((s for s in samples if s["name"] == selected), None)
                if match:
                    st.session_state["clf_name"] = match["name"]
                    st.session_state["clf_desc"] = match["description"]

        with st.form("predict_form"):
            product_name = st.text_input(
                "Product Name *",
                value=st.session_state.get("clf_name", ""),
                placeholder="e.g. Wireless Bluetooth Headphones"
            )
            description = st.text_area(
                "Product Description (optional)",
                value=st.session_state.get("clf_desc", ""),
                height=80,
                placeholder="e.g. noise cancelling over ear bluetooth 30 hour battery"
            )
            predict_btn = st.form_submit_button("🔍 Classify Product", type="primary",
                                                use_container_width=True)

        if predict_btn and product_name.strip():
            with st.spinner("Classifying..."):
                result = _post("/classifier/predict", {
                    "product_name": product_name,
                    "description": description,
                })

            if result.get("predicted_category"):
                cat = result["predicted_category"]
                conf = result["confidence"] * 100

                # Category emoji map
                emoji = {
                    "Electronics": "📱", "Clothing": "👕", "Home & Kitchen": "🏠",
                    "Books": "📚", "Sports & Outdoors": "⚽", "Beauty & Personal Care": "💄",
                    "Toys & Games": "🎮", "Automotive": "🚗", "Garden & Outdoor": "🌱",
                    "Health & Wellness": "💊",
                }.get(cat, "📦")

                st.success(f"**{emoji} Predicted Category: {cat}**")
                st.metric("Confidence", f"{conf:.1f}%")

                st.markdown("**Top 3 Predictions:**")
                for item in result.get("top_3", []):
                    pct = item["probability"] * 100
                    st.progress(item["probability"],
                                text=f"{item['category']}: {pct:.1f}%")
            else:
                st.error(f"Prediction failed: {result.get('detail', result.get('error'))}")

        elif predict_btn:
            st.warning("Please enter a product name.")

    # ---- TAB 2: Performance ----
    with tab2:
        st.markdown("### Model Performance Metrics")

        metrics = _get("/classifier/metrics")
        if metrics.get("success"):
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Accuracy", f"{metrics['accuracy_pct']}%")
            col2.metric("Total Products", metrics["total_samples"])
            col3.metric("Training Set", metrics["train_samples"])
            col4.metric("Test Set", metrics["test_samples"])

            st.divider()
            st.markdown("**Algorithm:** TF-IDF Vectorizer (bigrams, 10k features) + Multinomial Naive Bayes")
            st.markdown("**Categories:** " + " | ".join(metrics.get("categories", [])))

        # Confusion Matrix
        st.markdown("### Confusion Matrix")
        cm_data = _get("/classifier/metrics/confusion-matrix")
        if cm_data.get("success"):
            categories = cm_data["categories"]
            cm = cm_data["confusion_matrix"]
            df_cm = pd.DataFrame(cm, index=categories, columns=categories)

            st.markdown("*Rows = Actual, Columns = Predicted*")
            # Style the dataframe
            st.dataframe(
                df_cm.style.background_gradient(cmap="Blues"),
                use_container_width=True,
            )

            # Per-class accuracy
            st.markdown("### Per-Category Accuracy")
            correct = [cm[i][i] for i in range(len(categories))]
            totals = [sum(cm[i]) for i in range(len(categories))]
            per_class = pd.DataFrame({
                "Category": categories,
                "Correct": correct,
                "Total": totals,
                "Accuracy %": [round(c/t*100, 1) if t > 0 else 0
                               for c, t in zip(correct, totals)]
            })
            st.dataframe(per_class, use_container_width=True, hide_index=True)
        else:
            st.info("Train the model to see the confusion matrix.")

    # ---- TAB 3: Dataset ----
    with tab3:
        st.markdown("### Dataset Overview")
        st.markdown("""
        | Property | Value |
        |---|---|
        | Total Products | 150 |
        | Categories | 10 |
        | Products per Category | 15 |
        | Features | Product Name + Description |
        | Train / Test Split | 80% / 20% |
        | Algorithm | TF-IDF + Multinomial Naive Bayes |
        """)

        cats_data = _get("/classifier/categories")
        if cats_data.get("success"):
            st.markdown("**Product Categories:**")
            cats = cats_data["categories"]
            col1, col2 = st.columns(2)
            for i, cat in enumerate(cats):
                emoji = {
                    "Electronics": "📱", "Clothing": "👕", "Home & Kitchen": "🏠",
                    "Books": "📚", "Sports & Outdoors": "⚽", "Beauty & Personal Care": "💄",
                    "Toys & Games": "🎮", "Automotive": "🚗", "Garden & Outdoor": "🌱",
                    "Health & Wellness": "💊",
                }.get(cat, "📦")
                if i % 2 == 0:
                    col1.write(f"{emoji} {cat}")
                else:
                    col2.write(f"{emoji} {cat}")

        # Load actual CSV preview
        data_path = os.path.join(os.path.dirname(__file__), "data", "products.csv")
        if os.path.exists(data_path):
            st.markdown("**Sample Data (first 10 rows):**")
            df = pd.read_csv(data_path)
            st.dataframe(df.head(10)[["product_id", "product_name", "category",
                                      "price", "rating"]], use_container_width=True,
                         hide_index=True)
            st.caption(f"Full dataset: {len(df)} products")


if __name__ == "__main__":
    st.set_page_config(page_title="ShopSmart Classifier", page_icon="🛒", layout="wide")
    render_classifier_page()
