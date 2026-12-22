import streamlit as st
from automata import build, run

st.set_page_config(page_title="RE to Finite Automata", page_icon="⚙️", layout="wide")

dark = st.toggle("🌙 Night mode", value=True)
bg, card, text, line, accent, final, active = (
    ("#0F172A", "#1E293B", "#F8FAFC", "#94A3B8", "#38BDF8", "#0F766E", "#B45309")
    if dark else
    ("#F8FAFC", "#FFFFFF", "#0F172A", "#475569", "#0369A1", "#CCFBF1", "#FDE68A"))

st.markdown(f"""<style>
.stApp, header {{background:{bg} !important;}}
.stApp h1, .stApp label, .stApp p, .stApp button[data-baseweb="tab"] p {{color:{text} !important;}}
h1 {{color:{accent} !important;}}
.stTextInput input {{background:{card} !important; color:{text} !important;}}
.stApp button[kind*="FormSubmit"], .stApp button[kind*="FormSubmit"] p {{background:{accent}; color:{bg} !important;}}
[data-testid="stGraphVizChart"] {{background:{card}; border-radius:12px; padding:12px; overflow:auto;}}
table, th, td {{color:{text} !important; background:{card};}}
</style>""", unsafe_allow_html=True)


def dot(edges, start, finals, size, active_state=None):
    labels = {}
    for a, s, b in edges:
        labels.setdefault((a, b), []).append(s)
    fs = int(14 * size)
    out = [f'digraph{{rankdir=LR; bgcolor="transparent";',
           f'node[shape=circle style=filled fillcolor="{card}" color="{line}" '
           f'fontcolor="{text}" fontsize={fs} width={0.6 * size}];',
           f'edge[color="{line}" fontcolor="{text}" fontsize={fs}];',
           f'start[shape=point color="{accent}"]; start->{start};']
    out += [f'{q}[shape=doublecircle fillcolor="{final}"];' for q in finals]
    if active_state is not None:
        out.append(f'{active_state}[fillcolor="{active}" penwidth=3];')
    for (a, b), syms in labels.items():
        label = ", ".join(syms).replace("\\", "\\\\").replace('"', '\\"')
        out.append(f'{a}->{b}[label="{label}"];')
    return "".join(out) + "}"


def diagram(edges, start, finals, key, active_state=None):
    size = st.slider("Zoom", 1.0, 2.5, 1.0, 0.25, key=key)
    st.graphviz_chart(dot(edges, start, finals, size, active_state),
                      use_container_width=False)


def dfa_edges(d):
    return [(q, c, t) for (q, c), t in d["delta"].items()]


def table(d):
    rows = []
    for q in range(d["n"]):
        mark = ("→" if q == d["start"] else "") + ("*" if q in d["finals"] else "")
        rows.append({"State": f"{mark}q{q}",
                     **{c: f"q{d['delta'][q, c]}" for c in d["alphabet"]}})
    st.table(rows)


st.title("Regular expression to finite automata")
st.write("+ or | means union, * zero or more, ? optional, ( ) grouping.")

with st.form("regex_form"):
    regex = st.text_input("Enter a regular expression", max_chars=40,
                          placeholder="for example ((a+b)(a+b))*")
    st.form_submit_button("Generate 🚀")

if not regex.strip():
    st.info("Type an expression and press Enter or click Generate.")
    st.stop()

try:
    (start, accept, edges), dfa, mini = build(regex)
except ValueError as err:
    st.error(str(err))
    st.stop()

t1, t2, t3, t4 = st.tabs(["ε-NFA", "DFA", "Minimal DFA", "Test a string"])

with t1:
    diagram(edges, start, [accept], "enfa")

with t2:
    diagram(dfa_edges(dfa), 0, dfa["finals"], "dfa")
    table(dfa)
    for i, s in enumerate(dfa["sets"]):
        st.write(f"q{i} = {sorted(s) if s else '∅ (dead state)'}")

with t3:
    st.write(f"States reduced from {dfa['n']} to {mini['n']}.")
    diagram(dfa_edges(mini), mini["start"], mini["finals"], "mini")
    table(mini)
    for i, m in enumerate(mini["members"]):
        st.write(f"q{i} merges DFA states " + ", ".join(f"q{q}" for q in m))

with t4:
    word = st.text_input("Input string (leave empty to test ε)", max_chars=50).strip()
    ok, path = run(mini, word)
    step = st.slider("Step", 0, len(path), len(path)) if path else 0
    here = mini["start"] if step == 0 else path[step - 1][2]
    diagram(dfa_edges(mini), mini["start"], mini["finals"], "test", here)
    for a, c, b in path[:step]:
        st.write(f"δ(q{a}, {c}) = " + (f"q{b}" if b is not None else "not in alphabet"))
    if step == len(path):
        if ok:
            st.success("Accepted")
        else:
            st.error("Rejected")
