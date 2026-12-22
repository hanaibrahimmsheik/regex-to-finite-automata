# ⚙️ Regular Expression to Finite Automata

An interactive web app that turns a regular expression into an ε-NFA, a DFA and a minimal DFA, then lets you test strings step by step.

## ✨ Features

- **ε-NFA** built with Thompson's construction
- **DFA** built with subset construction, with its transition table
- **Minimal DFA** obtained by partition refinement, showing which states were merged
- **String simulator** that highlights the current state at each step
- **Zoomable diagrams** for larger automata

## 🚀 Getting Started

```bash
pip install -r requirements.txt
streamlit run app.py
```

## 📝 Syntax

| Operator | Meaning | Example |
|---|---|---|
| `+` or `\|` | Union | `a+b` |
| `*` | Zero or more | `a*` |
| `?` | Optional | `ab?` |
| `( )` | Grouping | `(a+b)*` |
| `ε` | Empty string | `a+ε` |

Concatenation is written by placing symbols side by side, as in `abb`.

> `+` means union, not "one or more". For one or more `a`, write `aa*`.

## 🔍 Example

For `(a+b)*abb`:

| Input | Result |
|---|---|
| `abb` | ✅ Accepted |
| `aabb` | ✅ Accepted |
| `abab` | ❌ Rejected |

## 🧠 How It Works

```
Regular Expression → ε-NFA → DFA → Minimal DFA → Simulation
```

### 1. Parsing and Thompson's Construction
The expression is read by a recursive descent parser. Each symbol and operator becomes a small NFA fragment, and the fragments are joined with ε-transitions.

### 2. Subset Construction
Starting from the ε-closure of the start state, each DFA state represents a set of NFA states. The empty set becomes the dead state.

### 3. Partition Refinement
States are first split into final and non-final groups. Groups are split further until all states in a group behave the same, then each group is merged into one state.

### 4. String Simulation
The minimal DFA reads the input one symbol at a time. The string is accepted if it ends in a final state.

## 📁 Project Structure

```
├── app.py             # Streamlit interface and diagrams
├── automata.py        # Parsing, conversion, minimization, simulation
├── requirements.txt   # Dependencies
└── README.md
```

## 🛠️ Built With

Python · Streamlit · Graphviz (DOT)

## 👤 Author

**Hana Ibrahim Sheik**
