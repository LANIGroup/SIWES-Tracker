# Phase 0 tools

Scripts that produced the Phase 0 documents and the hand-checked expected rankings.
They are kept because **Phase 4 tests the real matching engine against these expected results**.

| File | What it does |
|---|---|
| `config.py` | Weights, score bands, domains, skills and certificates (the draft settings) |
| `dataset.py` | The synthetic test data: 30 students, 5 institutions, 4 opportunities |
| `engine.py` | Reference matching engine. Run it to print the expected rankings |
| `decisions.py` | The decision list (D01–D25) used in document 01 |
| `docgen.py`, `plain.py` | Word document helpers and plain-English wording filter |
| `build_*.py` | Build each Phase 0 document |
| `build_all.py` | Rebuild all seven documents |

## How to run

```
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt

python engine.py                # print expected rankings for every opportunity
python build_all.py             # rebuild the documents into ./out
```

If HR changes a weight or a rule, change `config.py`, re-run both commands, and check the new rankings before replacing the files in `docs/Phase 0/`.
