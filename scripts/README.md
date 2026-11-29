# Asset pipeline

| Asset | Source | Refresh |
|---|---|---|
| `orbit.svg` | `data/config.json` (tech rings) + `data/repos.json` (comets) + `data/centre.png` (centre graphic, embedded as base64; delete `centre_image` from the config to fall back to initials) | daily, GitHub Action |
| `activity.svg` | `data/activity.json` | daily, GitHub Action |
| `languages.svg` | `data/languages.json` | daily, GitHub Action |
| `containment.svg` | computed with NetworkX from the topology in `build_containment.py` | manual |
| `fraud-resilience.svg` | `data/fraud_runs.json` | manual |
| `containment-results.svg` | `data/containment_results.json` | manual, **refuses to render until the data is real** |
| `project-map.svg`, `timeline.svg` | static | recoloured only |

```bash
pip install -r requirements.txt     # only needed for containment.svg
python scripts/build_all.py         # rebuild everything offline from data/
GH_TOKEN=... python scripts/build_stats.py --online   # live refresh (use a token: 60 req/h unauthenticated)
python scripts/build_results.py --demo                # layout preview with fake numbers -> preview/
```

**To fill in:**
- `data/fraud_runs.json`: add `recovery_seconds` per scenario and a recovery-time bar column appears.
- `data/containment_results.json`: fill `runs`, `metric`, `note` and the 10 values, then `python scripts/build_results.py` and uncomment the `<img>` in `README.md`.

**Private repos:** the default Actions token only sees public repos. Add a fine-grained PAT (read access to contents) as the `STATS_TOKEN` repository secret.
