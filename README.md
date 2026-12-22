# Regular Expression to Finite Automata Converter
TOC (BCS503) micro project

**Author:** Hana Ibrahim Sheik

## Run
    pip install -r requirements.txt
    streamlit run app.py

## Stages
1. Thompson's construction: RE to ε-NFA
2. Subset construction: ε-NFA to DFA
3. Partition refinement: DFA minimization
4. String simulation on the minimal DFA

## Example
`(a|b)*abb` accepts `aabb` and rejects `abab`.
