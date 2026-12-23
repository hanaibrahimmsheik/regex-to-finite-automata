import html
import json
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from automata import build, run

st.set_page_config(page_title="RE to Finite Automata", page_icon="⚙️", layout="wide")
TEMPLATE = Path(__file__).with_name("graph.html").read_text(encoding="utf-8")

st.markdown("""<style>
.cards{display:flex;gap:12px;flex-wrap:wrap;margin:8px 0}
.card{flex:1;min-width:130px;background:#1e1b4b;border:1px solid #6d28d9;border-radius:14px;padding:12px;text-align:center;color:#fff}
.card b{display:block;font-size:2rem;color:#67e8f9}
.wrap{max-height:360px;overflow:auto;border:1px solid #334155;border-radius:12px;background:#111827}
.wrap table{width:100%;border-collapse:collapse;color:#e2e8f0}
.wrap th,.wrap td{padding:9px;text-align:center;border:1px solid #334155}
.wrap th{position:sticky;top:0;background:#4c1d95;color:#fff}
.final{background:#14532d}.begin{background:#164e63}
.chip{display:inline-block;background:#1e1b4b;color:#e9d5ff;border:1px solid #6d28d9;border-radius:20px;padding:4px 12px;margin:4px}
</style>""", unsafe_allow_html=True)


def graph(edges, start, finals, dead=(), path=None):
    data = dict(edges=edges, start=start, finals=list(finals), dead=list(dead), path=path)
    safe = json.dumps(data).replace("<", "\\u003c")
    components.html(TEMPLATE.replace("__DATA__", safe), height=540)


def dfa_edges(d):
    return [(q, c, t) for (q, c), t in d["delta"].items()]


def dead_states(d):
    return [q for q in range(d["n"]) if q not in d["finals"]
            and all(d["delta"][q, c] == q for c in d["alphabet"])]


def table(d):
    head = "".join(f"<th>{html.escape(c)}</th>" for c in d["alphabet"])
    rows = ""
    for q in range(d["n"]):
        start, final = q == d["start"], q in d["finals"]
        kind = "final" if final else "begin" if start else ""
        mark = ("→ " if start else "") + ("* " if final else "")
        cells = "".join(f"<td>q{d['delta'][q, c]}</td>" for c in d["alphabet"])
        rows += f"<tr class='{kind}'><td>{mark}q{q}</td>{cells}</tr>"
    st.markdown(f"<div class='wrap'><table><tr><th>State</th>{head}</tr>{rows}</table></div>",
                unsafe_allow_html=True)


def chips(items):
    st.markdown("".join(f"<span class='chip'>{html.escape(i)}</span>" for i in items),
                unsafe_allow_html=True)


def cards(pairs):
    body = "".join(f"<div class='card'><b>{v}</b>{k}</div>" for k, v in pairs)
    st.markdown(f"<div class='cards'>{body}</div>", unsafe_allow_html=True)


st.title("⚙️ Regular Expression to Finite Automata")
st.markdown("`+` or `|` union · `*` zero or more · `?` optional · `( )` grouping")

with st.form("regex_form"):
    regex = st.text_input("Enter a regular expression", max_chars=40,
                          placeholder="for example (a+b)*abb")
    st.form_submit_button("Generate 🚀", type="primary")

if not regex.strip():
    st.stop()
try:
    (start, accept, edges), dfa, mini = build(regex)
except ValueError as err:
    st.error(str(err))
    st.stop()

nfa_states = len({a for a, _, _ in edges} | {b for _, _, b in edges})
less = round(100 * (dfa["n"] - mini["n"]) / dfa["n"])
cards([("ε-NFA states", nfa_states), ("DFA states", dfa["n"]),
       ("Minimal DFA states", mini["n"]), ("Reduced by", f"{less}%")])

t1, t2, t3, t4 = st.tabs(["ε-NFA", "DFA", "Minimal DFA", "Test a string"])
# Streamlit draws hidden tabs too; the canvas redraws itself once it becomes visible.
with t1:
    graph(edges, start, [accept])
with t2:
    graph(dfa_edges(dfa), 0, dfa["finals"], dead_states(dfa))
    table(dfa)
    chips([f"q{i} = {sorted(s) if s else '∅'}" for i, s in enumerate(dfa["sets"])])
with t3:
    st.subheader(f"States reduced from {dfa['n']} to {mini['n']}")
    graph(dfa_edges(mini), mini["start"], mini["finals"], dead_states(mini))
    table(mini)
    chips([f"q{i} ← " + ", ".join(f"q{q}" for q in m) for i, m in enumerate(mini["members"])])
with t4:
    word = st.text_input("Input string (leave empty to test ε)", max_chars=50).strip()
    ok, path = run(mini, word)
    if ok:
        st.success(f"✅ Accepted: {word or 'ε'}")
    else:
        st.error(f"❌ Rejected: {word or 'ε'}")
    graph(dfa_edges(mini), mini["start"], mini["finals"], dead_states(mini), path)
