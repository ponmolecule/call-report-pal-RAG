import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from data_fetcher import get_bank_info, get_financials
from processor import build_text_chunks
from rag_engine import RAGEngine

st.set_page_config(
    page_title="Call Report Pal",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── DESIGN SYSTEM ────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@300;400;500;600;700&display=swap');

/* ── Root variables ── */
:root {
    --navy:      #0a0f1e;
    --navy-2:    #0d1526;
    --navy-3:    #111d35;
    --navy-4:    #162040;
    --amber:     #f0a500;
    --amber-dim: #c47f00;
    --green:     #00d4aa;
    --red:       #ff4d6d;
    --blue:      #4da6ff;
    --text:      #e8edf5;
    --text-dim:  #8a9bb8;
    --border:    rgba(240,165,0,0.15);
    --glow:      rgba(240,165,0,0.06);
}

/* ── Global reset ── */
html, body, [data-testid="stAppViewContainer"] {
    background: var(--navy) !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
    color: var(--text) !important;
}

[data-testid="stHeader"] { background: transparent !important; }

.block-container {
    padding: 1.5rem 2rem 2rem 2rem !important;
    max-width: 100% !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--navy-2) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] .block-container { padding: 1.5rem 1rem !important; }

/* ── Typography ── */
h1, h2, h3, h4 { font-family: 'IBM Plex Sans', sans-serif !important; color: var(--text) !important; }
p, li, span, div { font-family: 'IBM Plex Sans', sans-serif !important; }

/* ── Metrics ── */
[data-testid="stMetric"] {
    background: var(--navy-3) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    padding: 1rem 1.2rem !important;
    position: relative;
    overflow: hidden;
}
[data-testid="stMetric"]::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, var(--amber), transparent);
}
[data-testid="stMetric"] label {
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.65rem !important;
    letter-spacing: 0.12em !important;
    color: var(--text-dim) !important;
    text-transform: uppercase !important;
}
[data-testid="stMetric"] [data-testid="stMetricValue"] {
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 1.5rem !important;
    font-weight: 600 !important;
    color: var(--amber) !important;
}
[data-testid="stMetricDelta"] {
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.75rem !important;
}

/* ── Buttons ── */
.stButton > button {
    background: transparent !important;
    border: 1px solid var(--border) !important;
    color: var(--text-dim) !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.72rem !important;
    letter-spacing: 0.04em !important;
    border-radius: 4px !important;
    transition: all 0.2s ease !important;
    text-align: left !important;
}
.stButton > button:hover {
    background: var(--glow) !important;
    border-color: var(--amber) !important;
    color: var(--amber) !important;
}

/* ── Slider ── */
[data-testid="stSlider"] > div > div > div {
    background: var(--amber) !important;
}

/* ── Chat messages ── */
[data-testid="stChatMessage"] {
    background: var(--navy-3) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    margin-bottom: 0.75rem !important;
}

/* ── Chat input ── */
[data-testid="stChatInput"] {
    background: var(--navy-3) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
}
[data-testid="stChatInput"]:focus-within {
    border-color: var(--amber) !important;
    box-shadow: 0 0 0 2px rgba(240,165,0,0.15) !important;
}

/* ── Tabs ── */
[data-testid="stTabs"] button {
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.75rem !important;
    letter-spacing: 0.08em !important;
    color: var(--text-dim) !important;
}
[data-testid="stTabs"] button[aria-selected="true"] {
    color: var(--amber) !important;
    border-bottom-color: var(--amber) !important;
}

/* ── Divider ── */
hr { border-color: var(--border) !important; }

/* ── Selectbox / text_input ── */
[data-testid="stTextInput"] input, [data-baseweb="select"] {
    background: var(--navy-3) !important;
    border-color: var(--border) !important;
    color: var(--text) !important;
    font-family: 'IBM Plex Mono', monospace !important;
}

/* ── Section header ── */
.section-header {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: var(--amber);
    margin: 0 0 1rem 0;
    padding-bottom: 0.4rem;
    border-bottom: 1px solid var(--border);
}

