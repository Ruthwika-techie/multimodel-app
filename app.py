import streamlit as st
import plotly.express as px
import pandas as pd
from main import ask, MODELS

# ───────────────── PAGE CONFIG ───────────────── #
st.set_page_config(
    page_title="Multi-Model AI Comparator",
    page_icon="🤖",
    layout="wide"
)

# ───────────────── DARK MODE ───────────────── #
dark_mode = st.toggle("🌙 Dark Mode")

bg = "#0f172a" if dark_mode else "#f5f7fb"
card = "#111827" if dark_mode else "white"
text = "white" if dark_mode else "#0f172a"
subtext = "#9ca3af" if dark_mode else "#64748b"

# ───────────────── CSS ───────────────── #
st.markdown(f"""
<style>

body {{
    background-color: {bg};
    color: {text};
}}

.main-title {{
    font-size: 42px;
    font-weight: 800;
    text-align: center;
    color: {text};
}}

.sub-title {{
    text-align: center;
    color: {subtext};
    margin-bottom: 20px;
}}

.card {{
    background: {card};
    padding: 20px;
    border-radius: 18px;
    box-shadow: 0 4px 18px rgba(0,0,0,0.15);
    margin-bottom: 20px;
}}

.response-card {{
    background: {card};
    color: {text};
    padding: 18px;
    border-radius: 16px;
    box-shadow: 0 3px 15px rgba(0,0,0,0.15);
    min-height: 200px;
}}

.metric-box {{
    background: {card};
    color: {text};
    padding: 15px;
    border-radius: 14px;
    text-align: center;
    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}}

div.stButton > button {{
    width: 100%;
    height: 55px;
    background: #2563eb;
    color: white;
    font-size: 18px;
    font-weight: bold;
    border-radius: 12px;
}}

div.stButton > button:hover {{
    background: #1d4ed8;
}}

</style>
""", unsafe_allow_html=True)

# ───────────────── HEADER ───────────────── #
st.markdown(f"""
<div class="card">
    <div class="main-title">🤖 Multi-Model AI Comparator</div>
    <div class="sub-title">
        Compare GPT • DeepSeek • Claude • Others in real-time
    </div>
</div>
""", unsafe_allow_html=True)

# ───────────────── INPUT ───────────────── #
col1, col2 = st.columns([3, 1])

with col1:
    question = st.text_area(
        "💬 Enter your question",
        height=130,
        placeholder="e.g. Explain Retrieval Augmented Generation (RAG)"
    )

with col2:
    selected_models = st.multiselect(
        "🤖 Models",
        MODELS,
        default=MODELS
    )

    run = st.button("🚀 Compare Models")

# ───────────────── RUN ───────────────── #
if run:

    if not question.strip():
        st.warning("Enter a question")
        st.stop()

    if not selected_models:
        st.warning("Select models")
        st.stop()

    results = {}

    with st.spinner("🤖 AI models are thinking..."):
        for m in selected_models:
            results[m] = ask(m, question)

    valid = [r for r in results.values() if "error" not in r]

    st.markdown("---")

    # ───────── SUMMARY ───────── #
    if valid:
        fastest = min(valid, key=lambda x: x["latency"])
        cheapest = min(valid, key=lambda x: x["cost"])

        c1, c2, c3 = st.columns(3)

        c1.markdown(f"""
        <div class="metric-box">
        <h3>🤖 Models</h3>
        <h2>{len(results)}</h2>
        </div>
        """, unsafe_allow_html=True)

        c2.markdown(f"""
        <div class="metric-box">
        <h3>⚡ Fastest</h3>
        <h2>{fastest['latency']:.2f}s</h2>
        </div>
        """, unsafe_allow_html=True)

        c3.markdown(f"""
        <div class="metric-box">
        <h3>💰 Cheapest</h3>
        <h2>${cheapest['cost']:.6f}</h2>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # ───────── RESPONSES ───────── #
    st.subheader("📋 Responses")

    cols = st.columns(len(selected_models))

    for col, model in zip(cols, selected_models):

        r = results[model]

        with col:
            st.markdown(f"### 🤖 {model.split('/')[-1]}")

            if "error" in r:
                st.error(r["error"])
                continue

            st.markdown(
                f"""
                <div class="response-card">
                {r['answer']}
                </div>
                """,
                unsafe_allow_html=True
            )

            st.metric("⚡ Latency", f"{r['latency']:.2f}s")
            st.metric("💰 Cost", f"${r['cost']:.6f}")
            st.metric("🔢 Tokens", f"{r['input_tokens']} / {r['output_tokens']}")

    st.markdown("---")

    # ───────── CHARTS ───────── #
    st.subheader("📊 Analytics")

    chart_data = []

    for m, r in results.items():
        if "error" not in r:
            chart_data.append({
                "Model": m.split("/")[-1],
                "Latency": r["latency"],
                "Cost": r["cost"],
                "Tokens": r["input_tokens"] + r["output_tokens"]
            })

    if chart_data:

        df = pd.DataFrame(chart_data)

        c1, c2 = st.columns(2)

        with c1:
            fig = px.bar(df, x="Model", y="Latency", color="Latency",
                         title="⚡ Latency")
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            fig = px.bar(df, x="Model", y="Cost", color="Cost",
                         title="💰 Cost")
            st.plotly_chart(fig, use_container_width=True)

        fig = px.bar(df, x="Model", y="Tokens", color="Tokens",
                     title="🔢 Tokens")
        st.plotly_chart(fig, use_container_width=True)

    # ───────── WINNER ───────── #
    st.markdown("---")

    winner = min(valid, key=lambda x: (x["latency"], x["cost"]))

    st.success(f"""
🏆 Best Model: Selected

⚡ Fast: {winner['latency']:.2f}s  
💰 Cheap: ${winner['cost']:.6f}
""")

# ───────────────── FOOTER ───────────────── #
st.markdown("---")
st.caption("🤖 Built with Streamlit + OpenRouter | AI Comparator Dashboard")