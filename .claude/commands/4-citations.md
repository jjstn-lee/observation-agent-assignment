Run the citation validation and repair stage of the observation-agent pipeline.

```bash
python validate/validate.py
```

Then repair any invalid citations by finding their best-matching verbatim window in the source file:

```bash
python validate/repair.py
```

Then re-run validation to confirm:

```bash
python validate/validate.py
```

Report the final pass/fail counts. If any citations still fail after repair, stop and report them — a persistent failure means the source file doesn't contain anything resembling the quote (wrong file path, not just a wording issue).
