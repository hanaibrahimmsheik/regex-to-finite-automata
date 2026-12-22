import streamlit as st
from automata import build, run

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Regular Expression to Finite Automata",
    page_icon="⚙️",
    layout="wide",
)

# --- THEME STATE & TOGGLE (SUN / MOON) ---
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True

col_title, col_toggle = st.columns([6, 1.2])
with col_toggle:
    st.write("")
    dark = st.toggle(
        "🌙 Night" if st.session_state.dark_mode else "☀️ Bright",
        value=st.session_state.dark_mode,
        key="dark_mode",
    )

# --- DYNAMIC THEME PALETTE ---
if dark:
    palette = {
        "bg": "#0F172A",
        "card_bg": "#1E293B",
        "border": "#334155",
        "text": "#F8FAFC",
        "subtext": "#94A3B8",
        "accent": "#38BDF8",
        "grad_start": "#6366F1",
        "grad_end": "#06B6D4",
        # Graphviz colors
        "node_fill": "#1E293B",
        "node_stroke": "#94A3B8",
        "node_font": "#F8FAFC",
        "final_fill": "#0F766E",
        "final_stroke": "#2DD4BF",
        "active_fill": "#D97706",
        "active_stroke": "#FBBF24",
        "edge_color": "#CBD5E1",
        "edge_font": "#F8FAFC",
    }
else:
    palette = {
        "bg": "#F8FAFC",
        "card_bg": "#FFFFFF",
        "border": "#CBD5E1",
        "text": "#0F172A",
        "subtext": "#475569",
        "accent": "#0284C7",
        "grad_start": "#4F46E5",
        "grad_end": "#0284C7",
        # Graphviz colors
        "node_fill": "#FFFFFF",
        "node_stroke": "#334155",
        "node_font": "#0F172A",
        "final_fill": "#CCFBF1",
        "final_stroke": "#0D9488",
        "active_fill": "#FDE68A",
        "active_stroke": "#D97706",
        "edge_color": "#334155",
        "edge_font": "#0F172A",
    }

