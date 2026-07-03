import streamlit as st
from main import ask, MODELS, PRICES

st.set_page_config(
    page_title="Multi-Model AI Comparison",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── session state ──────────────────────────────────────────────────────────────
for k, v in [("running", False), ("results", {}), ("question", "")]:
    if k not in st.session_state:
        st.session_state[k] = v

# ── visual config per model ────────────────────────────────────────────────────
META = {
    "deepseek/deepseek-chat-v3": {
        "label":  "DeepSeek Chat V3",
        "vendor": "DeepSeek",
        "icon":   "🔵",
        "color":  "#22d3ee",
        "border": "rgba(34,211,238,0.30)",
        "bg":     "rgba(34,211,238,0.07)",
        "glow":   "rgba(34,211,238,0.50)",
    },
    "openai/gpt-4o-mini": {
        "label":  "GPT-4o Mini",
        "vendor": "OpenAI",
        "icon":   "🟣",
        "color":  "#a78bfa",
        "border": "rgba(167,139,250,0.30)",
        "bg":     "rgba(167,139,250,0.07)",
        "glow":   "rgba(167,139,250,0.50)",
    },
}

def price_note(model_id):
    p = PRICES.get(model_id, {})
    return f"${p.get('input',0):.2f} input · ${p.get('output',0):.2f} output / 1M tokens"

# ── CSS ────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@600;700;800&display=swap');

* { box-sizing: border-box; }

[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(ellipse 70% 55% at 8%   5%,  rgba(34,211,238,0.09) 0%, transparent 60%),
        radial-gradient(ellipse 60% 45% at 92%  95%, rgba(167,139,250,0.11) 0%, transparent 60%),
        #030712 !important;
    background-attachment: fixed !important;
}
[data-testid="stAppViewContainer"]::before {
    content: "";
    position: fixed; inset: 0; pointer-events: none; z-index: 0;
    background: radial-gradient(rgba(148,163,184,0.04) 1px, transparent 1px);
    background-size: 30px 30px;
}
.main .block-container {
    padding-top: 0 !important;
    max-width: 1320px !important;
    position: relative; z-index: 1;
}
#MainMenu, footer, header, .stDeployButton { display: none !important; }

[data-testid="stSidebar"] {
    background: rgba(2,4,16,0.98) !important;
    border-right: 1px solid rgba(99,179,237,0.07) !important;
}
[data-testid="stSidebar"] label {
    color: #1e3a5f !important;
    font-size: 9px !important; font-weight: 700 !important;
    text-transform: uppercase !important; letter-spacing: 2px !important;
}

/* text area */
.stTextArea textarea {
    background: rgba(4,8,28,0.85) !important;
    border: 1px solid rgba(99,179,237,0.18) !important;
    border-radius: 14px !important;
    color: #bfdbfe !important;
    font-size: 15px !important; line-height: 1.8 !important;
    padding: 16px 18px !important; resize: none !important;
    font-family: 'Inter', sans-serif !important;
}
.stTextArea textarea:focus {
    border-color: rgba(59,130,246,0.5) !important;
    box-shadow: 0 0 0 3px rgba(59,130,246,0.08) !important;
}
.stTextArea textarea::placeholder { color: #0f2040 !important; }
div[data-testid="stTextArea"] label { display: none !important; }

/* button */
.stButton > button {
    background: linear-gradient(135deg, #1d4ed8 0%, #4f46e5 50%, #7c3aed 100%) !important;
    color: #fff !important; border: none !important;
    border-radius: 12px !important; padding: 14px 0 !important;
    font-size: 12px !important; font-weight: 800 !important;
    font-family: 'Space Grotesk', sans-serif !important;
    letter-spacing: 2.5px !important; text-transform: uppercase !important;
    width: 100% !important;
    box-shadow: 0 4px 24px rgba(29,78,216,0.5) !important;
    transition: transform 0.25s, box-shadow 0.25s !important;
}
.stButton > button:hover:not(:disabled) {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 36px rgba(29,78,216,0.7) !important;
}
.stButton > button:disabled { opacity: 0.22 !important; transform: none !important; }

/* spinner */
.stSpinner > div { border-top-color: #3b82f6 !important; }

/* markdown inside result columns */
.result-answer p {
    color: #94a3b8 !important;
    font-size: 14px !important;
    line-height: 1.85 !important;
    font-family: 'Inter', sans-serif !important;
    margin-bottom: 12px !important;
}
.result-answer ul, .result-answer ol {
    color: #94a3b8 !important;
    font-size: 14px !important;
    line-height: 1.8 !important;
    padding-left: 20px !important;
}
.result-answer code {
    background: rgba(30,58,138,0.3) !important;
    color: #93c5fd !important;
    border-radius: 5px !important;
    padding: 1px 6px !important;
    font-size: 12.5px !important;
}
.result-answer pre {
    background: rgba(5,12,40,0.85) !important;
    border: 1px solid rgba(59,130,246,0.15) !important;
    border-radius: 10px !important;
    padding: 14px !important;
    font-size: 12.5px !important;
    overflow-x: auto !important;
}
.result-answer strong { color: #e2e8f0 !important; }
.result-answer h1, .result-answer h2, .result-answer h3 {
    color: #cbd5e1 !important;
    font-family: 'Space Grotesk', sans-serif !important;
}

::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-thumb { background: rgba(99,179,237,0.2); border-radius: 2px; }

@keyframes fadeUp {
    from { opacity:0; transform:translateY(20px); }
    to   { opacity:1; transform:translateY(0); }
}
@keyframes shimmer {
    0%,100% { background-position: 0% 50%; }
    50%      { background-position: 100% 50%; }
}
@keyframes pulse {
    0%,100% { opacity:1; } 50% { opacity:0.3; }
}
@keyframes cardIn {
    from { opacity:0; transform:translateY(16px) scale(0.98); }
    to   { opacity:1; transform:translateY(0) scale(1); }
}
</style>
""", unsafe_allow_html=True)

# ── SIDEBAR ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding:6px 6px 22px;">
      <div style="display:flex;align-items:center;gap:12px;">
        <div style="width:42px;height:42px;border-radius:12px;flex-shrink:0;
            background:linear-gradient(135deg,#1d4ed8,#7c3aed);
            display:flex;align-items:center;justify-content:center;font-size:22px;
            box-shadow:0 0 22px rgba(29,78,216,0.55);">🧠</div>
        <div>
          <div style="font-family:'Space Grotesk',sans-serif;font-weight:800;font-size:18px;
              background:linear-gradient(135deg,#60a5fa,#a78bfa);
              -webkit-background-clip:text;-webkit-text-fill-color:transparent;
              background-clip:text;">NeuralBench</div>
          <div style="color:#1e3a5f;font-size:9px;letter-spacing:2.5px;
              text-transform:uppercase;font-weight:700;">AI Comparison</div>
        </div>
      </div>
      <div style="height:1px;margin-top:20px;
          background:linear-gradient(90deg,transparent,rgba(59,130,246,0.18),transparent);">
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div style="color:#1e3a5f;font-size:9px;font-weight:700;text-transform:uppercase;letter-spacing:2px;margin-bottom:10px;">⚙ Parameters</div>', unsafe_allow_html=True)
    st.slider("Temperature", 0.0, 2.0, 0.7, 0.1,
              help="Controls creativity. 0 = precise, 2 = very creative.")
    st.slider("Max Tokens", 256, 4096, 1024, 128,
              help="Maximum response length.")

    st.markdown("""
    <div style="height:1px;margin:18px 0 16px;
        background:linear-gradient(90deg,transparent,rgba(59,130,246,0.12),transparent);">
    </div>
    <div style="color:#1e3a5f;font-size:9px;font-weight:700;text-transform:uppercase;
        letter-spacing:2px;margin-bottom:12px;">◉ Active Models</div>
    """, unsafe_allow_html=True)

    for model_id in MODELS:
        m = META[model_id]
        st.markdown(f"""
        <div style="padding:12px 14px;border-radius:12px;margin-bottom:8px;
            background:{m['bg']};border:1px solid {m['border']};">
          <div style="display:flex;align-items:center;gap:8px;margin-bottom:5px;">
            <div style="width:7px;height:7px;border-radius:50%;flex-shrink:0;
                background:{m['color']};box-shadow:0 0 8px {m['color']};
                animation:pulse 2s ease-in-out infinite;"></div>
            <div style="color:#cbd5e1;font-size:12px;font-weight:600;
                font-family:'Space Grotesk',sans-serif;">{m['label']}</div>
          </div>
          <div style="color:#1e3a5f;font-size:10px;padding-left:15px;line-height:1.7;">
            {m['vendor']}<br>{price_note(model_id)}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("""
    <div style="height:1px;margin:14px 0;
        background:linear-gradient(90deg,transparent,rgba(59,130,246,0.1),transparent);">
    </div>
    <div style="background:rgba(59,130,246,0.04);border:1px solid rgba(59,130,246,0.09);
        border-radius:12px;padding:14px;color:#1e3a5f;font-size:11px;line-height:1.85;">
      Ask any question and compare responses from DeepSeek and OpenAI side by side —
      with real latency, token counts, and cost from each call.
    </div>""", unsafe_allow_html=True)

# ── HERO ───────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center;padding:60px 0 44px;
    animation:fadeUp 0.6s ease both;position:relative;z-index:1;">

  <div style="display:inline-flex;align-items:center;gap:10px;
      background:rgba(4,10,32,0.88);border:1px solid rgba(59,130,246,0.18);
      border-radius:50px;padding:6px 22px 6px 10px;margin-bottom:28px;">
    <div style="display:flex;align-items:center;gap:6px;
        background:rgba(34,197,94,0.1);border:1px solid rgba(34,197,94,0.24);
        border-radius:50px;padding:4px 12px;">
      <div style="width:7px;height:7px;border-radius:50%;background:#22c55e;
          box-shadow:0 0 10px #22c55e;animation:pulse 1.8s ease-in-out infinite;"></div>
      <span style="color:#22c55e;font-size:9px;font-weight:800;letter-spacing:2px;
          text-transform:uppercase;font-family:'Space Grotesk',sans-serif;">Live</span>
    </div>
    <span style="color:#60a5fa;font-size:10px;font-weight:700;letter-spacing:2.5px;
        text-transform:uppercase;font-family:'Space Grotesk',sans-serif;">
      OpenRouter · Real-Time Benchmark</span>
  </div>

  <h1 style="font-family:'Space Grotesk',sans-serif;
      font-size:clamp(42px,5.5vw,76px);font-weight:800;line-height:1.04;
      margin:0 0 20px;letter-spacing:-2.5px;
      background:linear-gradient(135deg,#e0f2fe 0%,#60a5fa 28%,#818cf8 58%,#e879f9 100%);
      background-size:280% 280%;
      -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;
      animation:shimmer 7s ease infinite;">
    Multi-Model<br>AI Comparison
  </h1>

  <p style="color:#334155;font-size:15px;font-weight:400;
      margin:0 auto;max-width:460px;line-height:1.9;">
    Ask a question. Get live answers from
    <span style="color:#22d3ee;font-weight:600;">DeepSeek Chat V3</span> and
    <span style="color:#a78bfa;font-weight:600;">GPT-4o Mini</span> —
    with real latency, token usage, and cost measured per call.
  </p>
</div>

<div style="height:1px;margin:0 4% 40px;
    background:linear-gradient(90deg,transparent,rgba(34,211,238,0.2),rgba(167,139,250,0.15),transparent);">
</div>
""", unsafe_allow_html=True)

# ── INPUT BOX ──────────────────────────────────────────────────────────────────
with st.container():
    st.markdown("""
    <div style="background:linear-gradient(135deg,rgba(5,12,38,0.80),rgba(8,18,52,0.60));
        border:1px solid rgba(99,179,237,0.14);border-radius:20px;
        padding:22px 26px 18px;margin-bottom:32px;
        box-shadow:0 8px 40px rgba(0,0,0,0.4);">
      <div style="display:flex;align-items:center;gap:8px;margin-bottom:12px;">
        <div style="width:6px;height:6px;border-radius:50%;background:#3b82f6;
            box-shadow:0 0 8px #3b82f6;"></div>
        <span style="color:#334155;font-size:9.5px;font-weight:700;text-transform:uppercase;
            letter-spacing:2.5px;font-family:'Space Grotesk',sans-serif;">
          Enter your question</span>
      </div>
    """, unsafe_allow_html=True)

    inp_col, btn_col = st.columns([5, 1], gap="large")
    with inp_col:
        question = st.text_area(
            "question",
            placeholder="e.g.  What is Retrieval Augmented Generation (RAG)?",
            height=90,
        )
    with btn_col:
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        clicked = st.button(
            "⚡  Compare",
            disabled=st.session_state.running,
            use_container_width=True,
        )
        st.markdown("""
        <div style="text-align:center;margin-top:8px;color:#1e3a5f;
            font-size:9.5px;letter-spacing:1.5px;
            font-family:'Space Grotesk',sans-serif;">2 models · live</div>
        """, unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

# ── BUTTON LOGIC ───────────────────────────────────────────────────────────────
if clicked:
    if not question.strip():
        st.warning("Please type a question before comparing.")
    else:
        st.session_state.running  = True
        st.session_state.question = question.strip()
        st.session_state.results  = {}
        st.rerun()

if st.session_state.running:
    with st.spinner("Calling models — this takes a few seconds…"):
        for model_id in MODELS:
            try:
                st.session_state.results[model_id] = ask(model_id, st.session_state.question)
            except Exception as e:
                st.session_state.results[model_id] = {"error": str(e)}
    st.session_state.running = False
    st.rerun()

# ── RESULTS or PLACEHOLDER ─────────────────────────────────────────────────────
results = st.session_state.results
has_results = bool(results)

if has_results:
    # summary stats bar
    latencies = {
        mid: r["latency"]
        for mid, r in results.items() if "error" not in r
    }
    costs = {
        mid: r["cost"]
        for mid, r in results.items() if "error" not in r
    }
    tokens = {
        mid: r["output_tokens"]
        for mid, r in results.items() if "error" not in r
    }

    if latencies:
        fastest_id  = min(latencies, key=latencies.get)
        cheapest_id = min(costs, key=costs.get)
        most_tok_id = max(tokens, key=tokens.get)

        st.markdown(f"""
        <div style="display:flex;gap:10px;flex-wrap:wrap;
            justify-content:center;margin-bottom:36px;">

          <div style="display:flex;align-items:center;gap:10px;
              background:rgba(34,211,238,0.06);border:1px solid rgba(34,211,238,0.18);
              border-radius:50px;padding:9px 20px;">
            <span style="font-size:15px;">⚡</span>
            <div>
              <div style="color:#22d3ee;font-size:9px;font-weight:800;
                  text-transform:uppercase;letter-spacing:2px;
                  font-family:'Space Grotesk',sans-serif;">Fastest</div>
              <div style="color:#64748b;font-size:12px;font-weight:600;margin-top:2px;
                  font-family:'Space Grotesk',sans-serif;">
                {META[fastest_id]['label']} · {latencies[fastest_id]:.2f}s</div>
            </div>
          </div>

          <div style="display:flex;align-items:center;gap:10px;
              background:rgba(167,139,250,0.06);border:1px solid rgba(167,139,250,0.18);
              border-radius:50px;padding:9px 20px;">
            <span style="font-size:15px;">💰</span>
            <div>
              <div style="color:#a78bfa;font-size:9px;font-weight:800;
                  text-transform:uppercase;letter-spacing:2px;
                  font-family:'Space Grotesk',sans-serif;">Cheapest</div>
              <div style="color:#64748b;font-size:12px;font-weight:600;margin-top:2px;
                  font-family:'Space Grotesk',sans-serif;">
                {META[cheapest_id]['label']} · ${costs[cheapest_id]:.6f}</div>
            </div>
          </div>

          <div style="display:flex;align-items:center;gap:10px;
              background:rgba(34,197,94,0.06);border:1px solid rgba(34,197,94,0.18);
              border-radius:50px;padding:9px 20px;">
            <span style="font-size:15px;">📝</span>
            <div>
              <div style="color:#34d399;font-size:9px;font-weight:800;
                  text-transform:uppercase;letter-spacing:2px;
                  font-family:'Space Grotesk',sans-serif;">Most Detailed</div>
              <div style="color:#64748b;font-size:12px;font-weight:600;margin-top:2px;
                  font-family:'Space Grotesk',sans-serif;">
                {META[most_tok_id]['label']} · {tokens[most_tok_id]} tokens</div>
            </div>
          </div>

        </div>
        """, unsafe_allow_html=True)

st.markdown("""
<div style="height:1px;background:linear-gradient(90deg,transparent,
    rgba(99,179,237,0.1),transparent);margin:0 4% 28px;"></div>
<div style="text-align:center;margin-bottom:24px;">
  <span style="color:#1e293b;font-size:9px;font-weight:700;text-transform:uppercase;
      letter-spacing:4px;font-family:'Space Grotesk',sans-serif;">
    ✦ &nbsp; Model Responses &nbsp; ✦
  </span>
</div>
""", unsafe_allow_html=True)

# ── TWO CARDS ──────────────────────────────────────────────────────────────────
col_a, col_b = st.columns(2, gap="large")
cols = [col_a, col_b]

for i, model_id in enumerate(MODELS):
    m   = META[model_id]
    res = results.get(model_id)

    with cols[i]:
        # ── card header (HTML) ─────────────────────────────────────────────────
        st.markdown(f"""
        <div style="
            background:linear-gradient(160deg,rgba(7,16,48,0.94),rgba(3,6,20,0.97));
            border:1px solid {m['border']};border-radius:22px;
            padding:26px 24px 20px;position:relative;overflow:hidden;
            animation:cardIn 0.5s cubic-bezier(0.16,1,0.3,1) {i*0.08:.2f}s both;
            box-shadow:0 4px 40px rgba(0,0,0,0.55);">

          <!-- glow corner -->
          <div style="position:absolute;top:-70px;right:-70px;width:220px;height:220px;
              border-radius:50%;pointer-events:none;
              background:radial-gradient(circle,{m['color']}0d 0%,transparent 65%);"></div>

          <!-- header -->
          <div style="display:flex;align-items:center;gap:14px;margin-bottom:20px;">
            <div style="width:52px;height:52px;border-radius:14px;flex-shrink:0;
                background:linear-gradient(135deg,{m['color']}18,{m['color']}30);
                border:1px solid {m['color']}3a;
                display:flex;align-items:center;justify-content:center;font-size:26px;
                box-shadow:0 0 26px {m['glow']};">{m['icon']}</div>
            <div style="flex:1;">
              <div style="color:#f1f5f9;font-family:'Space Grotesk',sans-serif;
                  font-weight:800;font-size:20px;line-height:1.1;letter-spacing:-0.3px;">
                {m['label']}</div>
              <div style="color:{m['color']}90;font-size:10px;text-transform:uppercase;
                  letter-spacing:2px;font-weight:700;margin-top:4px;
                  font-family:'Space Grotesk',sans-serif;">{m['vendor']}</div>
            </div>
            <div style="text-align:right;">
              <div style="color:#0f172a;font-size:9px;text-transform:uppercase;
                  letter-spacing:1.5px;margin-bottom:3px;">Model ID</div>
              <div style="color:#1e3a5f;font-size:9.5px;font-weight:500;">{model_id}</div>
            </div>
          </div>

          <!-- accent line -->
          <div style="height:1.5px;margin-bottom:20px;border-radius:1px;
              background:linear-gradient(90deg,{m['color']}65,{m['color']}18,transparent);">
          </div>
        """, unsafe_allow_html=True)

        # ── metrics (show real data or placeholder) ────────────────────────────
        if res and "error" not in res:
            lat  = res["latency"]
            cost = res["cost"]
            tin  = res["input_tokens"]
            tout = res["output_tokens"]
            bar  = int(lat / max(r.get("latency", 1) for r in results.values() if "error" not in r) * 100)

            st.markdown(f"""
            <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;margin-bottom:14px;">

              <div style="padding:14px 10px;border-radius:14px;text-align:center;
                  background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.055);">
                <div style="color:#1e3a5f;font-size:8px;font-weight:700;text-transform:uppercase;
                    letter-spacing:1.8px;margin-bottom:10px;
                    font-family:'Space Grotesk',sans-serif;">⚡ Latency</div>
                <div style="color:{m['color']};font-size:27px;font-weight:700;
                    line-height:1;letter-spacing:-1px;font-family:'Space Grotesk',sans-serif;">
                  {lat:.2f}s</div>
                <div style="background:rgba(255,255,255,0.05);border-radius:3px;
                    height:3px;margin-top:10px;overflow:hidden;">
                  <div style="height:100%;width:{bar}%;
                      background:linear-gradient(90deg,{m['color']},{m['color']}60);
                      border-radius:3px;"></div>
                </div>
              </div>

              <div style="padding:14px 10px;border-radius:14px;text-align:center;
                  background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.055);">
                <div style="color:#1e3a5f;font-size:8px;font-weight:700;text-transform:uppercase;
                    letter-spacing:1.8px;margin-bottom:10px;
                    font-family:'Space Grotesk',sans-serif;">💰 Cost</div>
                <div style="color:{m['color']};font-size:20px;font-weight:700;
                    line-height:1;letter-spacing:-0.5px;font-family:'Space Grotesk',sans-serif;">
                  ${cost:.6f}</div>
                <div style="color:#1e293b;font-size:9px;margin-top:10px;
                    font-family:'Space Grotesk',sans-serif;">per request</div>
              </div>

              <div style="padding:14px 10px;border-radius:14px;text-align:center;
                  background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.055);">
                <div style="color:#1e3a5f;font-size:8px;font-weight:700;text-transform:uppercase;
                    letter-spacing:1.8px;margin-bottom:10px;
                    font-family:'Space Grotesk',sans-serif;">📊 Tokens</div>
                <div style="color:{m['color']};font-size:27px;font-weight:700;
                    line-height:1;letter-spacing:-1px;font-family:'Space Grotesk',sans-serif;">
                  {tout}</div>
                <div style="color:#1e293b;font-size:9px;margin-top:10px;
                    font-family:'Space Grotesk',sans-serif;">{tin} in · {tout} out</div>
              </div>

            </div>

            <div style="display:flex;align-items:center;justify-content:center;
                padding:8px 14px;border-radius:10px;margin-bottom:22px;
                background:{m['bg']};border:1px solid {m['border']};">
              <span style="color:{m['color']}90;font-size:10px;font-weight:600;
                  font-family:'Space Grotesk',sans-serif;">
                {price_note(model_id)}</span>
            </div>
            """, unsafe_allow_html=True)

        elif res and "error" in res:
            st.markdown(f"""
            <div style="background:rgba(239,68,68,0.08);border:1px solid rgba(239,68,68,0.22);
                border-radius:14px;padding:18px;margin-bottom:20px;text-align:center;">
              <div style="font-size:24px;margin-bottom:8px;">⚠️</div>
              <div style="color:#fca5a5;font-size:13px;font-weight:600;
                  font-family:'Space Grotesk',sans-serif;margin-bottom:6px;">Request Failed</div>
              <div style="color:#f87171;font-size:12px;line-height:1.6;">
                {res['error']}</div>
            </div>
            """, unsafe_allow_html=True)

        else:
            # no results yet — show empty state placeholder
            st.markdown(f"""
            <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;margin-bottom:14px;">
              {''.join(f"""
              <div style="padding:14px 10px;border-radius:14px;text-align:center;
                  background:rgba(255,255,255,0.02);border:1px solid rgba(255,255,255,0.04);">
                <div style="height:8px;width:60%;border-radius:4px;margin:0 auto 12px;
                    background:rgba(255,255,255,0.06);"></div>
                <div style="height:28px;width:70%;border-radius:6px;margin:0 auto;
                    background:rgba(255,255,255,0.05);"></div>
              </div>""" for _ in range(3))}
            </div>
            <div style="padding:10px;border-radius:10px;margin-bottom:22px;
                background:rgba(255,255,255,0.02);border:1px solid rgba(255,255,255,0.04);">
              <div style="height:8px;width:55%;border-radius:4px;margin:0 auto;
                  background:rgba(255,255,255,0.05);"></div>
            </div>
            """, unsafe_allow_html=True)

        # ── response label ─────────────────────────────────────────────────────
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:14px;">
          <div style="flex:1;height:1px;background:rgba(255,255,255,0.055);"></div>
          <span style="color:{m['color']}75;font-size:9px;font-weight:700;
              text-transform:uppercase;letter-spacing:3px;
              font-family:'Space Grotesk',sans-serif;">Response</span>
          <div style="flex:1;height:1px;background:rgba(255,255,255,0.055);"></div>
        </div>
        """, unsafe_allow_html=True)

        # ── answer text — rendered by Streamlit markdown ───────────────────────
        if res and "error" not in res:
            st.markdown(
                f'<div class="result-answer" style="'
                f'border-left:2px solid {m["color"]}30;padding-left:16px;">'
                f'</div>',
                unsafe_allow_html=True,
            )
            # render the actual answer with Streamlit's markdown engine
            st.markdown(
                f'<div class="result-answer" style="padding-left:16px;'
                f'border-left:2px solid {m["color"]}30;">'
                + res["answer"].replace("\n", "<br>")
                + "</div>",
                unsafe_allow_html=True,
            )
        elif res and "error" in res:
            pass  # already shown above
        else:
            st.markdown("""
            <div style="padding-left:16px;">
              <div style="height:10px;width:88%;border-radius:4px;margin-bottom:10px;
                  background:rgba(255,255,255,0.05);"></div>
              <div style="height:10px;width:75%;border-radius:4px;margin-bottom:10px;
                  background:rgba(255,255,255,0.04);"></div>
              <div style="height:10px;width:82%;border-radius:4px;margin-bottom:10px;
                  background:rgba(255,255,255,0.035);"></div>
              <div style="height:10px;width:60%;border-radius:4px;
                  background:rgba(255,255,255,0.03);"></div>
            </div>
            """, unsafe_allow_html=True)

        # close the card div
        st.markdown("</div>", unsafe_allow_html=True)

# ── FOOTER ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="margin-top:52px;padding:18px 0 32px;
    border-top:1px solid rgba(99,179,237,0.05);
    text-align:center;position:relative;z-index:1;">
  <div style="font-family:'Space Grotesk',sans-serif;font-size:10px;font-weight:700;
      text-transform:uppercase;letter-spacing:3px;color:#0f172a;margin-bottom:7px;">
    Multi-Model AI Comparison · Powered by OpenRouter
  </div>
  <div style="color:#0f172a;font-size:11px;line-height:1.9;">
    Costs are estimates based on published per-token rates and may vary.
  </div>
</div>
""", unsafe_allow_html=True)