/* ── Status badge ── */
.badge {
    display: inline-block;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.1em;
    padding: 0.2rem 0.6rem;
    border-radius: 3px;
    text-transform: uppercase;
    font-weight: 600;
}
.badge-green { background: rgba(0,212,170,0.12); color: #00d4aa; border: 1px solid rgba(0,212,170,0.3); }
.badge-amber { background: rgba(240,165,0,0.12); color: #f0a500; border: 1px solid rgba(240,165,0,0.3); }
.badge-red   { background: rgba(255,77,109,0.12); color: #ff4d6d; border: 1px solid rgba(255,77,109,0.3); }

/* ── Warning / info boxes ── */
[data-testid="stAlert"] {
    background: var(--navy-3) !important;
    border-color: var(--border) !important;
}
</style>
""", unsafe_allow_html=True)


# ── Plotly theme ──────────────────────────────────────────────────────────────
PLOT_BG   = "#0d1526"
PLOT_GRID = "rgba(240,165,0,0.07)"
AMBER     = "#f0a500"
GREEN     = "#00d4aa"
RED       = "#ff4d6d"
BLUE      = "#4da6ff"
TEXT_DIM  = "#8a9bb8"

def base_layout(title="", height=260):
    return dict(
        paper_bgcolor=PLOT_BG, plot_bgcolor=PLOT_BG,
        font=dict(family="IBM Plex Mono", color="#e8edf5", size=11),
        title=dict(text=title, font=dict(size=11, color=TEXT_DIM), x=0.02, y=0.97),
        xaxis=dict(gridcolor=PLOT_GRID, linecolor=PLOT_GRID, tickfont=dict(size=9)),
        yaxis=dict(gridcolor=PLOT_GRID, linecolor=PLOT_GRID, tickfont=dict(size=9), zeroline=False),
        height=height, margin=dict(l=50, r=20, t=36, b=36),
        showlegend=True,
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=9), orientation="h", y=-0.25),
    )


# ─── SIDEBAR ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding:0.75rem 0 1.25rem 0'>
        <div style='font-family:IBM Plex Mono;font-size:0.6rem;letter-spacing:0.2em;
                    text-transform:uppercase;color:#f0a500;margin-bottom:0.3rem'>
            FDIC · FFIEC 031
        </div>
        <div style='font-family:IBM Plex Sans;font-size:1.25rem;font-weight:700;color:#e8edf5;
                    line-height:1.2;margin-bottom:0.2rem'>
            Call Report<br/>Pal
        </div>
        <div style='font-family:IBM Plex Mono;font-size:0.68rem;color:#8a9bb8'>
            JPMorgan Chase Bank, N.A.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-header">CONFIG</div>', unsafe_allow_html=True)
    n_periods = st.slider("Quarters of history", 2, 16, 8, label_visibility="collapsed")
    st.caption("Quarters loaded: {}".format(n_periods))

    if st.button("↺  Refresh Live Data", use_container_width=True):
        st.cache_resource.clear()
        st.rerun()

    st.divider()
    st.markdown('<div class="section-header">SAMPLE QUERIES</div>', unsafe_allow_html=True)

    samples = [
        "What is the CET1 ratio trend?",
        "How has NIM evolved over time?",
        "Break down the loan portfolio.",
        "Is the bank well-capitalized?",
        "Compare domestic vs foreign deposits.",
        "How does ROA trend vs ROE?",
        "What is the ALLL coverage ratio?",
        "Explain the equity-to-asset ratio.",
    ]
    for q in samples:
        if st.button(q, use_container_width=True, key="sq_" + q[:14]):
            st.session_state["prefill"] = q

    st.divider()
    st.markdown("""
    <div style='font-family:IBM Plex Mono;font-size:0.6rem;color:#8a9bb8;line-height:1.7'>
        DATA  · FDIC Public API<br/>
        AI    · Claude (Anthropic)<br/>
        RAG   · TF-IDF Retrieval<br/>
        CERT  · 628
    </div>
    """, unsafe_allow_html=True)


# ─── API KEY ──────────────────────────────────────────────────────────────────
try:
    api_key = st.secrets["ANTHROPIC_API_KEY"]
except Exception:
    api_key = st.text_input("Anthropic API Key", type="password", placeholder="sk-ant-...")
    if not api_key:
        st.warning("Enter your Anthropic API key in the field above to continue.")
        st.stop()


# ─── DATA LOADING ─────────────────────────────────────────────────────────────
@st.cache_resource(show_spinner="Fetching live FDIC Call Report data...")
def load_engine(n, _key):
    bank   = get_bank_info()
    fins   = get_financials(n)
    chunks = build_text_chunks(bank, fins)
    eng    = RAGEngine(_key)
    eng.index(chunks)
    return bank, fins, eng

try:
    bank_info, financials, engine = load_engine(n_periods, api_key)
except Exception as e:
    st.error("Could not load data: {}".format(e))
    st.stop()


# ─── HELPERS ──────────────────────────────────────────────────────────────────
def fb(v):
    try: return "${:,.1f}B".format(float(v) / 1e6)
    except: return "N/A"

def fp(v):
    try: return "{:.2f}%".format(float(v))
    except: return "N/A"

def fv(v):
    try: return float(v)
    except: return None

def fd(a, b):
    try: return "{:+.2f}pp".format(float(a) - float(b))
    except: return None

def dt_label(repdte):
    s = str(repdte)
    return "{}/{}".format(s[4:6], s[:4]) if len(s) == 8 else str(repdte)

def get_series(field):
    out = []
    for p in reversed(financials):
        v = fv(p.get(field))
        out.append((dt_label(p.get("REPDTE", "")), v))
    return out


# ─── HEADER ──────────────────────────────────────────────────────────────────
st.markdown("""
<div style='display:flex;align-items:flex-end;justify-content:space-between;
            margin-bottom:1.5rem;padding-bottom:1rem;
            border-bottom:1px solid rgba(240,165,0,0.15)'>
    <div>
        <div style='font-family:IBM Plex Mono;font-size:0.6rem;letter-spacing:0.2em;
                    text-transform:uppercase;color:#f0a500;margin-bottom:0.3rem'>
            FFIEC CALL REPORT · FDIC CERT 628
        </div>
        <div style='font-family:IBM Plex Sans;font-size:1.9rem;font-weight:700;
                    color:#e8edf5;line-height:1.1'>
            JPMorgan Chase Bank, N.A.
        </div>
        <div style='font-family:IBM Plex Mono;font-size:0.75rem;color:#8a9bb8;margin-top:0.3rem'>
            AI-Powered Call Report Analysis &nbsp;·&nbsp; Powered by Claude
        </div>
    </div>
    <div style='text-align:right'>
        <span class='badge badge-green'>● LIVE DATA</span>&nbsp;
        <span class='badge badge-amber'>GSIB</span>&nbsp;
        <span class='badge badge-amber'>WELL-CAPITALIZED</span>
    </div>
</div>
""", unsafe_allow_html=True)


# ─── KEY METRICS ──────────────────────────────────────────────────────────────
if financials:
    p = financials[0]
    q = financials[1] if len(financials) > 1 else {}
    st.markdown('<div class="section-header">KEY METRICS — MOST RECENT QUARTER</div>', unsafe_allow_html=True)
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1: st.metric("TOTAL ASSETS",    fb(p.get("ASSET")))
    with c2: st.metric("CET1 RATIO",      fp(p.get("RBCT1EQ")), fd(p.get("RBCT1EQ"), q.get("RBCT1EQ")))
    with c3: st.metric("NET INT MARGIN",  fp(p.get("NIM")),     fd(p.get("NIM"),      q.get("NIM")))
    with c4: st.metric("ROA",             fp(p.get("ROA")),     fd(p.get("ROA"),      q.get("ROA")))
    with c5: st.metric("ROE",             fp(p.get("ROE")),     fd(p.get("ROE"),      q.get("ROE")))
    with c6: st.metric("NET INCOME YTD",  fb(p.get("NETINC")))

st.markdown("<br/>", unsafe_allow_html=True)


# ─── TABS ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["ANALYTICS", "BALANCE SHEET", "CHAT"])


# ── TAB 1: CHARTS ─────────────────────────────────────────────────────────────
with tab1:
    if len(financials) < 2:
        st.info("Load at least 2 quarters for charts.")
    else:
        row1_l, row1_r = st.columns(2)

        # Chart 1: NIM + ROA dual axis
        with row1_l:
            st.markdown('<div class="section-header">NET INTEREST MARGIN & ROA TREND</div>', unsafe_allow_html=True)
            nim_s = get_series("NIM")
            roa_s = get_series("ROA")
            labels = [x[0] for x in nim_s]
            nim_v  = [x[1] for x in nim_s]
            roa_v  = [x[1] for x in roa_s]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=labels, y=nim_v, name="NIM (%)",
                line=dict(color=AMBER, width=2.5),
                mode="lines+markers",
                marker=dict(size=5, color=AMBER),
            ))
            fig.add_trace(go.Scatter(
                x=labels, y=roa_v, name="ROA (%)",
                line=dict(color=GREEN, width=2, dash="dot"),
                mode="lines+markers",
                marker=dict(size=5, color=GREEN),
                yaxis="y2",
            ))
            layout = base_layout(height=280)
            layout["yaxis"]["ticksuffix"] = "%"
            layout["yaxis2"] = dict(
                overlaying="y", side="right",
                gridcolor="transparent", linecolor=PLOT_GRID,
                tickfont=dict(size=9, color=GREEN), ticksuffix="%", zeroline=False,
            )
            fig.update_layout(**layout)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        # Chart 2: Capital ratios
        with row1_r:
            st.markdown('<div class="section-header">CAPITAL RATIOS (BASEL III)</div>', unsafe_allow_html=True)
            cet1_s  = get_series("RBCT1EQ")
            t1_s    = get_series("RBC1AAJ")
            total_s = get_series("RBCRWAJ")
            labels  = [x[0] for x in cet1_s]

            fig2 = go.Figure()
            fig2.add_trace(go.Bar(
                x=labels, y=[x[1] for x in cet1_s], name="CET1",
                marker_color=AMBER, opacity=0.85,
            ))
            fig2.add_trace(go.Scatter(
                x=labels, y=[x[1] for x in t1_s], name="Tier 1",
                line=dict(color=GREEN, width=2), mode="lines+markers",
                marker=dict(size=4),
            ))
            fig2.add_trace(go.Scatter(
                x=labels, y=[x[1] for x in total_s], name="Total RBC",
                line=dict(color=BLUE, width=2, dash="dash"), mode="lines+markers",
                marker=dict(size=4),
            ))
            # Well-capitalized thresholds
            fig2.add_hline(y=6.5, line=dict(color=RED, width=1, dash="dot"),
                           annotation_text="CET1 min 6.5%", annotation_font_size=8,
                           annotation_font_color=RED)
            layout2 = base_layout(height=280)
            layout2["yaxis"]["ticksuffix"] = "%"
            layout2["barmode"] = "overlay"
            fig2.update_layout(**layout2)
            st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})

        st.markdown("<br/>", unsafe_allow_html=True)
        row2_l, row2_r = st.columns(2)

        # Chart 3: Deposits trend
        with row2_l:
            st.markdown('<div class="section-header">DEPOSIT COMPOSITION TREND ($B)</div>', unsafe_allow_html=True)
            dom_s = get_series("DEPDOM")
            for_s = get_series("DEPFOR")
            labels = [x[0] for x in dom_s]
            dom_v  = [x[1]/1e6 if x[1] else None for x in dom_s]
            for_v  = [x[1]/1e6 if x[1] else None for x in for_s]

            fig3 = go.Figure()
            fig3.add_trace(go.Bar(x=labels, y=dom_v, name="Domestic", marker_color=AMBER, opacity=0.8))
            fig3.add_trace(go.Bar(x=labels, y=for_v, name="Foreign",  marker_color=BLUE,  opacity=0.8))
            layout3 = base_layout(height=280)
            layout3["barmode"] = "stack"
            layout3["yaxis"]["tickprefix"] = "$"
            layout3["yaxis"]["ticksuffix"] = "B"
            fig3.update_layout(**layout3)
            st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})

        # Chart 4: Loan portfolio donut (latest period)
        with row2_r:
            st.markdown('<div class="section-header">LOAN PORTFOLIO MIX — LATEST QUARTER</div>', unsafe_allow_html=True)
            if financials:
                lp = financials[0]
                loan_labels = ["Real Estate", "C&I", "Consumer", "Agricultural"]
                loan_vals   = [
                    fv(lp.get("LNRE"))  or 0,
                    fv(lp.get("LNCI"))  or 0,
                    fv(lp.get("LNCON")) or 0,
                    fv(lp.get("LNAG"))  or 0,
                ]
                colors = [AMBER, GREEN, BLUE, "#c084fc"]
                fig4 = go.Figure(go.Pie(
                    labels=loan_labels, values=loan_vals,
                    hole=0.6,
                    marker=dict(colors=colors, line=dict(color=PLOT_BG, width=2)),
                    textfont=dict(family="IBM Plex Mono", size=10),
                    textposition="outside",
                ))
                total_loans = sum(loan_vals)
                fig4.add_annotation(
                    text="${:.1f}B".format(total_loans/1e6),
                    x=0.5, y=0.52, font=dict(size=16, color=AMBER, family="IBM Plex Mono"),
                    showarrow=False,
                )
                fig4.add_annotation(
                    text="GROSS LOANS",
                    x=0.5, y=0.42, font=dict(size=8, color=TEXT_DIM, family="IBM Plex Mono"),
                    showarrow=False,
                )
                layout4 = base_layout(height=280)
                layout4.pop("xaxis", None)
                layout4.pop("yaxis", None)
                layout4["showlegend"] = True
                layout4["legend"]["y"] = -0.1
                fig4.update_layout(**layout4)
                st.plotly_chart(fig4, use_container_width=True, config={"displayModeBar": False})


# ── TAB 2: BALANCE SHEET TABLE ─────────────────────────────────────────────────
with tab2:
    if financials:
        st.markdown('<div class="section-header">BALANCE SHEET SUMMARY — SCHEDULE RC ($B)</div>', unsafe_allow_html=True)

        def bs_row(label, field, fmt="b"):
            row = {"Metric": label}
            for p in financials[:8]:
                lbl = dt_label(p.get("REPDTE", ""))
                v = fv(p.get(field))
                if fmt == "b":
                    row[lbl] = "${:.1f}B".format(v/1e6) if v is not None else "N/A"
                else:
                    row[lbl] = "{:.2f}%".format(v) if v is not None else "N/A"
            return row

        import pandas as pd
        rows = [
            bs_row("Total Assets",        "ASSET"),
            bs_row("Gross Loans",          "LNLSGR"),
            bs_row("Net Loans (post-ALLL)","LNLSNET"),
            bs_row("ALLL Reserve",         "LNLSRES"),
            bs_row("Investment Securities","SC"),
            bs_row("Total Deposits",       "DEP"),
            bs_row("Domestic Deposits",    "DEPDOM"),
            bs_row("Foreign Deposits",     "DEPFOR"),
            bs_row("Total Equity Capital", "EQTOT"),
            bs_row("Intangibles/Goodwill", "INTANG"),
            bs_row("NIM",                  "NIM",     "p"),
            bs_row("CET1 Ratio",           "RBCT1EQ", "p"),
            bs_row("Total RBC Ratio",      "RBCRWAJ", "p"),
            bs_row("ROA",                  "ROA",     "p"),
            bs_row("ROE",                  "ROE",     "p"),
        ]
        df = pd.DataFrame(rows)

        st.markdown("""
        <style>
        [data-testid="stDataFrame"] {
            font-family: IBM Plex Mono, monospace !important;
            font-size: 0.75rem !important;
        }
        </style>
        """, unsafe_allow_html=True)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            column_config={"Metric": st.column_config.TextColumn("METRIC", width=200)},
        )


# ── TAB 3: CHAT ───────────────────────────────────────────────────────────────
with tab3:
    st.markdown('<div class="section-header">AI ANALYST — ASK ANYTHING ABOUT THE CALL REPORT</div>', unsafe_allow_html=True)

    if "messages" not in st.session_state:
        st.session_state.messages = []

    if not st.session_state.messages:
        st.markdown("""
        <div style='background:rgba(240,165,0,0.05);border:1px solid rgba(240,165,0,0.15);
                    border-radius:8px;padding:1.2rem 1.5rem;margin-bottom:1rem'>
            <div style='font-family:IBM Plex Mono;font-size:0.65rem;letter-spacing:0.15em;
                        color:#f0a500;margin-bottom:0.5rem'>ANALYST READY</div>
            <div style='font-family:IBM Plex Sans;font-size:0.85rem;color:#8a9bb8;line-height:1.6'>
                Ask me anything about JPMorgan Chase's Call Report — capital adequacy, NIM trends,
                deposit composition, loan mix, ALLL coverage, or IRRBB implications.
                I answer only from the actual FDIC data loaded above.
            </div>
        </div>
        """, unsafe_allow_html=True)

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    prefill    = st.session_state.pop("prefill", None)
    user_input = st.chat_input("Ask about capital, NIM, deposits, loan mix, ratios...") or prefill

    if user_input:
        with st.chat_message("user"):
            st.markdown(user_input)
        st.session_state.messages.append({"role": "user", "content": user_input})

        history = [{"role": m["role"], "content": m["content"]}
                   for m in st.session_state.messages[:-1][-8:]]

        with st.chat_message("assistant"):
            with st.spinner("Analyzing..."):
                try:
                    reply = engine.answer(user_input, history)
                    st.markdown(reply)
                    st.session_state.messages.append({"role": "assistant", "content": reply})
                except Exception as e:
                    st.error("Error: {}".format(e))

    if st.session_state.messages:
        if st.button("Clear conversation", key="clear_chat"):
            st.session_state.messages = []
            st.rerun()
