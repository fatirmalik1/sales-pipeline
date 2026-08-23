# sales-pipeline

A small daily ETL job: pulls order files from `data/raw/incoming/`,
joins them to `data/customers.csv` for segment, and appends the result
to `data/analytics/daily_sales.csv`. Each run also writes an entry to
`monitoring/run_log.jsonl`.

## Running it

```
python pipeline/run_pipeline.py
python checks/quality_checks.py
```

## Layout

- `pipeline/` — extract, transform, load steps, plus `run_pipeline.py`
  to run all three.
- `checks/quality_checks.py` — data-quality gate, run after every
  pipeline run.
- `monitoring/run_log.jsonl` — append-only log of run outcomes.
- `data/raw/incoming/` — order files waiting to be loaded.
- `data/raw/archive/` — order files that have already been loaded.
- `data/analytics/daily_sales.csv` — the loaded, joined output table.
