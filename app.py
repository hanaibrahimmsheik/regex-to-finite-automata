import streamlit as st
from automata import build, run


def dot(edges, start, finals, active=None):
    labels = {}
    for a, s, b in edges:
        labels.setdefault((a, b), []).append(s)
    out = ["digraph{rankdir=LR; node[shape=circle]; start[shape=point];",
           f"start->{start};"]
    out += [f"{q}[shape=doublecircle];" for q in finals]
    if active is not None:
        out.append(f'{active}[style=filled fillcolor="#ffd166"];')
    for (a, b), syms in labels.items():
        text = ",".join(syms).replace("\\", "\\\\").replace('"', '\\"')
        out.append(f'{a}->{b}[label="{text}"];')
    return "".join(out) + "}"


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
st.caption("+ or | means union, * means zero or more, ( ) groups. Example: (a+b)*abb")
regex = st.text_input("Enter a regular expression", max_chars=40,
                      placeholder="for example (a+b)*abb")
if not regex.strip():
    st.info("Type an expression and press Enter.")
    st.stop()

try:
    (start, accept, edges), dfa, mini = build(regex)
except ValueError as err:
    st.error(str(err))
    st.stop()

t1, t2, t3, t4 = st.tabs(["ε-NFA", "DFA", "Minimal DFA", "Test a string"])
with t1:
    st.graphviz_chart(dot(edges, start, [accept]))
with t2:
    st.graphviz_chart(dot(dfa_edges(dfa), 0, dfa["finals"]))
    table(dfa)
    for i, s in enumerate(dfa["sets"]):
        st.write(f"q{i} = {sorted(s) if s else '∅ (dead state)'}")
with t3:
    st.write(f"States reduced from {dfa['n']} to {mini['n']}.")
    st.graphviz_chart(dot(dfa_edges(mini), mini["start"], mini["finals"]))
    table(mini)
    for i, m in enumerate(mini["members"]):
        st.write(f"q{i} merges DFA states " + ", ".join(f"q{q}" for q in m))
with t4:
    text = st.text_input("Input string (leave empty to test ε)", max_chars=50).strip()
    ok, path = run(mini, text)
    step = st.slider("Step", 0, len(path), len(path)) if path else 0
    here = mini["start"] if step == 0 else path[step - 1][2]
    st.graphviz_chart(dot(dfa_edges(mini), mini["start"], mini["finals"], here))
    for a, c, b in path[:step]:
        st.write(f"δ(q{a}, {c}) = " + (f"q{b}" if b is not None else "not in alphabet"))
    if step == len(path):
        st.success("Accepted") if ok else st.error("Rejected")
