# Data

Nothing in this folder is committed except this file.

| Folder | Holds | Made by |
|---|---|---|
| `raw/ganjoor-data/` | Clone of the dataset at commit `e052a47`. Never edit it | You, once ([audit guide](../docs/audit-guide.md)) |
| `interim/audit/` | Audit output. The database is `work/audit.sqlite3` | `ganjoor-audit` |
| `processed/` | Study corpus, features, predictions and models | Scripts in `pipelines/` |

If the dataset is already somewhere else on your computer, put a link to it in `raw/`, or pass its location with `--data`.
