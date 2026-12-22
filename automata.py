"""Regular expression -> e-NFA -> DFA -> minimal DFA (TOC, BCS503)."""

from itertools import count

EPS = "ε"
OPS = set("|+*?()")


class Parser:
    """Recursive descent parser using Thompson's construction.

    Grammar:
        expr   := term (('+' | '|') term)*
        term   := factor*
        factor := base ('*' | '?')*
        base   := '(' expr ')' | symbol
    """

    def __init__(self, regex: str):
        # '+' and '|' act as union; '.' is optional concatenation
        self.s = (
            regex.replace(" ", "")
            .replace(".", "")
            .replace("^*", "*")
            .replace("∪", "+")
            .replace("ϵ", EPS)
        )
        self.i = 0
        self.ids = count()
        self.edges = []  # list of (from_state, symbol, to_state)

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else None

    def pair(self):
        return next(self.ids), next(self.ids)

    def link(self, a: int, b: int, sym: str = EPS):
        self.edges.append((a, sym, b))

    def parse(self):
        if not self.s:
            raise ValueError("Enter a regular expression.")
        start, end = self.expr()
        if self.peek() is not None:
            raise ValueError(f"Unexpected '{self.peek()}' at position {self.i + 1}.")
        return start, end

    def expr(self):
        a, b = self.term()
        while self.peek() in ("+", "|"):
            self.i += 1
            c, d = self.term()
            s, e = self.pair()
            for x, y in ((s, a), (s, c), (b, e), (d, e)):
                self.link(x, y)
            a, b = s, e
        return a, b

    def term(self):
        frag = None
        while self.peek() not in (None, "+", "|", ")"):
            nxt = self.factor()
            if frag:
                self.link(frag[1], nxt[0])
                frag = (frag[0], nxt[1])
            else:
                frag = nxt
        if not frag:
            raise ValueError(f"Something is missing at position {self.i + 1}.")
        return frag

    def factor(self):
        a, b = self.base()
        while self.peek() in ("*", "?"):
            op = self.s[self.i]
            self.i += 1
            s, e = self.pair()
            self.link(s, a)
            self.link(b, e)
            self.link(s, e)  # skip (both * and ?)
            if op == "*":
                self.link(b, a)  # repeat
            a, b = s, e
        return a, b

    def base(self):
        ch = self.peek()
        if ch == "(":
            self.i += 1
            frag = self.expr()
            if self.peek() != ")":
                raise ValueError("A ')' is missing.")
            self.i += 1
            return frag
        if ch in OPS:
            raise ValueError(f"'{ch}' has nothing before it (position {self.i + 1}).")
        self.i += 1
        s, e = self.pair()
        self.link(s, e, ch)
        return s, e


def closure(states, edges):
    """Compute the epsilon-closure of a set of NFA states."""
    seen, stack = set(states), list(states)
    while stack:
        q = stack.pop()
        for a, sym, b in edges:
            if a == q and sym == EPS and b not in seen:
                seen.add(b)
                stack.append(b)
    return frozenset(seen)


def to_dfa(start: int, accept: int, edges: list):
    """Subset construction from e-NFA to complete DFA (empty set = dead state)."""
    alphabet = sorted({s for _, s, _ in edges if s != EPS})
    sets = [closure([start], edges)]
    delta = {}

    for i, cur in enumerate(sets):  # sets grows dynamically as new subsets are found
        for c in alphabet:
            nxt = closure([b for a, s, b in edges if s == c and a in cur], edges)
            if nxt not in sets:
                sets.append(nxt)
            delta[i, c] = sets.index(nxt)

    finals = {i for i, s in enumerate(sets) if accept in s}
    return {
        "alphabet": alphabet,
        "n": len(sets),
        "start": 0,
        "finals": finals,
        "delta": delta,
        "sets": sets,
    }


def minimize(d: dict):
    """Partition refinement to produce the Minimal DFA."""
    group = [int(q in d["finals"]) for q in range(d["n"])]

    while True:
        sigs = [
            (group[q], *(group[d["delta"][q, c]] for c in d["alphabet"]))
            for q in range(d["n"])
        ]
        order = list(dict.fromkeys(sigs))
        new = [order.index(s) for s in sigs]
        if len(set(new)) == len(set(group)):
            group = new
            break
        group = new

    num_groups = len(set(group))
    return {
        "alphabet": d["alphabet"],
        "n": num_groups,
        "start": group[d["start"]],
        "finals": {group[q] for q in d["finals"]},
        "delta": {(group[q], c): group[t] for (q, c), t in d["delta"].items()},
        "members": [[q for q in range(d["n"]) if group[q] == g] for g in range(num_groups)],
    }


def run(d: dict, text: str):
    """Simulate a DFA on an input string. Returns (accepted, transition_path)."""
    q, path = d["start"], []
    for c in text:
        if c not in d["alphabet"]:
            return False, path + [(q, c, None)]
        t = d["delta"][q, c]
        path.append((q, c, t))
        q = t
    return q in d["finals"], path


def build(regex: str):
    """Build e-NFA, DFA, and Minimal DFA from a regular expression string."""
    p = Parser(regex)
    start, accept = p.parse()
    dfa = to_dfa(start, accept, p.edges)
    return (start, accept, p.edges), dfa, minimize(dfa)


if __name__ == "__main__":
    expr = input("Enter regular expression [default: ((a+b)(a+b))*]: ").strip() or "((a+b)(a+b))*"
    (enfa_start, enfa_accept, enfa_edges), dfa, min_dfa = build(expr)

    print(f"\ne-NFA: start={enfa_start}, accept={enfa_accept}, transitions={len(enfa_edges)}")
    print(f"DFA:   states={dfa['n']}, start={dfa['start']}, finals={dfa['finals']}")
    print(f"Min DFA: states={min_dfa['n']}, start={min_dfa['start']}, finals={min_dfa['finals']}")
    print("Min DFA Transitions:", min_dfa["delta"])

    for test_str in ["", "a", "ab", "aba", "abba"]:
        accepted, _ = run(min_dfa, test_str)
        print(f"Test {test_str!r:6} -> {'ACCEPT' if accepted else 'REJECT'}")