# --- INJECT AESTHETIC CSS ---
st.markdown(
    f"""
    <style>
    @import url('https://googleapis.com');

    .stApp {{
        background-color: {palette["bg"]};
        color: {palette["text"]};
        font-family: 'Inter', sans-serif;
    }}

    .block-container {{
        max-width: 1150px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }}

    /* Gradient Header */
    .hero-title {{
        font-size: 2.2rem;
        font-weight: 700;
        background: linear-gradient(90deg, {palette["grad_start"]}, {palette["grad_end"]});
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.15rem;
    }}

    .hero-sub {{
        color: {palette["subtext"]};
        font-size: 0.95rem;
        margin-bottom: 1.1rem;
    }}

    /* Syntax Pill Banner */
    .syntax-box {{
        background-color: {palette["card_bg"]};
        border: 1px solid {palette["border"]};
        border-radius: 12px;
        padding: 12px 16px;
        font-size: 0.9rem;
        color: {palette["text"]};
        margin-bottom: 1rem;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
    }}

    .syntax-box code {{
        font-family: 'JetBrains Mono', monospace;
        color: {palette["accent"]};
        background: transparent;
        font-weight: 600;
    }}

    /* Text Inputs */
    .stTextInput input {{
        background-color: {palette["card_bg"]} !important;
        color: {palette["text"]} !important;
        border: 1px solid {palette["border"]} !important;
        border-radius: 10px !important;
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 1.05rem !important;
        padding: 0.55rem 0.85rem !important;
    }}

    /* Labels & Markdown text */
    label, .stMarkdown p, .stCaption {{
        color: {palette["text"]} !important;
    }}

    /* Tabs */
    .stTabs [data-baseweb="tab"] {{
        color: {palette["subtext"]} !important;
        font-weight: 600;
    }}
    .stTabs [aria-selected="true"] {{
        color: {palette["accent"]} !important;
    }}

    /* Graphviz Container Card with smooth horizontal scroll for large e-NFAs */
    [data-testid="stGraphVizChart"] {{
        background-color: {palette["card_bg"]};
        border: 1px solid {palette["border"]};
        border-radius: 12px;
        padding: 16px;
        overflow-x: auto;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    }}

    /* Table Styling */
    [data-testid="stTable"] table {{
        background-color: {palette["card_bg"]} !important;
        color: {palette["text"]} !important;
        border-radius: 10px;
        overflow: hidden;
    }}
    [data-testid="stTable"] th, [data-testid="stTable"] td {{
        color: {palette["text"]} !important;
        border-color: {palette["border"]} !important;
        font-family: 'JetBrains Mono', monospace;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


def dot(edges, start, finals, active=None):
    labels = {}
    for a, s, b in edges:
        labels.setdefault((a, b), []).append(s)

    out = [
        'digraph{rankdir=LR; bgcolor="transparent"; pad="0.25"; nodesep="0.5"; ranksep="0.65";',
        f'node[shape=circle style=filled fontname="Inter" fontsize=14 width=0.55 fixedsize=true '
        f'fillcolor="{palette["node_fill"]}" color="{palette["node_stroke"]}" '
        f'fontcolor="{palette["node_font"]}" penwidth=1.8];',
        f'edge[fontname="JetBrains Mono" fontsize=13 color="{palette["edge_color"]}" '
        f'fontcolor="{palette["edge_font"]}" penwidth=1.4 arrowsize=0.8];',
        f'start[shape=point width=0.14 color="{palette["accent"]}"];',
        f'start->{start}[color="{palette["accent"]}" penwidth=2.0];',
    ]

    for q in finals:
        out.append(
            f'{q}[shape=doublecircle fillcolor="{palette["final_fill"]}" '
            f'color="{palette["final_stroke"]}" penwidth=2.2];'
        )

    if active is not None:
        out.append(
            f'{active}[style=filled fillcolor="{palette["active_fill"]}" '
            f'color="{palette["active_stroke"]}" penwidth=2.5];'
        )

    for (a, b), syms in labels.items():
        text = ", ".join(syms).replace("\\", "\\\\").replace('"', '\\"')
        out.append(f'{a}->{b}[label=" {text} "];')

    return "".join(out) + "}"


def dfa_edges(d):
    return [(q, c, t) for (q, c), t in d["delta"].items()]


def table(d):
    rows = []
    for q in range(d["n"]):
        mark = ("→" if q == d["start"] else "") + ("*" if q in d["finals"] else "")
        rows.append(
            {
                "State": f"{mark}q{q}",
                **{c: f"q{d['delta'][q, c]}" for c in d["alphabet"]},
            }
        )
    st.table(rows)


# --- HEADER ---
with col_title:
    st.markdown('<div class="hero-title">Regular expression to finite automata</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hero-sub">Thompson ε-NFA • Subset DFA • Minimal DFA • Interactive Simulator</div>',
        unsafe_allow_html=True,
    )

st.markdown(
    """
    <div class="syntax-box">
        <b>Syntax:</b>
        <code>+</code> or <code>|</code> union &nbsp;•&nbsp;
        <code>*</code> zero or more &nbsp;•&nbsp;
        <code>?</code> optional &nbsp;•&nbsp;
        <code>( )</code> grouping &nbsp;&nbsp;|&nbsp;&nbsp;
        <b>Example:</b> <code>((a+b)(a+b))*</code>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- INPUT ---
regex = st.text_input(
    "Enter a regular expression",
    max_chars=40,
    placeholder="for example ((a+b)(a+b))*",
)

if not regex.strip():
    st.info("Type an expression and press Enter.")
    st.stop()

try:
    (start, accept, edges), dfa, mini = build(regex)
except ValueError as err:
    st.error(str(err))
    st.stop()

# --- TABS ---
t1, t2, t3, t4 = st.tabs(["ε-NFA", "DFA", "Minimal DFA", "Test a string"])

with t1:
    st.graphviz_chart(dot(edges, start, [accept]), use_container_width=False)

with t2:
    st.graphviz_chart(dot(dfa_edges(dfa), 0, dfa["finals"]), use_container_width=False)
    table(dfa)
    for i, s in enumerate(dfa["sets"]):
        st.write(f"`q{i}` = `{sorted(s) if s else '∅ (dead state)'}`")

with t3:
    st.write(f"States reduced from **{dfa['n']}** to **{mini['n']}**.")
    st.graphviz_chart(dot(dfa_edges(mini), mini["start"], mini["finals"]), use_container_width=False)
    table(mini)
    for i, m in enumerate(mini["members"]):
        st.write(f"`q{i}` merges DFA states " + ", ".join(f"`q{q}`" for q in m))

with t4:
    text = st.text_input("Input string (leave empty to test ε)", max_chars=50).strip()
    ok, path = run(mini, text)
    step = st.slider("Step", 0, len(path), len(path)) if path else 0
    here = mini["start"] if step == 0 else path[step - 1][2]
    st.graphviz_chart(dot(dfa_edges(mini), mini["start"], mini["finals"], here), use_container_width=False)

    for a, c, b in path[:step]:
        st.write(f"δ(q{a}, {c}) = " + (f"q{b}" if b is not None else "not in alphabet"))

    if step == len(path):
        if ok:
            st.success("Accepted")
        else:
            st.error("Rejected")
