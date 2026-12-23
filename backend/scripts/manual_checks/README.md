# Manual checks

One small script per analysis step. Each one runs a single check on a sample image and prints the raw
result, which is handy while tuning a threshold. Run them from the `backend/` folder:

```bash
python scripts/manual_checks/check_ela.py
```

The automated tests live in `backend/tests/`.
