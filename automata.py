"""Regular expression -> e-NFA -> DFA -> minimal DFA (TOC, BCS503)."""
from itertools import count

EPS = "ε"
OPS = set("|+*?()")


class Parser:
    """Recursive descent + Thompson's construction.
    Grammar: expr := term (('+'|'|') term)* ; term := factor* ; factor := base ('*'|'?')*
    """

    def __init__(self, regex):
        # '+' and '|' are union; '.' is optional concatenation
        self.s = regex.replace(" ", "").replace(".", "").replace("^*", "*").replace("∪", "+")
        self.i = 0
        self.ids = count()
        self.edges = []  # (from, symbol, to)

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else None

    def pair(self):
        return next(self.ids), next(self.ids)

    def link(self, a, b, sym=EPS):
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
            self.link(s, e)   # skip (both * and ?)
            if op == "*":
                self.link(b, a)   # repeat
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
    seen, stack = set(states), list(states)
    while stack:
        q = stack.pop()
        for a, sym, b in edges:
            if a == q and sym == EPS and b not in seen:
                seen.add(b)
                stack.append(b)
    return frozenset(seen)


def to_dfa(start, accept, edges):
    """Subset construction. The empty set becomes the dead state."""
    alphabet = sorted({s for _, s, _ in edges if s != EPS})
    sets = [closure([start], edges)]
    delta = {}
    for i, cur in enumerate(sets):  # list grows while we loop
        for c in alphabet:
            nxt = closure([b for a, s, b in edges if s == c and a in cur], edges)
            if nxt not in sets:
                sets.append(nxt)
            delta[i, c] = sets.index(nxt)
    finals = {i for i, s in enumerate(sets) if accept in s}
    return dict(alphabet=alphabet, n=len(sets), start=0, finals=finals,
                delta=delta, sets=sets)


def minimize(d):
    """Partition refinement: split groups until no two states in a group differ."""
    group = [int(q in d["finals"]) for q in range(d["n"])]
    while True:
        sigs = [(group[q], *(group[d["delta"][q, c]] for c in d["alphabet"]))
                for q in range(d["n"])]
        order = list(dict.fromkeys(sigs))
        new = [order.index(s) for s in sigs]
        done = len(set(new)) == len(set(group))
        group = new
        if done:
            break
    return dict(
        alphabet=d["alphabet"], n=len(set(group)), start=group[d["start"]],
        finals={group[q] for q in d["finals"]},
        delta={(group[q], c): group[t] for (q, c), t in d["delta"].items()},
        members=[[q for q in range(d["n"]) if group[q] == g]
                 for g in range(len(set(group)))])


def run(d, text):
    """Returns (accepted, list of (from, symbol, to))."""
    q, path = d["start"], []
    for c in text:
        if c not in d["alphabet"]:
            return False, path + [(q, c, None)]
        t = d["delta"][q, c]
        path.append((q, c, t))
        q = t
    return q in d["finals"], path


def build(regex):
    p = Parser(regex)
    start, accept = p.parse()
    dfa = to_dfa(start, accept, p.edges)
    return (start, accept, p.edges), dfa, minimize(dfa)
