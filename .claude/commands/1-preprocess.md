Run the preprocess stage of the observation-agent pipeline.

```bash
python preprocess/preprocess.py
```

The script is idempotent: if `data/manifest.json` is newer than the corpus, it exits immediately. Report its output.
